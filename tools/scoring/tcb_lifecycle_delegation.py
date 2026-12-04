"""Versioned trust and CA01 preflight for the TCB live lifecycle pilot."""
from contextlib import closing
from datetime import timedelta
from pathlib import Path
from urllib.parse import urlsplit

from tools.maintenance.common import digest_json, sha256_file
from tools.scoring import partial_company_assessment as partial
from tools.scoring.delegated_approval import HEX, instant, require, verify_signature
from tools.scoring.vn30_delegation_operator import IDENTIFIER, OperatorStore
from membership_lifecycle import resolve_universe

POLICY_HASH = '57d83ec5f4bd0f6747cce9587bfc4b73b66d83913f05b02b079b01d0bbd75b4c'
PROFILE_HASH = 'ee5cf4be79660e6deaddd2a8a62b6ccaf1ddc01dc067cda8a8f6df5402348c32'
REGISTRY_HASH = 'c461cba22af181327107ad838556669028b3494f31b485f7397fccdf3ac1d684'
OPERATIONS = (
    'CA01_ACCEPT', 'CA02_SCORE', 'MATERIALIZE', 'CA03_READ', 'CA03_PUBLISH',
    'PRODUCTION_READBACK', 'REVERSIBLE_CLEANUP', 'CLOSE',
)
EXCLUSIONS = (
    'METHOD_CHANGE', 'UNAPPROVED_RULES', 'EVIDENCE_CREATION', 'HISTORICAL_MUTATION',
    'OUT_OF_SCOPE_DEPLOYMENT', 'INVESTMENT_ACTIONABILITY', 'M1_PROMOTION',
    'RANKING', 'TRADING', 'ALLOCATION',
)


class LifecycleOperatorStore(OperatorStore):
    """Use the existing trust and revocation files with version-specific loading."""

    def load(self, identity):
        signed = partial.ca.read(self.path(identity, 'delegation'))
        parent = self.verify(signed)
        require(parent['contract'] == 'vn30-live-lifecycle-delegation-v1' and parent['id'] == identity,
                'LIVE_GRANT_CONTRACT')
        return signed


def checkpoint():
    """Read the approved checkpoint, using its registered production target."""
    require(sha256_file(partial.REGISTRY) == REGISTRY_HASH, 'TCB_REGISTERED_CHECKPOINT_DRIFT')
    entry = partial.ca.read(partial.REGISTRY)
    prepared = partial.execute('prepare', 'TCB', entry['database'])
    require(prepared['executableProposalHash'] == PROFILE_HASH, 'TCB_PROFILE_DRIFT')
    receipt = partial.release.verify_owner(
        entry['registration'], 'company-assessment-partial-registration-v1',
        f'Accept and register exact TCB partial Company Assessment executable profile {PROFILE_HASH} '
        f'for {partial.ca.PURPOSE}',
    )
    require(receipt['database'] == entry['database'] and receipt['proposalHash'] == PROFILE_HASH,
            'TCB_REGISTRATION_BINDING')
    packet = prepared['candidate']
    identity = packet['identity']
    universe = resolve_universe(identity['universeVersion'], identity['cutoff'], partial.ROOT)
    require(universe.eligible('TCB', identity['cutoff'])['securityId'] == identity['securityId'],
            'TCB_UNIVERSE_SECURITY_BINDING')
    subject = {
        'identity': identity, 'universe': universe.pin, 'purpose': packet['purpose'],
        'methodologyId': packet['methodologyId'], 'methodologyVersion': packet['methodologyVersion'],
        'profile': packet['profile'], 'profileHash': PROFILE_HASH, 'registration': entry['registration'],
        'dataset': packet['admittedDataset'], 'candidateHash': partial.digest(packet),
        'reviewRequestHash': partial.digest(prepared['reviewRequest']),
    }
    return entry, packet, subject


