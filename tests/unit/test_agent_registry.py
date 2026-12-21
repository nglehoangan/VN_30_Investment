"""Phase C. All dispatch attempts use temporary stores and offline callbacks."""
import hashlib
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest
from unittest.mock import Mock, patch

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / 'skills/vn30-rollout-orchestrator/scripts'))
import handoff
from agent_registry import FLAGS, HOST, PLANNED, TCB, operation_row, validate_phase_f


def git(*args):
    return subprocess.check_output(['git', *args], cwd=ROOT)


class RegistryTests(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.store = Path(temp.name)
        self.host = handoff.Handoff(temp.name, 'vn30-20260803-reviewed-20261115')

    def test_shared_skill_discovery_contract(self):
        # Native CLI discovery is a separate platform check. Both clients use this directory.
        config = handoff.read(handoff.REGISTRY)
        expected = {row['skill'] for row in config['functions'] + config['skillWrappers'] if row['skill']}
        found = set()
        for path in (ROOT / 'skills').glob('*/SKILL.md'):
            start, header, body = path.read_text(encoding='utf-8').split('---', 2)
            self.assertEqual(start, '')
            fields = dict(line.split(': ', 1) for line in header.strip().splitlines())
            name = fields['name']
            self.assertEqual(name, path.parent.name)
            self.assertRegex(name, r'^[a-z0-9]+(?:-[a-z0-9]+)*$')
            self.assertLessEqual(len(name), 64)
            self.assertTrue(0 < len(fields['description'].strip()) <= 1024 and body.strip())
            self.assertNotIn(name, found)
            found.add(name)
            metadata = path.parent / 'agents/openai.yaml'
            if metadata.exists():
                self.assertIn('$' + name, metadata.read_text(encoding='utf-8'))
        self.assertEqual(found, expected)
        for alias in ('.agents/skills', '.github/skills'):
            location = ROOT / alias
            if location.exists() or location.is_symlink():
                self.assertTrue(location.samefile(ROOT / 'skills'))

    def reject(self, change):
        config = handoff.read(handoff.REGISTRY)
        change(config)
        with patch.object(handoff, 'read', return_value=config), self.assertRaises(ValueError):
            handoff.registry()

    def test_phase_b_operation_identity(self):
        original = json.loads(git('show', '9e147aaa57ecfa111012b498d0a44c4fca505260:config/vn30-agent-registry.json'))
        self.assertEqual([operation_row(r) for r in handoff.registry().values()], original['functions'])

    def test_schema_and_skills(self):
        self.assertEqual(set(handoff.registry()), set(HOST))
        for field in ('skill','agent','harness','inputSchema','outputSchema','prerequisites','approvalGates',
                      'crossTickerProtection','checkpoints','executionEnvelope','outputArtifact','blockerFormat',
                      'nextAction','retryPolicy','resumePolicy','inputArtifacts'):
            with self.subTest(field=field):
                self.reject(lambda c: c['functions'][0].pop(field))
        for field in ('skill','harness','agent','outputSchema'):
            self.reject(lambda c: c['functions'][0].update({field:'missing'}))
        self.reject(lambda c: c['functions'].append(c['functions'][0]))
        self.reject(lambda c: c['functions'][0]['checkpoints'].remove('READBACK_VERIFIED'))

    def test_matrix_drift(self):
        for key in ('upstream','downstream','stop','errorHandling','authority','input','output'):
            with self.subTest(field=key):
                self.reject(lambda c: c['responsibilities']['vn30-evidence-coverage-closure'].update({key:'drift'}))
        self.reject(lambda c: c.update(referenceOnly=[]))
        self.reject(lambda c: c.update(outsideResearchMatrix=[]))
        self.reject(lambda c: c['functions'][2].update(skill='equity-s1-s5-assessment'))

    def test_permission_escalation(self):
        for index in range(12):
            for flag in FLAGS:
                self.reject(lambda c: c['functions'][index].update({flag:True}))
            self.reject(lambda c: c['functions'][index].update(authorityScope='PRODUCTION'))
        self.reject(lambda c: c['functions'][0].update(canTrade=0))
        self.reject(lambda c: c['functions'][0].update(canAct=True))
        self.reject(lambda c: c['functions'][0].update(classification='TEST_ONLY'))

    def test_planned_never_reaches_queue(self):
        adapter = Mock()
        for name in PLANNED:
            with self.assertRaisesRegex(ValueError, 'IMPLEMENTATION_PENDING'):
                self.host.run(name, 'VNM', '2026-10-30', 'INDUSTRIAL', [], adapter)
        self.assertFalse(list(self.store.iterdir()))
        adapter.assert_not_called()
        self.reject(lambda c: c['functions'][-1].update(dispatch=True))
        self.reject(lambda c: c['aliases'].update(formal_scoring='incremental_scoring'))

    def test_replay_isolation(self):
        self.reject(lambda c: c['replayOnly'][0].update(dispatch=True))
        self.reject(lambda c: c['replayOnly'][0].update(sha256='a'*64))
        self.reject(lambda c: c['functions'][0].update(harness='tools/scoring/vn30_score_worker.mjs'))
        with self.assertRaisesRegex(ValueError, 'UNREGISTERED_HANDOFF'):
            self.host.run('HISTORICAL_REPLAY', 'VNM', '2026-10-30', 'INDUSTRIAL', [], Mock())
        with self.assertRaisesRegex(ValueError, 'REPLAY_WORKER_NOT_HANDOFF'):
            handoff.check_body(dict(reference='renamed', sha256=TCB))

    def test_alias_single_execution(self):
        adapter = Mock(side_effect=lambda e: dict(ticker=e['ticker'], executionId=e['executionId'],
                                                  body=dict(reference='fixture', sha256='b'*64)))
        def run(fn, inputs):
            return self.host.run(fn, 'VNM', '2026-10-30', 'INDUSTRIAL', inputs, adapter)
        ids = [run('intake', [])['outputArtifactId']]
        self.assertEqual(run('market', ids), run('data_readiness', ids))
        self.assertEqual(adapter.call_count, 2)

    def test_missing_boundary_script_classification(self):
        path = 'scripts/check-boundaries.mjs'
        self.assertFalse(git('ls-tree', '9e147aaa57ecfa111012b498d0a44c4fca505260', path))
        removed = '912673229af9b8ade624dc7c828377716c30d959'
        original = git('show', removed + '^:' + path)
        self.assertEqual(hashlib.sha256(original).hexdigest(),
                         '59af31e46b7107006a106e2cb1a07f41504d283de9ee61be6f596493aa9317f3')
        path = 'tools/maintenance/check-boundaries.mjs'
        self.assertEqual(git('show', '913708c7b8f54073242207e406fd6f1a10d68c79:' + path), original)
        scripts = handoff.read(ROOT / 'package.json')['scripts']
        self.assertTrue(all(path in scripts[k] for k in ('lint','test:boundaries')))
        self.assertIn(path, (ROOT / 'tests/architecture/boundaries.test.mjs').read_text(encoding='utf-8'))
        self.assertTrue(handoff.registry())
        self.assertIn('BOUNDARY_CHECK_MISSING_NONBLOCKING',
                      (ROOT / 'docs/architecture/PHASE_C_REGISTRY_VALIDATION_REPORT.md').read_text(encoding='utf-8'))


class PhaseFRegistryTests(unittest.TestCase):
    def test_existing_services_remain_blocked_without_approved_adapter(self):
        config = handoff.read(handoff.REGISTRY)
        validate_phase_f(config)
        phase = config['phaseF']
        self.assertEqual(phase['status'], 'BLOCKED_BY_APPROVED_SNAPSHOT_ADAPTER')
        self.assertEqual(phase['approvedSnapshotAdapter']['status'], 'IMPLEMENTED_VALIDATED_READ_ONLY')
        self.assertEqual(phase['approvedSnapshotAdapter']['entrypoint'],
                         'skills/vn30-rollout-orchestrator/scripts/approved_snapshot_adapter.py#ApprovedSnapshotAdapter')
        self.assertFalse(phase['approvedSnapshotAdapter']['fixturePromotion'])
        self.assertFalse(phase['dispatch'])
        self.assertEqual({row['function'] for row in phase['functions']}, set(PLANNED))
        for row in phase['functions']:
            with self.subTest(function=row['function']):
                self.assertEqual(row['status'], 'IMPLEMENTED')
                self.assertEqual(row['implementation'], 'INTEGRATION_VALIDATED')
                self.assertEqual(row['implementationStatus'], 'IMPLEMENTED')
                self.assertEqual(row['integrationTestStatus'], 'INTEGRATION_VALIDATED')
                self.assertFalse(row['dispatch'])
                self.assertTrue(row['exactDependency'])
                self.assertIn('#', row['existingService'])
                self.assertIn('#', row['existingMath'])

        graph = handoff.read(ROOT / 'docs/architecture/agent-stack-reference-graph.json')
        self.assertEqual(graph['phaseF']['status'], phase['status'])
        self.assertFalse(graph['phaseF']['dispatch'])
        self.assertEqual(set(graph['phaseF']['functions']), set(PLANNED))
        for row in phase['functions']:
            graph_row = graph['phaseF']['functions'][row['function']]
            for key in ('existingService', 'existingMath', 'status', 'implementation', 'dispatch'):
                self.assertEqual(graph_row[key], row[key])

    def test_registry_cannot_claim_adapter_or_dispatch(self):
        mutations = (
            lambda c: c['phaseF'].update(status='ACTIVE_RUNTIME'),
            lambda c: c['phaseF']['approvedSnapshotAdapter'].update(status='APPROVED'),
            lambda c: c['phaseF']['approvedSnapshotAdapter'].update(entrypoint='tests/fixtures/fake'),
            lambda c: c['phaseF'].update(dispatch=True),
            lambda c: c['phaseF']['functions'][0].update(dispatch=True),
            lambda c: c['phaseF']['functions'][0].update(status='ACTIVE_RUNTIME'),
            lambda c: c['phaseF']['functions'][0].update(exactDependency=''),
        )
        for mutate in mutations:
            with self.subTest(mutation=mutate):
                config = handoff.read(handoff.REGISTRY)
                mutate(config)
                with self.assertRaisesRegex(ValueError, 'PHASE_F_APPROVED_SNAPSHOT_GATE'):
                    validate_phase_f(config)
