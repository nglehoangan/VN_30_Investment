"""Serial TCB delegation overlay. Each successful stage commits with its receipt."""
from contextlib import closing
import json
from pathlib import Path
from urllib.request import HTTPRedirectHandler, build_opener

from tools.maintenance.campaign_retention import isolated_store
from tools.scoring import tcb_lifecycle_delegation as trust

partial = trust.partial
release = partial.release
require = trust.require
digest = partial.digest
TABLE = 'tcb_delegated_lifecycle_receipt'
FAILURES = 'tcb_delegated_lifecycle_failure'
ROOT = partial.ROOT
POLICY = partial.DIRECTORY / 'VN30_LIVE_SCORING_LIFECYCLE_DELEGATION_PROPOSAL_v1.0.md'


def manifest():
    require(trust.sha256_file(POLICY) == trust.POLICY_HASH, 'LIVE_POLICY_DRIFT')
    files = [Path(__file__), Path(trust.__file__), POLICY,
             ROOT / 'tools/scoring/delegated_approval.py',
             ROOT / 'tools/scoring/vn30_delegation_operator.py',
             ROOT / 'proxy.ts',
             ROOT / 'app/server/tcb-delegated-publication.ts',
             ROOT / 'app/api/company-assessment/tcb-delegated/route.ts',
             ROOT / 'app/company-assessment/tcb-delegated/page.tsx']
    return [partial.ca.source_pin(path) for path in files]


class NoRedirect(HTTPRedirectHandler):
    def redirect_request(self, *args, **kwargs):
        return None


def http_evidence(origin, expected):
    opener = build_opener(NoRedirect)
    bodies = []
    for route in ('/api/company-assessment/TCB', '/company-assessment/TCB'):
        with opener.open(origin + route, timeout=10) as response:
            body = response.read(2_000_001)
            require(response.status == 200 and len(body) <= 2_000_000, 'TCB_HTTP_READBACK')
            bodies.append(body.decode('utf-8'))
    partial.verify_public_readback(*bodies, expected)
    return {'origin': origin, 'apiSha256': partial.sha256(bodies[0].encode()).hexdigest(),
            'htmlSha256': partial.sha256(bodies[1].encode()).hexdigest(),
            'publicationHash': expected['publicationHash']}


def card_from_review(packet, parent_hash, manifest_hash, acceptance, signed_review):
    review = signed_review['payload']['review']
    at = acceptance['recordedAt']
    identity = packet['identity']
    scoring = {'parentHash': parent_hash, 'acceptanceHash': digest(acceptance),
               'candidateHash': digest(packet), 'datasetHash': packet['admittedDataset']['hash'],
               'reviewHash': digest(review), 'executableManifestHash': manifest_hash}
    score_hash = digest(scoring)
    authority = {'sha256': parent_hash, 'operation': 'CA02_SCORE', 'subjectHash': score_hash}
    method = {'methodology_id': packet['methodologyId'], 'family': 'SCORING',
              'semantic_version': packet['methodologyVersion'], 'approval_reference': parent_hash,
              'effective_date': at[:10], 'configuration_reference': manifest_hash,
              'implementation_identity': packet['profile'], 'governing_document_reference': str(POLICY.relative_to(ROOT)),
              'recorded_at': at, 'governance_status': 'APPROVED', 'intended_use': 'PRODUCTION'}
    card = {**packet, 'id': f"tcb-company-{identity['cutoff']}-{score_hash[:16]}",
            'contract': 'formal-company-assessment-v1', 'status': 'OFFICIAL_LIMITED',
            'scoringValidity': 'VALID_PARTIAL_COVERAGE', 'reviewMode': 'INDEPENDENT_FORMAL',
            'formalReview': {'sha256': signed_review['sha256']},
            'reviewPolicy': {'sha256': digest(acceptance)}, 'formalAuthority': authority,
            'reviewerAuthority': {'sha256': signed_review['payload']['reviewerAuthorityHash']},
            'calculatedAt': at, 'datasetHash': scoring['datasetHash'], 'reviewHash': scoring['reviewHash'],
            'executablePayloadHash': score_hash, 'codeHash': manifest_hash, 'configurationHash': manifest_hash,
            'formalScoringAuthorized': True, 'publicationEligibility': 'REQUIRES_EXACT_RELEASE',
            'formalLifecycle': {row['id']: review['rubrics'][row['id']]['lifecycle']
                                for row in packet['rubrics'] if row['status'] == 'PROVISIONAL'},
            'methodology': method, 'methodologyHash': digest(method)}
    return scoring, card


