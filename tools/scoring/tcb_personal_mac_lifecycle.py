"""Owner-attested authority overlay for the explicitly enrolled Personal Mac."""
from contextlib import contextmanager
import fcntl
import os
from pathlib import Path

from tools.scoring import tcb_delegated_lifecycle as lifecycle

trust = lifecycle.trust
partial = lifecycle.partial
release = lifecycle.release
digest = lifecycle.digest
require = lifecycle.require
POLICY = partial.DIRECTORY / 'VN30_PERSONAL_MAC_GOVERNANCE_POLICY_v1.0.md'
POLICY_HASH = 'b58507a9e21f9760a4574e1c7b3443266b22bb21e535bd6c16d604e063a01cd3'
ORIGIN = 'http://127.0.0.1:3000'


def personal_manifest():
    return [*lifecycle.manifest(), partial.ca.source_pin(Path(__file__)), partial.ca.source_pin(POLICY),
            *(partial.ca.source_pin(partial.ROOT / path) for path in (
                'app/server/tcb-personal-mac-publication.ts',
                'app/api/company-assessment/tcb-personal-mac/route.ts',
                'app/company-assessment/tcb-personal-mac/page.tsx',
            ))]


def activation_subject(scope):
    return {'policyHash': POLICY_HASH, 'executableManifestHash': digest(personal_manifest()),
               'database': scope['database'], 'origin': ORIGIN,
               'candidateHash': scope['candidateHash'], 'purpose': partial.ca.PURPOSE,
               'environment': 'PRODUCTION'}


def verify_activation(store, scope):
    require(not store.directory.is_relative_to(partial.ROOT) and
            not lifecycle.isolated_store(partial.ROOT, store.directory) and scope['origin'] == ORIGIN,
            'PERSONAL_MAC_PRODUCTION_CUSTODY')
    subject = activation_subject(scope)
    statement = f'Activate exact Personal Mac production bridge {digest(subject)} for COMPANY_ASSESSMENT_ONLY'
    receipt = partial.ca.read(store.file('activation.json'))
    require(receipt == {'ownerAuthority': 'PROJECT_OWNER', 'subject': subject, 'statement': statement} and
            store.file('activation-owner.txt').read_text().strip() == statement,
            'PERSONAL_MAC_LIVE_ACTIVATION_REQUIRED')
    return digest(receipt)


class LocalAuthority:
    def __init__(self, directory):
        self.directory = Path(directory)
        require(self.directory.resolve(strict=True) == self.directory and
                self.directory.stat().st_uid == os.geteuid() and
                not self.directory.stat().st_mode & 0o077, 'LOCAL_AUTHORITY_DIRECTORY')

    def file(self, name):
        path = self.directory / name
        require(path.resolve(strict=True) == path and path.is_file() and
                path.stat().st_uid == os.geteuid() and not path.stat().st_mode & 0o077,
                'LOCAL_AUTHORITY_FILE')
        return path

    @contextmanager
    def lock(self):
        fd = os.open(self.directory / '.lock', os.O_CREAT | os.O_NOFOLLOW | os.O_RDWR, 0o600)
        with os.fdopen(fd, 'r+') as handle:
            fcntl.flock(handle, fcntl.LOCK_EX)
            yield