def validate_grant(store, signed, *, scope, executor, operation, now):
    """Verify a v2 parent against host-selected scope, never request-selected config."""
    parent = store.verify(signed)
    require(parent['contract'] == 'vn30-live-lifecycle-delegation-v1' and
            IDENTIFIER.fullmatch(parent['id']), 'LIVE_GRANT_CONTRACT')
    require(parent['policyHash'] == POLICY_HASH and parent['scope'] == scope and
            parent['executor'] == executor and bool(executor), 'LIVE_GRANT_SCOPE')
    require(store.load(parent['id']) == signed, 'LIVE_GRANT_REGISTRATION')
    require(HEX.fullmatch(scope['executableManifestHash']) and
            scope['environment'] in ('PRODUCTION', 'ISOLATED_FIXTURE'), 'LIVE_GRANT_TARGET')
    origin = urlsplit(scope['origin'])
    require(origin.hostname and not origin.username and not origin.password and
            not origin.path and not origin.query and not origin.fragment and
            (origin.scheme == 'https' or (origin.scheme == 'http' and origin.hostname == '127.0.0.1')),
            'LIVE_GRANT_ORIGIN')
    require(parent['startCheckpoint'] == 'REGISTERED_PARTIAL_PROFILE' and
            parent['targetStage'] == 'PRODUCTION_CLOSED' and
            parent['allowedOperations'] == list(OPERATIONS) and operation in OPERATIONS and
            parent['forbiddenOperations'] == list(EXCLUSIONS), 'LIVE_GRANT_OPERATIONS')
    require(type(parent['maximumRetries']) is int and 0 <= parent['maximumRetries'] <= 2, 'LIVE_RETRY_LIMIT')
    start, end = instant(parent['validFrom']), instant(parent['expiresAt'])
    require(start <= now < end and end - start <= timedelta(days=7), 'LIVE_GRANT_INACTIVE')
    require(store.revoked(parent['id'], signed['sha256']) is False, 'LIVE_GRANT_REVOKED')
    return parent


def verify_ca01(packet, scope, authority, signed_decision, *, trusted_key: Path, executor):
    """Authenticate the decision before invoking the approved row validator."""
    require(digest_json(authority) == scope['reviewerAuthorityHash'], 'TCB_REVIEWER_AUTHORITY_BINDING')
    require(trusted_key.is_file() and not trusted_key.is_symlink() and
            not trusted_key.stat().st_mode & 0o022 and
            sha256_file(trusted_key) == authority['reviewerKeySha256'], 'TCB_REVIEWER_KEY_BINDING')
    decision = signed_decision['payload']
    require(digest_json(decision) == signed_decision['sha256'], 'TCB_REVIEW_DECISION_HASH')
    verify_signature(trusted_key, decision, signed_decision['signature'])
    require(decision['contract'] == 'company-assessment-authenticated-review-v1' and
            decision['disposition'] == 'ACCEPTED' and
            decision['reviewRequestHash'] == scope['reviewRequestHash'] and
            decision['reviewerAuthorityHash'] == digest_json(authority), 'TCB_REVIEW_SUBJECT')
    review = decision['review']
    require(authority['reference'] not in (executor, authority['analystReference']) and
            review['analystReference'] == authority['analystReference'], 'TCB_REVIEW_SEPARATION')
    partial.verify_independent_review(packet, review, authority)
    return {
        'candidateHash': partial.digest(packet), 'reviewRequestHash': scope['reviewRequestHash'],
        'signedReviewDecisionHash': signed_decision['sha256'],
        'reviewerAuthorityHash': digest_json(authority),
        'rubricReviewSubjects': {key: value['assessmentHash'] for key, value in review['rubrics'].items()},
    }


def ca01_preflight(store: LifecycleOperatorStore, signed_parent, authority, signed_decision, *,
                   scope, executor, trusted_key, now):
    """Reconcile the actual target and derive CA01's subject without accepting it."""
    entry, packet, checkpoint_scope = checkpoint()
    require(all(scope[key] == value for key, value in checkpoint_scope.items()), 'TCB_SCOPE_DRIFT')
    database = Path(scope['database']).resolve(strict=True)
    production = Path(entry['database'])
    if scope['environment'] == 'PRODUCTION':
        require(database == production, 'TCB_PRODUCTION_TARGET')
    else:
        require(not database.samefile(production) and database.stat().st_nlink == 1, 'TCB_DISPOSABLE_TARGET')
    with store.lock(), closing(partial.release.open_db(database)) as db:
        validate_grant(store, signed_parent, scope=scope, executor=executor, operation='CA01_ACCEPT', now=now)
        partial.check_admitted_target(db, packet['admittedDataset'])
        partial.release.not_revoked(db, entry['registration']['sha256'], digest_json(authority),
                                    signed_decision['sha256'], signed_parent['sha256'])
        subject = verify_ca01(packet, scope, authority, signed_decision, trusted_key=trusted_key, executor=executor)
    return {'parentHash': signed_parent['sha256'], 'operation': 'CA01_ACCEPT', 'subject': subject,
            'subjectHash': digest_json(subject), 'status': 'PREFLIGHT_ONLY'}