def historical_fingerprint(db, card_id=None):
    tables = ('current_score_artifact', 'analytical_artifact')
    return {table: digest(db.execute(f'SELECT * FROM {table} WHERE id IS NOT ? ORDER BY id', (card_id,)).fetchall())
            for table in tables}


class Lifecycle:
    def __init__(self, store, signed_parent, authority, signed_review, *, scope, executor, reviewer_key,
                 live_host=None):
        self.store, self.parent = store, signed_parent
        self.authority, self.review = authority, signed_review
        self.scope, self.executor, self.reviewer_key = scope, executor, reviewer_key
        self.entry, self.packet, checkpoint = trust.checkpoint()
        require(all(scope[key] == value for key, value in checkpoint.items()), 'TCB_SCOPE_DRIFT')
        self.database = Path(scope['database']).resolve(strict=True)
        production = Path(self.entry['database'])
        require(scope['database'] == str(self.database) and self.database.stat().st_nlink == 1,
                'LIFECYCLE_TARGET_ALIAS')
        if scope['environment'] == 'PRODUCTION':
            require(live_host and self.database == production and
                    live_host['scope'] == scope and live_host['executor'] == executor and
                    store.directory == Path(live_host['operatorStore']) and
                    trust.sha256_file(store.key) == live_host['ownerKeySha256'],
                    'TRUSTED_PRODUCTION_HOST_REQUIRED')
        else:
            require(scope['environment'] == 'ISOLATED_FIXTURE' and isolated_store(ROOT, self.database) and
                    not self.database.samefile(production), 'DISPOSABLE_RELEASE_TARGET_REQUIRED')
        self.manifest_hash = digest(manifest())
        require(scope['executableManifestHash'] == self.manifest_hash, 'LIVE_EXECUTABLE_DRIFT')
        self.parent_hash = signed_parent['sha256']

    def gate(self, db, operation, *, settled_read=False):
        now = release.now()
        parent = self.parent['payload']
        if settled_read:
            now = min(now, trust.instant(parent['expiresAt']) - trust.timedelta(microseconds=1))
        trust.validate_grant(self.store, self.parent, scope=self.scope, executor=self.executor,
                             operation=operation, now=now)
        require(digest(manifest()) == self.manifest_hash, 'LIVE_EXECUTABLE_DRIFT')
        partial.check_admitted_target(db, self.packet['admittedDataset'])
        release.not_revoked(db, self.parent_hash, self.entry['registration']['sha256'],
                            self.manifest_hash, trust.digest_json(self.authority), self.review['sha256'])

    def receipts(self, db):
        rows = db.execute(f'SELECT body, hash FROM {TABLE} WHERE parent=? ORDER BY sequence',
                          (self.parent_hash,)).fetchall()
        chain = []
        for index, (raw, value_hash) in enumerate(rows):
            value = json.loads(raw)
            operation_id = digest({key: value[key] for key in ('parentHash', 'operation', 'subjectHash')})
            require(index < len(trust.OPERATIONS) and digest(value) == value_hash and
                    value['parentHash'] == self.parent_hash and value['operationId'] == operation_id and
                    value['validatorHash'] == self.manifest_hash and value['executor'] == self.executor and
                    value['target'] == self.scope['database'] and
                    value['operation'] == trust.OPERATIONS[index] and
                    value['previousReceipt'] == (digest(chain[-1]) if chain else None) and
                    value['subjectHash'] == digest(value['subject']), 'LIFECYCLE_RECEIPT_DRIFT')
            chain.append(value)
        return chain

    def card(self, chain):
        scoring, card = card_from_review(self.packet, self.parent_hash, self.manifest_hash, chain[0], self.review)
        if len(chain) > 1:
            require(chain[1]['subject'] == scoring and chain[1]['outcome']['cardHash'] == digest(card),
                    'LIFECYCLE_SCORING_RECEIPT_MISMATCH')
        return scoring, card

    def release_binding(self, db, card):
        require(release.score_row(db, card) == digest(card), 'LIFECYCLE_MATERIALIZATION_REQUIRED')
        rows = release.catalog_rows(db, card)
        predecessor = next((row[2] for row in rows if row[0] != card['id']), None)
        qualified = {'scorecard': release.release_subject(card), 'deploymentManifest': manifest(),
                     'target': self.scope['database'], 'origin': self.scope['origin']}
        subject = {**qualified['scorecard'], 'manifestHash': self.manifest_hash, 'qualifiedReleaseHash': digest(qualified),
                   'target': self.scope['database'], 'origin': self.scope['origin'], 'predecessor': predecessor}
        return subject

    def readback(self, db, chain):
        _, card = self.card(chain)
        subject = self.release_binding(db, card)
        require(chain[2]['subject'] == {**release.release_subject(card), 'target': str(self.database)} and
                chain[2]['outcome']['scorecardHash'] == digest(card), 'LIFECYCLE_MATERIALIZATION_RECEIPT_MISMATCH')
        require(chain[3]['subject'] == {**subject, 'permission': 'READ'} and
                chain[4]['subject'] == {**subject, 'permission': 'PUBLISH', 'readReceipt': digest(chain[3])},
                'LIFECYCLE_RELEASE_RECEIPT_MISMATCH')
        approval = {'sha256': digest(chain[4]['subject'])}
        release.check_scoring_revocation(db, card)
        release.not_revoked(db, card['id'], digest(card), approval['sha256'], digest(chain[3]), digest(chain[4]))
        result = partial.publication(db, card, approval)
        require(result and result['publicationHash'] == chain[4]['outcome']['publicationHash'],
                'LIFECYCLE_PUBLICATION_REQUIRED')
        return result

    def read(self):
        with self.store.lock(), closing(release.open_db(self.database)) as db, db:
            db.execute('BEGIN')
            if not db.execute("SELECT 1 FROM sqlite_master WHERE type='table' AND name=?", (TABLE,)).fetchone():
                return None
            chain = self.receipts(db)
            if len(chain) < 5:
                return None
            self.gate(db, 'CA03_READ', settled_read=len(chain) == len(trust.OPERATIONS))
            return self.readback(db, chain)

    def advance(self):
        """Commit the next effect, or reconcile the existing closed lifecycle."""
        observed = self.read()
        with closing(release.open_db(self.database)) as snapshot:
            exists = snapshot.execute("SELECT 1 FROM sqlite_master WHERE type='table' AND name=?", (TABLE,)).fetchone()
            pending_readback = exists and len(self.receipts(snapshot)) == 5
        evidence = error = None
        if pending_readback and observed:
            try:
                evidence = http_evidence(self.scope['origin'], observed)
            except (ValueError, OSError) as failure:
                error = failure
        with self.store.lock(), closing(release.open_db(self.database, True)) as db, db:
            db.execute('BEGIN IMMEDIATE')
            self.gate(db, 'CA01_ACCEPT', settled_read=True)
            db.execute(f"""CREATE TABLE IF NOT EXISTS {TABLE} (
                parent TEXT NOT NULL, sequence INTEGER NOT NULL, operation_id TEXT NOT NULL UNIQUE,
                body TEXT NOT NULL, hash TEXT NOT NULL, PRIMARY KEY(parent, sequence))""")
            chain = self.receipts(db)
            if len(chain) == len(trust.OPERATIONS):
                self.readback(db, chain)
                return chain[-1]
            operation = trust.OPERATIONS[len(chain)]
            return self.commit_stage(db, chain, operation, evidence, error)

    def commit_stage(self, db, chain, operation, evidence, readback_error):
        self.gate(db, operation)
        db.execute(f"""CREATE TABLE IF NOT EXISTS {FAILURES} (
            parent TEXT, operation TEXT, attempted_at TEXT, failure_type TEXT)""")
        failures = db.execute(f'SELECT count(*) FROM {FAILURES} WHERE parent=? AND operation=?',
                              (self.parent_hash, operation)).fetchone()[0]
        require(failures <= self.parent['payload']['maximumRetries'], 'LIFECYCLE_RETRY_LIMIT')
        db.execute('SAVEPOINT lifecycle_stage')
        try:
            if operation == 'PRODUCTION_READBACK' and readback_error:
                raise readback_error
            subject, outcome = self.perform(db, chain, operation, evidence)
            self.gate(db, operation)
            record = {'contract': 'vn30-live-lifecycle-child-v1', 'parentHash': self.parent_hash,
                      'operation': operation, 'subject': subject, 'subjectHash': digest(subject),
                      'previousReceipt': digest(chain[-1]) if chain else None,
                      'executor': self.executor, 'target': str(self.database),
                      'validatorHash': self.manifest_hash, 'recordedAt': release.now().isoformat(),
                      'outcome': outcome}
            record['operationId'] = digest({key: record[key] for key in ('parentHash', 'operation', 'subjectHash')})
            db.execute(f'INSERT INTO {TABLE} VALUES (?,?,?,?,?)',
                       (self.parent_hash, len(chain), record['operationId'], partial.canonical(record), digest(record)))
        except Exception as error:
            db.execute('ROLLBACK TO lifecycle_stage')
            db.execute('RELEASE lifecycle_stage')
            db.execute(f'INSERT INTO {FAILURES} VALUES (?,?,?,?)',
                       (self.parent_hash, operation, release.now().isoformat(), type(error).__name__))
            db.commit()
            raise
        db.execute('RELEASE lifecycle_stage')
        return record

    def perform(self, db, chain, operation, evidence):
        if operation == 'CA01_ACCEPT':
            subject = trust.verify_ca01(self.packet, self.scope, self.authority, self.review,
                                        trusted_key=self.reviewer_key, executor=self.executor)
            return subject, {'status': 'ACCEPTED_INDEPENDENT_REVIEW', 'history': historical_fingerprint(db)}
        scoring, card = self.card(chain)
        if operation == 'CA02_SCORE':
            return scoring, {'cardHash': digest(card), 'status': card['status'], 'fullScore': None}
        if operation == 'MATERIALIZE':
            subject = {**release.release_subject(card), 'target': str(self.database)}
            return subject, partial.persist(db, card)
        release_subject = self.release_binding(db, card)
        if operation == 'CA03_READ':
            return {**release_subject, 'permission': 'READ'}, {'status': 'AUTHORIZED_ON_ACTIVATION'}
        if operation == 'CA03_PUBLISH':
            require(chain[3]['subject'] == {**release_subject, 'permission': 'READ'},
                    'LIFECYCLE_READ_PERMISSION_REQUIRED')
            subject = {**release_subject, 'permission': 'PUBLISH', 'readReceipt': digest(chain[3])}
            result = partial.publication(db, card, {'sha256': digest(subject)}, write=True)
            return subject, {'publicationHash': result['publicationHash']}
        if operation == 'PRODUCTION_READBACK':
            result = self.readback(db, chain)
            require(evidence and evidence['publicationHash'] == result['publicationHash'],
                    'LIFECYCLE_HTTP_EVIDENCE_REQUIRED')
            require(db.execute('PRAGMA integrity_check').fetchone() == ('ok',), 'LIFECYCLE_INTEGRITY')
            return release_subject, {**evidence, 'integrity': 'ok'}
        if operation == 'REVERSIBLE_CLEANUP':
            require(self.scope['cleanupAllowlist'] == {}, 'LIFECYCLE_ARCHIVE_HANDLER_REQUIRED')
            retained = [partial.ca.source_pin(path) for path in sorted(partial.DIRECTORY.iterdir())
                        if path.is_file() and not path.is_symlink()]
            return {'readbackReceipt': digest(chain[5]), 'allowlist': {}, 'retained': retained}, {
                'status': 'NO_ELIGIBLE_FILES'}
        require(operation == 'CLOSE', 'LIFECYCLE_UNKNOWN_OPERATION')
        self.readback(db, chain)
        require(historical_fingerprint(db, card['id']) == chain[0]['outcome']['history'],
                'LIFECYCLE_HISTORICAL_RECORDS_CHANGED')
        require(db.execute('PRAGMA integrity_check').fetchone() == ('ok',), 'LIFECYCLE_INTEGRITY')
        return {'receipts': [digest(receipt) for receipt in chain]}, {'status': 'PRODUCTION_CLOSED',
                                                                       'environment': self.scope['environment']}