class PersonalMacLifecycle(lifecycle.Lifecycle):
    def __init__(self, store, *, scope):
        self.store, self.scope, self.executor = store, scope, 'Codex'
        self.entry, self.packet, checkpoint = trust.checkpoint()
        require(all(scope[key] == value for key, value in checkpoint.items()), 'TCB_SCOPE_DRIFT')
        self.database = Path(scope['database']).resolve(strict=True)
        require(scope['database'] == str(self.database) and self.database.stat().st_nlink == 1,
                'PERSONAL_MAC_TARGET_ALIAS')
        self.activation_hash = None
        if scope['environment'] == 'PRODUCTION':
            require(self.database == Path(self.entry['database']), 'PERSONAL_MAC_PRODUCTION_TARGET')
            self.activation_hash = verify_activation(store, scope)
        else:
            require(scope['environment'] == 'ISOLATED_FIXTURE' and
                    lifecycle.isolated_store(partial.ROOT, self.database) and
                    not self.database.samefile(self.entry['database']), 'PERSONAL_MAC_DISPOSABLE_TARGET')
        self.manifest_hash = digest(personal_manifest())
        require(trust.sha256_file(POLICY) == POLICY_HASH and
                scope['executableManifestHash'] == self.manifest_hash, 'PERSONAL_MAC_EXECUTABLE_DRIFT')
        self.parent = partial.ca.read(store.file('grant.json'))
        self.parent_hash = digest(self.parent['payload'])
        self.authority = partial.ca.read(store.file('reviewer.json'))
        self.provenance = partial.ca.read(store.file('provenance.json'))
        decision_file = store.file('decision.json')
        decision = partial.ca.read(decision_file)
        self.review = {'payload': decision, 'sha256': digest(decision)}
        self.review_file_hash = trust.sha256_file(decision_file)

    def gate(self, db, operation, *, settled_read=False):
        parent = self.parent['payload']
        require(digest(personal_manifest()) == self.manifest_hash, 'PERSONAL_MAC_EXECUTABLE_DRIFT')
        if self.activation_hash:
            require(verify_activation(self.store, self.scope) == self.activation_hash and
                    parent['activationHash'] == self.activation_hash and
                    parent['forbiddenOperations'] == list(trust.EXCLUSIONS) and
                    parent['startCheckpoint'] == 'REGISTERED_PARTIAL_PROFILE',
                    'PERSONAL_MAC_ACTIVATION_BINDING')
            release.not_revoked(db, self.activation_hash)
        now = release.now()
        expires = trust.instant(parent['expiresAt'])
        if settled_read:
            now = min(now, expires - trust.timedelta(microseconds=1))
        start = trust.instant(parent['validFrom'])
        require(start <= now < expires and expires - start <= trust.timedelta(days=7),
                'PERSONAL_MAC_GRANT_INACTIVE')
        require(parent['contract'] == 'vn30-personal-mac-grant-v1' and parent['policyHash'] == POLICY_HASH and
                parent['scope'] == self.scope and parent['executor'] == 'Codex' and
                parent['targetStage'] == 'PRODUCTION_CLOSED' and
                parent['allowedOperations'] == list(trust.OPERATIONS) and operation in trust.OPERATIONS and
                type(parent['maximumRetries']) is int and 0 <= parent['maximumRetries'] <= 2,
                'PERSONAL_MAC_GRANT_SCOPE')
        origin = trust.urlsplit(self.scope['origin'])
        require(origin.scheme == 'http' and origin.hostname == '127.0.0.1' and
                origin.netloc == f'127.0.0.1:{origin.port}' and
                not origin.path and not origin.query and not origin.fragment, 'PERSONAL_MAC_LOOPBACK_REQUIRED')
        require(parent['reviewDecisionHash'] == self.review['sha256'] and
                parent['reviewerAuthorityHash'] == digest(self.authority) and
                parent['provenanceHash'] == digest(self.provenance), 'PERSONAL_MAC_REVIEW_BINDING')
        require(self.parent == partial.ca.read(self.store.file('grant.json')) and
                self.authority == partial.ca.read(self.store.file('reviewer.json')) and
                self.provenance == partial.ca.read(self.store.file('provenance.json')) and
                self.review_file_hash == trust.sha256_file(self.store.file('decision.json')),
                'PERSONAL_MAC_AUTHORITY_DRIFT')
        statement = f'Authorize exact Personal Mac lifecycle {self.parent_hash} for COMPANY_ASSESSMENT_ONLY'
        require(self.parent['ownerAuthority'] == 'PROJECT_OWNER' and self.parent['statement'] == statement and
                self.store.file('owner-authorization.txt').read_text().strip() == statement,
                'PERSONAL_MAC_OWNER_AUTHORITY')
        require(not os.path.lexists(self.store.directory / f'{self.parent_hash}.revoked.json'),
                'PERSONAL_MAC_GRANT_REVOKED')
        partial.check_admitted_target(db, self.packet['admittedDataset'])
        release.not_revoked(db, self.parent_hash, self.entry['registration']['sha256'], self.manifest_hash,
                            self.review['sha256'], digest(self.authority), digest(self.provenance))

    def perform(self, db, chain, operation, evidence):
        if operation != 'CA01_ACCEPT':
            return super().perform(db, chain, operation, evidence)
        decision, reviewer, provenance = self.review['payload'], self.authority, self.provenance
        review = decision['review']
        require(provenance['contract'] == 'personal-mac-owner-review-provenance-v1' and
                provenance['ownerAuthority'] == 'PROJECT_OWNER' and
                provenance['reviewerReference'] == reviewer['reference'] and
                provenance['decisionFileSha256'] == self.review_file_hash and
                provenance['decisionHash'] == self.review['sha256'] and
                bool(provenance['independentSourceReference'].strip()) and
                provenance['independentAuthorshipAttested'] is True and
                provenance['analystReference'] == review['analystReference'] == reviewer['analystReference'] and
                reviewer['reference'] not in (review['analystReference'], self.executor),
                'PERSONAL_MAC_REVIEW_PROVENANCE')
        require(decision['contract'] == 'company-assessment-owner-attested-review-v1' and
                decision['reviewerAuthorityHash'] == digest(reviewer) and
                decision['reviewRequestHash'] == self.scope['reviewRequestHash'] and
                decision['disposition'] == 'ACCEPTED', 'PERSONAL_MAC_REVIEW_SUBJECT')
        reviewed = partial.verify_independent_review(self.packet, review, reviewer)
        require(reviewed <= trust.instant(provenance['receivedAt']) <=
                trust.instant(provenance['attestedAt']) <= release.now(), 'PERSONAL_MAC_REVIEW_CHRONOLOGY')
        subject = {'candidateHash': digest(self.packet), 'reviewRequestHash': self.scope['reviewRequestHash'],
                   'reviewerAuthorityHash': digest(reviewer), 'reviewDecisionHash': self.review['sha256'],
                   'provenanceHash': digest(provenance), 'reviewerProvenance': 'OWNER_ATTESTED'}
        return subject, {'status': 'ACCEPTED_INDEPENDENT_REVIEW', 'history': lifecycle.historical_fingerprint(db)}

    def card(self, chain):
        scoring, card = lifecycle.card_from_review(self.packet, self.parent_hash, self.manifest_hash,
                                                  chain[0], self.review)
        card['formalReview']['provenance'] = 'OWNER_ATTESTED'
        card['formalReview']['provenanceHash'] = digest(self.provenance)
        if len(chain) > 1:
            require(chain[1]['subject'] == scoring and chain[1]['outcome']['cardHash'] == digest(card),
                    'LIFECYCLE_SCORING_RECEIPT_MISMATCH')
        return scoring, card


