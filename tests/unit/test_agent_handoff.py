"""Isolated handoff tests. No scoring or publication worker is invoked."""
from pathlib import Path
import sys
import tempfile
import unittest
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / 'skills/vn30-rollout-orchestrator/scripts'))
from handoff import Handoff, registry, validate, digest, read, sha256_file

VERSION = 'vn30-20260803-reviewed-20261115'
DAY = '2026-10-30'


class HandoffTests(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.host = Handoff(temp.name, VERSION)
        self.calls = []

    def adapter(self, e):
        self.calls.append(e['skill'])
        return dict(ticker=e['ticker'], executionId=e['executionId'],
                    body=dict(reference='fixture', sha256=digest(e['executionId'])))

    def run_stage(self, fn='intake', inputs=(), adapter=None, symbol='VNM', cutoff=DAY, **kw):
        return self.host.run(fn, symbol, cutoff, 'INDUSTRIAL', list(inputs), adapter or self.adapter, **kw)

    def test_registry_and_six_wrappers(self):
        outputs = {}
        for fn, row in registry().items():
            ids = [outputs[k] for k in row['inputArtifacts']]
            e = self.run_stage(fn, ids)
            self.assertEqual(e['status'], 'COMPLETED', e)
            self.assertEqual(e['nextAction'], 'HANDOFF_ONLY')
            self.assertEqual(self.calls[-1], row['skill'])
            outputs[row['outputArtifact']] = e['outputArtifactId']
            record = read(self.host.path(e['outputArtifactId']))
            self.assertEqual(record['inputArtifactIds'], ids)
            self.assertEqual(record['bodyHash'], digest(record['body']))
            self.assertEqual(record.pop('artifactId'), 'art-' + digest(record))
        self.assertEqual(len(set(self.calls)), 6)

    def test_schema(self):
        e = self.run_stage()
        row = registry()['intake']
        self.assertEqual(validate(e, row), e)
        for bad in (dict(ticker=['VNM']), dict(status='DONE'), dict(checkpoint='LATER'),
                    dict(canTrade=True), dict(outputArtifactId=None), dict(blockers=['BAD']),
                    dict(nextAction=''), dict(inputArtifactIds=['../bad']), dict(createdAt='x')):
            with self.assertRaises(ValueError):
                validate({**e, **bad}, row)

    def test_cache_and_immutable_request(self):
        e = self.run_stage()
        self.assertEqual(self.run_stage(expected_id=e['executionId']), e)
        self.assertEqual(len(self.calls), 1)
        with self.assertRaisesRegex(ValueError, 'IMMUTABLE_REQUEST'):
            self.run_stage(cutoff='2026-10-31', expected_id=e['executionId'])

    def test_successor_and_tamper(self):
        e = self.run_stage()
        key = e['outputArtifactId']
        path = self.host.path(key)
        before = path.read_bytes()
        child = self.run_stage(parent=key, cutoff='2026-10-31')
        self.assertEqual(read(self.host.path(child['outputArtifactId']))['parentArtifactId'], key)
        self.assertEqual(path.read_bytes(), before)
        path.write_bytes(before.replace(b'fixture', b'altered'))
        with self.assertRaisesRegex(ValueError, 'INTEGRITY'):
            self.run_stage()

    def test_cross_ticker_and_future(self):
        key = self.run_stage()['outputArtifactId']
        for kwargs in [dict(symbol='ACB'), dict(cutoff='2026-10-29')]:
            with self.assertRaisesRegex(ValueError, 'ARTIFACT_SCOPE'):
                self.run_stage('market', [key], **kwargs)
        with self.assertRaisesRegex(ValueError, 'ARTIFACT_SCOPE'):
            self.run_stage(parent=key, symbol='ACB')
        for bad in (['VNM'], 'ALL', 'VNM,ACB', '*'):
            with self.assertRaises(ValueError):
                self.run_stage(symbol=bad)

    def test_missing_prerequisite_and_independent_work(self):
        e = self.run_stage('company_assessment')
        self.assertEqual((e['status'], e['blockers']), ('BLOCKED', ['MISSING_EVIDENCE_REVIEW']))
        self.assertFalse(self.calls)
        self.assertEqual(self.run_stage()['status'], 'COMPLETED')

    def test_resume_after_persist_and_repeated_failure(self):
        with patch.object(self.host, 'verify_output', side_effect=ValueError('READBACK_FAILED')):
            for _ in range(2):
                e = self.run_stage()
                self.assertEqual((e['status'], e['checkpoint']), ('FAILED', 'ARTIFACT_PERSISTED'))
        self.host = Handoff(self.host.queue.store, VERSION)
        self.assertEqual(self.run_stage(expected_id=e['executionId'])['status'], 'COMPLETED')
        self.assertEqual(len(self.calls), 1)

    def test_resume_after_analysis(self):
        with patch('handoff.atomic', side_effect=OSError()):
            e = self.run_stage()
            self.assertEqual(e['checkpoint'], 'ANALYSIS_COMPLETED')
        self.assertEqual(self.run_stage(expected_id=e['executionId'])['status'], 'COMPLETED')
        self.assertEqual(len(self.calls), 1)

    def test_gate_and_wrong_output(self):
        def gate(e):
            return dict(ticker=e['ticker'], executionId=e['executionId'], status='REVIEW_REQUIRED',
                        blockers=['REVIEW_MISSING'], nextAction='REQUEST_REVIEW')
        e = self.run_stage(adapter=gate)
        self.assertEqual(e['status'], 'REVIEW_REQUIRED')
        self.assertIsNone(e['outputArtifactId'])
        e = self.run_stage(adapter=lambda x: {**self.adapter(x), 'ticker':'ACB'})
        self.assertEqual(e['blockers'], ['CROSS_TICKER_RESULT'])
        self.assertEqual(e['status'], 'FAILED')

    def test_replay_retention(self):
        h = '09d1e5376a2e70850686aaa3f567d4aac557610e02c1e218f10505d338de8886'
        docs = ROOT / 'docs/architecture'
        manifest = read(docs / 'cleanup-manifest.json')
        pin = manifest['verifiedHistoricalDependencies'][h]
        self.assertEqual(pin['disposition'], 'KEEP_ACTIVE_REPLAY')
        protected = {pin['path'], pin['report'], *(ref['path'] for ref in pin['patches'])}
        self.assertTrue(protected.isdisjoint(manifest['deletions']))
        self.assertTrue(all((ROOT / path).is_file() for path in protected))
        self.assertIs(manifest['phaseG']['phaseH']['runtimeDispatchEnabled'], False)
        self.assertEqual(pin['status'], 'VERIFIED_HISTORICAL_WORKER')
        for ref in pin['patches']:
            self.assertEqual(sha256_file(ROOT / ref['path']), ref['sha256'])
        graph = read(docs / 'agent-stack-reference-graph.json')
        self.assertEqual([r['historicalIdentity'] for r in graph['executablePinDifferences']
                          if r['expected'] == h], [pin])

    def test_gate_checkpoint_restores_blocker_and_next_action(self):
        def gate(e):
            return dict(ticker=e['ticker'], executionId=e['executionId'], status='APPROVAL_REQUIRED',
                        blockers=['AUTHORITY_MISSING'], nextAction='VERIFY_RECEIPT')
        first = self.run_stage(adapter=gate)
        seen = []
        def retry(e):
            seen.append(e)
            return gate(e)
        second = self.run_stage(adapter=retry, expected_id=first['executionId'])
        for field in ('checkpoint', 'status', 'blockers', 'nextAction', 'executionId'):
            self.assertEqual(first[field], seen[0][field])
            self.assertEqual(first[field], second[field])

    def test_revision_bound_and_callback_detached(self):
        def mutate(e):
            e['inputArtifactIds'].append('art-' + 'b' * 64)
            return self.adapter(e)
        first = self.run_stage(adapter=mutate, source_hash='a' * 64)
        self.assertEqual(first['inputArtifactIds'], [])
        second = self.run_stage(source_hash='b' * 64)
        self.assertNotEqual(first['executionId'], second['executionId'])

    def test_registry_denies_authority(self):
        import handoff
        config = read(handoff.REGISTRY)
        config['functions'][0]['canPublish'] = True
        with patch('handoff.read', return_value=config), self.assertRaisesRegex(ValueError, 'REGISTRY_CONTRACT'):
            registry()

    def test_orphan_artifact_cannot_satisfy_prerequisite(self):
        with patch.object(self.host, 'verify_output', side_effect=ValueError('READBACK_FAILED')):
            self.run_stage()
        orphan, = self.host.directory.glob('art-*.json')
        with self.assertRaisesRegex(ValueError, 'INPUT_EXECUTION_INCOMPLETE'):
            self.run_stage('market', [orphan.stem])