def trusted_host_file(path):
    import os
    path = Path(path)
    require(path.is_absolute() and path.resolve(strict=True) == path and
            not path.is_relative_to(ROOT) and not isolated_store(ROOT, path) and path.is_file() and
            path.stat().st_uid in (0, os.geteuid()) and not path.stat().st_mode & 0o022,
            'LIFECYCLE_HOST_FILE_UNTRUSTED')
    return path


def production_payload(host):
    """Derive the unsigned exact payload from the enrolled host records."""
    entry, _, checkpoint = trust.checkpoint()
    require(host['scope']['environment'] == 'PRODUCTION' and
            host['scope']['database'] == entry['database'] and
            host['scope']['executableManifestHash'] == digest(manifest()) and
            host['scope']['cleanupAllowlist'] == {} and
            all(host['scope'][key] == value for key, value in checkpoint.items()),
            'LIFECYCLE_HOST_SCOPE')
    store = trust.LifecycleOperatorStore(host['operatorStore'])
    trusted_host_file(store.key)
    require(trust.sha256_file(store.key) == host['ownerKeySha256'], 'LIFECYCLE_OWNER_KEY_UNTRUSTED')
    reviewer = partial.ca.read(trusted_host_file(host['reviewerAuthority']))
    reviewer_key = trusted_host_file(host['reviewerPublicKey'])
    require(host['scope']['reviewerAuthorityHash'] == trust.digest_json(reviewer) and
            reviewer['reviewerKeySha256'] == trust.sha256_file(reviewer_key), 'LIFECYCLE_REVIEWER_NOT_ENROLLED')
    start, end = trust.instant(host['validFrom']), trust.instant(host['expiresAt'])
    require(start < end and end - start <= trust.timedelta(days=7), 'LIFECYCLE_HOST_VALIDITY')
    require(trust.IDENTIFIER.fullmatch(host['grantId']), 'LIFECYCLE_GRANT_ID')
    return {'contract': 'vn30-live-lifecycle-delegation-v1', 'id': host['grantId'],
            'policyHash': trust.POLICY_HASH, 'scope': host['scope'], 'executor': host['executor'],
            'startCheckpoint': 'REGISTERED_PARTIAL_PROFILE', 'targetStage': 'PRODUCTION_CLOSED',
            'allowedOperations': list(trust.OPERATIONS), 'forbiddenOperations': list(trust.EXCLUSIONS),
            'maximumRetries': 2, 'validFrom': host['validFrom'], 'expiresAt': host['expiresAt']}


