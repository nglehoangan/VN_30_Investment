"""Owner and reviewer signatures are generated only for disposable fixtures."""
from contextlib import closing
from datetime import timedelta
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
import json
import os
from pathlib import Path
import sqlite3
import subprocess
from tempfile import TemporaryDirectory
from threading import Thread
from unittest import TestCase
from unittest.mock import patch

from tools.scoring import tcb_lifecycle_delegation as pilot
from tools.scoring import tcb_delegated_lifecycle as lifecycle
from tools.scoring import tcb_personal_mac_lifecycle as local
from tools.scoring.vn30_delegation_operator import envelope, REVOCATION


def fixture_key(directory, label):
    private = directory / f'{label}-private.pem'
    public = directory / f'{label}-public.pem'
    subprocess.run(['/usr/bin/openssl', 'genpkey', '-algorithm', 'RSA', '-out', str(private),
                    '-pkeyopt', 'rsa_keygen_bits:2048'], check=True, capture_output=True)
    subprocess.run(['/usr/bin/openssl', 'pkey', '-in', str(private), '-pubout', '-out', str(public)],
                   check=True, capture_output=True)
    return private, public


class LifecycleDelegationTests(TestCase):
    def test_signed_ca01_preflight_and_authority_rejections(self):
        entry, packet, scope = pilot.checkpoint()
        now = pilot.partial.release.now()
        runner = None

        class Readback(BaseHTTPRequestHandler):
            def do_GET(self):
                result = runner.read()
                if self.path == '/api/company-assessment/TCB':
                    body = json.dumps(result)
                else:
                    body = ('<h1>TCB — Company Assessment Score</h1>2026-11-30'
                            '<dl><dt>Full score</dt><dd>Not Rated</dd><dt>Assessed points</dt><dd>43/96</dd>'
                            '<dt>Weighted coverage</dt><dd>96%</dd><dt>Numeric rubrics</dt><dd>22/23</dd>'
                            '<dt>Confirmed current</dt><dd>19</dd><dt>Provisional</dt><dd>3</dd>'
                            '<dt>Unrated</dt><dd>RG-RISK — N/R</dd><dt>Investment actionability</dt><dd>BLOCKED</dd></dl>')
                self.send_response(200)
                self.end_headers()
                self.wfile.write(body.encode())

        with TemporaryDirectory() as temp, ThreadingHTTPServer(('127.0.0.1', 0), Readback) as server:
            directory = Path(temp)
            owner_key, _ = fixture_key(directory, 'owner')
            reviewer_key, reviewer_public = fixture_key(directory, 'reviewer')
            db = directory / 'test.sqlite'
            with closing(pilot.partial.release.open_db(entry['database'])) as source, closing(sqlite3.connect(db)) as dest:
                source.backup(dest)
            authority = {'contract': 'company-assessment-independent-reviewer-v1',
                         'role': 'INDEPENDENT_FORMAL_REVIEWER', 'scope': packet['identity'],
                         'reference': 'reviewer', 'analystReference': 'analyst',
                         'reviewerKeySha256': pilot.sha256_file(reviewer_public), 'recordedAt': now.isoformat()}
            scope.update(database=str(db.resolve()), origin=f'http://127.0.0.1:{server.server_port}',
                         environment='ISOLATED_FIXTURE', executableManifestHash=lifecycle.digest(lifecycle.manifest()),
                         reviewerAuthorityHash=pilot.digest_json(authority), cleanupAllowlist={})
            store = pilot.LifecycleOperatorStore(directory)
            grant = {'contract': 'vn30-live-lifecycle-delegation-v1', 'id': 'fixture',
                     'policyHash': pilot.POLICY_HASH, 'scope': scope, 'executor': 'operator',
                     'startCheckpoint': 'REGISTERED_PARTIAL_PROFILE', 'targetStage': 'PRODUCTION_CLOSED',
                     'allowedOperations': list(pilot.OPERATIONS), 'forbiddenOperations': list(pilot.EXCLUSIONS),
                     'maximumRetries': 2, 'validFrom': now.isoformat(),
                     'expiresAt': (now + timedelta(hours=1)).isoformat()}
            signed = envelope(grant, owner_key)
            store.path('fixture', 'delegation').write_text(json.dumps(signed))
            rows = {}
            for row in packet['rubrics']:
                record = {'assessmentHash': pilot.partial.digest(row),
                          'disposition': 'ACCEPTED_GENUINE_NR' if row['status'] == 'N/R' else 'ACCEPTED_WITH_LIMITATIONS',
                          'verifiedChecks': sorted(pilot.partial.ca.REVIEW_CHECKS), 'rationale': 'Fixture',
                          'counterevidence': 'Fixture', 'qualifiedEvidence': [packet['draftSource']]}
                if row['status'] == 'PROVISIONAL':
                    record['lifecycle'] = {'historicalOrigin': '2025-12-31', 'reassessmentTriggers': ['Fixture'],
                        'applicability': {'reviewsThrough': '2026-11-30', 'status': 'UPDATE_PENDING',
                                          'validUntil': '2026-11-30', 'applicable': True}}
                rows[row['id']] = record
            review = {'contract': 'company-assessment-formal-review-v1', 'reviewMode': 'INDEPENDENT_FORMAL',
                      'identity': packet['identity'], 'candidateHash': pilot.partial.digest(packet),
                      'methodologyId': packet['methodologyId'], 'datasetHash': packet['admittedDataset']['hash'],
                      'reviewerReference': 'reviewer', 'analystReference': 'analyst',
                      'recordedAt': now.isoformat(), 'rubrics': rows}
            decision = {'contract': 'company-assessment-authenticated-review-v1', 'disposition': 'ACCEPTED',
                        'reviewRequestHash': scope['reviewRequestHash'], 'reviewerAuthorityHash': pilot.digest_json(authority),
                        'review': review}
            signed_review = envelope(decision, reviewer_key)
            def preflight(**overrides):
                options = dict(scope=scope, executor='operator', trusted_key=reviewer_public, now=now)
                options.update(overrides)
                return pilot.ca01_preflight(store, signed, authority, signed_review, **options)
            before = pilot.sha256_file(db)
            result = preflight()
            self.assertEqual(result, preflight())
            self.assertEqual(result['status'], 'PREFLIGHT_ONLY')
            self.assertEqual(len(result['subject']['rubricReviewSubjects']), 23)
            self.assertEqual(result['subject']['candidateHash'], scope['candidateHash'])
            for failure, overrides in [('LIVE_GRANT_SCOPE', {'executor': 'other'}),
                                       ('TCB_SCOPE_DRIFT', {'scope': {**scope, 'candidateHash': '0'*64}}),
                                       ('LIVE_GRANT_INACTIVE', {'now': now + timedelta(hours=2)})]:
                with self.subTest(failure=failure), self.assertRaisesRegex(ValueError, failure):
                    preflight(**overrides)
            with self.assertRaisesRegex(ValueError, 'INVALID_OWNER_PROVENANCE'):
                pilot.verify_ca01(packet, scope, authority, envelope(decision, owner_key),
                                  trusted_key=reviewer_public, executor='operator')
            with self.assertRaisesRegex(ValueError, 'TCB_REVIEW_SEPARATION'):
                pilot.verify_ca01(packet, scope, authority, signed_review, trusted_key=reviewer_public,
                                  executor='reviewer')
            self.assertEqual(pilot.sha256_file(db), before)
            def resume():
                return lifecycle.Lifecycle(store, signed, authority, signed_review, scope=scope,
                                           executor='operator', reviewer_key=reviewer_public)
            runner = resume()
            self.assertIsNone(runner.read())
            self.assertEqual(runner.advance()['operation'], 'CA01_ACCEPT')
            self.assertEqual(resume().advance()['operation'], 'CA02_SCORE')
            original = pilot.partial.persist
            def interrupted(connection, card):
                original(connection, card)
                raise RuntimeError('interrupted before commit')
            with patch.object(pilot.partial, 'persist', side_effect=interrupted):
                with self.assertRaisesRegex(RuntimeError, 'interrupted'):
                    runner.advance()
            with closing(pilot.partial.release.open_db(db)) as connection:
                self.assertEqual(len(runner.receipts(connection)), 2)
                self.assertIsNone(connection.execute("SELECT 1 FROM current_score_artifact WHERE id LIKE 'tcb-company-2026-11-30-%'").fetchone())
            self.assertEqual(resume().advance()['operation'], 'MATERIALIZE')
            self.assertEqual(runner.advance()['operation'], 'CA03_READ')
            self.assertIsNone(runner.read())
            self.assertEqual(resume().advance()['operation'], 'CA03_PUBLISH')
            worker = Thread(target=server.serve_forever, daemon=True)
            worker.start()
            try:
                self.assertEqual(runner.advance()['operation'], 'PRODUCTION_READBACK')
                self.assertEqual(runner.advance()['outcome']['status'], 'NO_ELIGIBLE_FILES')
                closed = runner.advance()
            finally:
                server.shutdown()
                worker.join()
            self.assertEqual(closed['outcome'], {'status': 'PRODUCTION_CLOSED', 'environment': 'ISOLATED_FIXTURE'})
            self.assertEqual(resume().advance(), closed)
            result = runner.read()
            self.assertIsNone(result['card']['companyAssessmentScore'])
            self.assertEqual(result['card']['coverage']['effective'], {'count': 22, 'weight': 96, 'points': 43})
            self.assertEqual(result['card']['missingRubrics'], ['RG-RISK'])
            with closing(pilot.partial.release.open_db(db)) as connection:
                receipts = runner.receipts(connection)
                self.assertEqual(len(receipts), 8)
                self.assertEqual(connection.execute('PRAGMA integrity_check').fetchone(), ('ok',))
            with patch.object(pilot.partial.release, 'now', return_value=now + timedelta(hours=2)):
                self.assertEqual(runner.read(), result)
            with self.assertRaisesRegex(ValueError, 'TRUSTED_PRODUCTION_HOST_REQUIRED'):
                lifecycle.Lifecycle(store, signed, authority, signed_review,
                                    scope={**scope, 'environment': 'PRODUCTION'}, executor='operator',
                                    reviewer_key=reviewer_public)
            store.path('fixture', 'revocation').write_text(json.dumps(envelope(
                {'contract': REVOCATION, 'id': 'fixture', 'delegationHash': signed['sha256'],
                 'revokedAt': now.isoformat()}, owner_key)))
            with self.assertRaisesRegex(ValueError, 'LIVE_GRANT_REVOKED'):
                preflight()
            with self.assertRaisesRegex(ValueError, 'LIVE_GRANT_REVOKED'):
                runner.read()
            if report := os.environ.get('TCB_TEST_RECEIPT_REPORT'):
                Path(report).write_text(json.dumps({
                    'environment': 'ISOLATED_FIXTURE', 'executableManifestHash': lifecycle.digest(lifecycle.manifest()),
                    'receipts': receipts,
                }, indent=2) + '\n')
            local_db = directory / 'personal-mac.sqlite'
            with closing(pilot.partial.release.open_db(entry['database'])) as source, closing(sqlite3.connect(local_db)) as dest:
                source.backup(dest)
            host = directory.resolve() / 'personal-mac'
            host.mkdir(mode=0o700)
            def put(name, value):
                path = host / name
                path.write_text(json.dumps(value) if isinstance(value, dict) else value)
                path.chmod(0o600)
                return path
            local_scope = {**scope, 'database': str(local_db.resolve()),
                           'executableManifestHash': lifecycle.digest(local.personal_manifest())}
            local_decision = {**decision, 'contract': 'company-assessment-owner-attested-review-v1'}
            decision_file = put('decision.json', local_decision)
            put('reviewer.json', authority)
            provenance = {'contract': 'personal-mac-owner-review-provenance-v1', 'ownerAuthority': 'PROJECT_OWNER',
                          'reviewerReference': 'reviewer', 'analystReference': 'analyst', 'decisionHash': lifecycle.digest(local_decision),
                          'decisionFileSha256': pilot.sha256_file(decision_file), 'independentSourceReference': 'ISOLATED_FIXTURE',
                          'independentAuthorshipAttested': True, 'receivedAt': now.isoformat(), 'attestedAt': now.isoformat()}
            put('provenance.json', provenance)
            parent = {**grant, 'contract': 'vn30-personal-mac-grant-v1', 'scope': local_scope, 'executor': 'Codex',
                      'policyHash': local.POLICY_HASH, 'reviewDecisionHash': lifecycle.digest(local_decision),
                      'reviewerAuthorityHash': lifecycle.digest(authority), 'provenanceHash': lifecycle.digest(provenance)}
            statement = f'Authorize exact Personal Mac lifecycle {lifecycle.digest(parent)} for COMPANY_ASSESSMENT_ONLY'
            put('grant.json', {'payload': parent, 'ownerAuthority': 'PROJECT_OWNER', 'statement': statement})
            put('owner-authorization.txt', statement)
            runner = local.PersonalMacLifecycle(local.LocalAuthority(host), scope=local_scope)
            self.assertIsNone(runner.read())
            for field, value, failure in (
                ('executor', 'reviewer', 'PERSONAL_MAC_GRANT_SCOPE'),
                ('expiresAt', now.isoformat(), 'PERSONAL_MAC_GRANT_INACTIVE'),
            ):
                changed = {**parent, field: value}
                put('grant.json', {'payload': changed, 'ownerAuthority': 'PROJECT_OWNER', 'statement': statement})
                with self.assertRaisesRegex(ValueError, failure):
                    local.PersonalMacLifecycle(local.LocalAuthority(host), scope=local_scope).advance()
            put('grant.json', {'payload': parent, 'ownerAuthority': 'PROJECT_OWNER', 'statement': statement})
            put('owner-authorization.txt', 'unrelated statement')
            with self.assertRaisesRegex(ValueError, 'PERSONAL_MAC_OWNER_AUTHORITY'):
                runner.advance()
            put('owner-authorization.txt', statement)
            worker = Thread(target=server.serve_forever, daemon=True)
            worker.start()
            try:
                local_receipts = [runner.advance() for _ in pilot.OPERATIONS]
                self.assertEqual(runner.advance(), local_receipts[-1])
                self.assertEqual(runner.read()['card']['formalReview']['provenance'], 'OWNER_ATTESTED')
                self.assertIsNone(runner.read()['card']['companyAssessmentScore'])
            finally:
                server.shutdown()
                worker.join()
            self.assertEqual(local_receipts[-1]['outcome']['status'], 'PRODUCTION_CLOSED')
            put(f'{runner.parent_hash}.revoked.json', {})
            with self.assertRaisesRegex(ValueError, 'PERSONAL_MAC_GRANT_REVOKED'):
                runner.read()
            if report := os.environ.get('TCB_PERSONAL_MAC_TEST_RECEIPTS'):
                Path(report).write_text(json.dumps(local_receipts, indent=2) + '\n')