def production_scope():
    entry, _, checkpoint = trust.checkpoint()
    return {**checkpoint, 'database': entry['database'], 'origin': ORIGIN, 'environment': 'PRODUCTION',
            'executableManifestHash': digest(personal_manifest()), 'cleanupAllowlist': {}}


def prepare_grant(store, scope):
    activation_hash = verify_activation(store, scope)
    window = partial.ca.read(store.file('grant-window.json'))
    decision = partial.ca.read(store.file('decision.json'))
    reviewer = partial.ca.read(store.file('reviewer.json'))
    provenance = partial.ca.read(store.file('provenance.json'))
    start, end = (trust.instant(window[key]) for key in ('validFrom', 'expiresAt'))
    require(start < end and end - start <= trust.timedelta(days=7), 'PERSONAL_MAC_GRANT_WINDOW')
    payload = {'contract': 'vn30-personal-mac-grant-v1', 'policyHash': POLICY_HASH,
               'scope': scope, 'executor': 'Codex', 'activationHash': activation_hash,
               'startCheckpoint': 'REGISTERED_PARTIAL_PROFILE', 'targetStage': 'PRODUCTION_CLOSED',
               'allowedOperations': list(trust.OPERATIONS), 'forbiddenOperations': list(trust.EXCLUSIONS),
               'maximumRetries': 2, 'validFrom': window['validFrom'], 'expiresAt': window['expiresAt'],
               'reviewDecisionHash': digest(decision), 'reviewerAuthorityHash': digest(reviewer),
               'provenanceHash': digest(provenance)}
    return {'payload': payload, 'sha256': digest(payload),
            'statement': f'Authorize exact Personal Mac lifecycle {digest(payload)} for COMPANY_ASSESSMENT_ONLY'}


def verify_deployed_route():
    from urllib.error import HTTPError
    from urllib.request import build_opener, ProxyHandler
    opener = build_opener(ProxyHandler({}), lifecycle.NoRedirect)
    try:
        response = opener.open(ORIGIN + '/api/company-assessment/TCB', timeout=5)
    except HTTPError as error:
        if error.code != 404:
            raise
        response = error
    with response:
        require(response.headers.get('X-VN30-TCB-Authority') == 'personal-mac-v1',
                'PERSONAL_MAC_PRODUCTION_ROUTE_NOT_DEPLOYED')


def main():
    import argparse
    import json
    import sys
    parser = argparse.ArgumentParser(allow_abbrev=False)
    parser.add_argument('--mode', choices=('prepare-activation', 'prepare-grant', 'read', 'resume'), required=True)
    args = parser.parse_args()
    try:
        directory = os.environ.get('VN30_TCB_PERSONAL_MAC_HOST')
        if args.mode == 'read' and not directory:
            print('null')
            return 0
        scope = production_scope()
        if args.mode == 'prepare-activation':
            subject = activation_subject(scope)
            print(json.dumps({'subject': subject, 'sha256': digest(subject), 'scope': scope, 'statement':
                f'Activate exact Personal Mac production bridge {digest(subject)} for COMPANY_ASSESSMENT_ONLY'}))
            return 0
        require(directory, 'PERSONAL_MAC_HOST_NOT_ENROLLED')
        store = LocalAuthority(directory)
        require(not store.directory.is_relative_to(partial.ROOT) and
                not lifecycle.isolated_store(partial.ROOT, store.directory), 'PERSONAL_MAC_PRODUCTION_CUSTODY')
        if args.mode == 'prepare-grant':
            print(json.dumps(prepare_grant(store, scope)))
            return 0
        if args.mode == 'read' and not (store.directory / 'grant.json').exists():
            print('null')
            return 0
        runner = PersonalMacLifecycle(store, scope=scope)
        if args.mode == 'read':
            print(json.dumps(runner.read()))
        else:
            verify_deployed_route()
            for _ in trust.OPERATIONS:
                receipt = runner.advance()
                print(json.dumps(receipt), flush=True)
                if receipt['operation'] == 'CLOSE':
                    break
        return 0
    except (OSError, KeyError, ValueError, TypeError) as error:
        print(json.dumps({'status': 'BLOCKED', 'reason': str(error)}), file=sys.stderr)
        return 1


if __name__ == '__main__':
    raise SystemExit(main())