def main():
    import argparse
    import os
    import sys
    parser = argparse.ArgumentParser(allow_abbrev=False)
    parser.add_argument('--mode', choices=('read', 'prepare-grant', 'resume'), required=True)
    mode = parser.parse_args().mode
    try:
        config = os.environ.get('VN30_TCB_LIFECYCLE_HOST')
        if not config and mode == 'read':
            entry, _, _ = trust.checkpoint()
            print(json.dumps(partial.execute('read', 'TCB', entry['database'])))
            return 0
        require(config, 'TCB_PRODUCTION_HOST_NOT_ENROLLED')
        host = partial.ca.read(trusted_host_file(config))
        payload = production_payload(host)
        if mode == 'prepare-grant':
            print(trust.partial.canonical({'payload': payload, 'sha256': trust.digest_json(payload)}))
            return 0
        store = trust.LifecycleOperatorStore(host['operatorStore'])
        grant_file = store.path(payload['id'], 'delegation')
        decision_file = Path(host['reviewDecision'])
        if mode == 'read' and (not grant_file.exists() or not decision_file.exists()):
            print('null')
            return 0
        require(grant_file.is_file(), 'TCB_EXACT_PRODUCTION_GRANT_REQUIRED')
        signed = store.load(payload['id'])
        require(signed['payload'] == payload, 'LIFECYCLE_SIGNED_HOST_SCOPE_MISMATCH')
        require(decision_file.is_file(), 'TCB_SIGNED_INDEPENDENT_REVIEW_REQUIRED')
        runner = Lifecycle(store, signed, partial.ca.read(trusted_host_file(host['reviewerAuthority'])),
                           partial.ca.read(trusted_host_file(decision_file)), scope=payload['scope'],
                           executor=payload['executor'], reviewer_key=trusted_host_file(host['reviewerPublicKey']),
                           live_host=host)
        if mode == 'read':
            print(json.dumps(runner.read()))
        else:
            for _ in trust.OPERATIONS:
                receipt = runner.advance()
                print(json.dumps(receipt), flush=True)
                if receipt['operation'] == 'CLOSE':
                    return 0
        return 0
    except (OSError, ValueError, KeyError, TypeError) as error:
        print(json.dumps({'status': 'BLOCKED', 'reason': str(error)}), file=sys.stderr)
        return 1


if __name__ == '__main__':
    raise SystemExit(main())
