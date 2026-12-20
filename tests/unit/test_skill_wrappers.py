"""Ten offline wrappers. Each generated case gets its own Rollout store."""
from pathlib import Path
import json
import sys
import tempfile
import unittest
from unittest.mock import Mock, patch

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / 'skills/vn30-rollout-orchestrator/scripts'))
from handoff import Handoff, REGISTRY, TCB, digest, read, registry, decode_request, peer_message

VERSION = 'vn30-20260803-reviewed-20261115'
DAY = '2026-10-30'
SPECS = read(REGISTRY)['skillWrappers']
PRODUCERS = {r['outputArtifact']: r for r in SPECS}


def reply(e):
    return dict(ticker=e['ticker'], executionId=e['executionId'],
                body={'reference': 'fixture/' + e['skill'], 'sha256': digest(e['executionId'])})


class Cases:
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.host = Handoff(temp.name, VERSION)
        self.calls = Mock(side_effect=reply)
        self.inputs = [self.make(kind) for kind in self.spec['inputArtifacts']]
        self.request = self.prepare(self.inputs)

    def make(self, kind, ticker='VNM', day=DAY):
        if kind == 'REQUEST':
            return self.host.run('intake', ticker, day, 'INDUSTRIAL', [], reply)['outputArtifactId']
        spec = PRODUCERS[kind]
        ids = [self.make(k, ticker, day) for k in spec['inputArtifacts']]
        e = self.host.prepare_skill(spec['skill'], ticker, day, 'INDUSTRIAL', ids)
        return self.host.wrap(e, reply)['outputArtifactId']

    def prepare(self, inputs):
        return self.host.prepare_skill(self.spec['skill'], 'VNM', DAY, 'INDUSTRIAL', inputs)

    def test_valid(self):
        result = self.host.wrap(self.request, self.calls)
        key = result['outputArtifactId']
        self.assertEqual(result['status'], 'COMPLETED')
        self.assertEqual(result['checkpoint'], 'CLOSED')
        self.assertEqual(result['newlyCreatedArtifactIds'], [key])
        self.assertEqual(result['reusedArtifactIds'], self.inputs)
        self.assertEqual(result['bodyHash'], digest(read(self.host.path(key))['body']))
        self.assertEqual(result['handoffType'], self.spec['handoffType'])
        self.assertEqual(read(self.host.path(key))['kind'], self.spec['outputArtifact'])
        scope = self.calls.call_args.args[0]
        for k in ('agent','skill','ticker','purpose','sector','cutoff','universeVersion','inputArtifactIds'):
            self.assertEqual(scope[k], self.request[k])
        self.assertEqual(set(peer_message(result)), {'outputArtifactId','status','blockers','nextAction',
                                                      'bodyHash','reusedArtifactIds','newlyCreatedArtifactIds'})

    def test_invalid_ticker(self):
        for value in ('ALL', '*', ['VNM'], 'VNM,VNM', 'VNM ACB', ''):
            with self.assertRaises(ValueError):
                self.host.wrap(dict(self.request, ticker=value), self.calls)
        with self.assertRaises(ValueError):
            decode_request('{"ticker":"VNM","ticker":"VNM"}')
        self.calls.assert_not_called()

    def test_cross_ticker(self):
        foreign = self.make(self.spec['inputArtifacts'][0], ticker='ACB')
        with self.assertRaisesRegex(ValueError, 'ARTIFACT_SCOPE'):
            self.host.wrap(self.prepare([foreign, *self.inputs[1:]]), self.calls)
        self.calls.assert_not_called()

    def test_cutoff(self):
        prior = self.make(self.spec['inputArtifacts'][0], day='2026-10-29')
        with self.assertRaisesRegex(ValueError, 'CUTOFF'):
            self.host.wrap(self.prepare([prior, *self.inputs[1:]]), self.calls)
        with self.assertRaisesRegex(ValueError, 'HANDOFF_SCOPE'):
            self.host.wrap(dict(self.request, cutoff='2026-10-31'), self.calls)
        self.calls.assert_not_called()

    def test_universe(self):
        with self.assertRaisesRegex(ValueError, 'HANDOFF_SCOPE'):
            self.host.wrap(dict(self.request, universeVersion='other'), self.calls)
        self.calls.assert_not_called()

    def test_prerequisite(self):
        result = self.host.wrap(self.prepare([]), self.calls)
        self.assertEqual(result['status'], 'BLOCKED')
        self.assertEqual(result['blockers'], ['MISSING_' + k for k in self.spec['inputArtifacts']])
        self.calls.assert_not_called()

    def test_blocked(self):
        def gate(e):
            return dict(ticker=e['ticker'], executionId=e['executionId'], blockers=['SOURCE_GAP'],
                        status='REVIEW_REQUIRED', nextAction='CHECK_SOURCE')
        result = self.host.wrap(self.request, gate)
        self.assertEqual(result['blockers'], ['SOURCE_GAP'])
        self.assertIsNone(result['bodyHash'])
        self.assertEqual(result['newlyCreatedArtifactIds'], [])
        self.assertEqual(result['nextAction'], 'CHECK_SOURCE')

    def test_resume(self):
        with patch.object(self.host, 'verify_output', side_effect=ValueError('INTERRUPTED')):
            first = self.host.wrap(self.request, self.calls)
        self.assertEqual(first['checkpoint'], 'ARTIFACT_PERSISTED')
        with self.assertRaisesRegex(ValueError, 'RESUME_CHECKPOINT_MISMATCH'):
            self.host.wrap(dict(self.request, resumeCheckpoint='CLOSED'), self.calls)
        result = self.host.wrap(dict(self.request, resumeCheckpoint=first['checkpoint']), self.calls)
        self.assertEqual(result['status'], 'COMPLETED')
        self.assertIn(result['outputArtifactId'], result['reusedArtifactIds'])
        self.assertEqual(result['newlyCreatedArtifactIds'], [])
        self.calls.assert_called_once()

    def test_retry(self):
        first = self.host.wrap(self.request, self.calls)
        second = self.host.wrap(self.request, self.calls)
        for field in ('executionId','outputArtifactId','bodyHash'):
            self.assertEqual(first[field], second[field])
        self.assertEqual(second['newlyCreatedArtifactIds'], [])
        self.assertIn(first['outputArtifactId'], second['reusedArtifactIds'])
        self.calls.assert_called_once()

    def test_replay(self):
        for change in (dict(handoffType='HISTORICAL_REPLAY_HANDOFF'), dict(sourceHash=TCB)):
            with self.assertRaises(ValueError):
                self.host.wrap({**self.request, **change}, self.calls)
        self.calls.assert_not_called()

    def test_authority_and_hidden_batch(self):
        for change in (dict(canPublish=True), dict(purpose='CURRENT_FORMAL_VALUATION'),
                       dict(parameters={'concurrency':2}), dict(conversation=['text']),
                       dict(symbols=['VNM']), dict(inputArtifactIds=[{'ticker':'ALL'}])):
            with self.assertRaises(ValueError):
                self.host.wrap({**self.request, **change}, self.calls)
        self.calls.assert_not_called()
        result = self.host.wrap(self.request, lambda e: dict(reply(e), canTrade=True))
        self.assertEqual(result['status'], 'FAILED')
        self.assertIsNone(result['outputArtifactId'])

    def test_hash_mismatch(self):
        path = self.host.path(self.inputs[0])
        path.write_text(json.dumps(dict(read(path), bodyHash='0'*64)))
        with self.assertRaisesRegex(ValueError, 'ARTIFACT_INTEGRITY'):
            self.host.wrap(self.request, self.calls)
        self.calls.assert_not_called()


for spec in SPECS:
    name = 'Test_' + spec['route']
    globals()[name] = type(name, (Cases, unittest.TestCase), {'spec':spec, '__module__':__name__})


class WrapperRegistry(unittest.TestCase):
    def test_count_and_drift(self):
        self.assertEqual(len({s['skill'] for s in SPECS}), 10)
        for key in ('authorityScope','checkpoints','skill','outputArtifact','handoffType'):
            config = read(REGISTRY)
            config['skillWrappers'][0][key] = 'drift'
            with patch('handoff.read', return_value=config), self.assertRaisesRegex(ValueError,'WRAPPER_CONTRACT'):
                registry()

    def test_compact_rubrics(self):
        result = dict(status='BLOCKED', blockers=['MISSING_INPUT'], nextAction='SUPPLY_INPUTS',
                      bodyHash=None, outputArtifactId=None, newlyCreatedArtifactIds=[], reusedArtifactIds=[],
                      conversation='never send this', evidence={'large':'report'})
        message = peer_message(result, affected=['VAL-RET'])
        self.assertEqual(message['affectedRubricIds'], ['VAL-RET'])
        self.assertFalse({'conversation','evidence','reusedRubricIds'} & message.keys())
        for change in (dict(affected=['ALL']), dict(affected=['VAL-RET'], reused=['VAL-RET'])):
            with self.assertRaises(ValueError):
                peer_message(result, **change)
        with self.assertRaises(ValueError):
            peer_message(dict(result, blockers=[{'conversation':'leak'}]))

    def test_graph_and_retention(self):
        docs = ROOT / 'docs/architecture'
        graph = read(docs / 'agent-stack-reference-graph.json')
        manifest = read(docs / 'cleanup-manifest.json')
        protected = manifest['phaseDProtected']
        self.assertEqual(protected['disposition'], 'KEEP_ACTIVE')
        self.assertEqual(protected['skills'], [r['skill'] for r in SPECS])
        self.assertEqual(manifest['verifiedHistoricalDependencies'][TCB]['disposition'], 'KEEP_ACTIVE_REPLAY')
        # Phase G authorized exactly one obsolete, Vitest-dependent entrypoint.
        phase_g = manifest['phaseG']
        obsolete = 'tools/phase-f3/runtime_acceptance.py'
        self.assertIs(manifest['deletionAuthorized'], True)
        self.assertEqual(manifest['deletions'], [obsolete])
        self.assertEqual(phase_g['deletions'], [obsolete])
        self.assertFalse((ROOT / obsolete).exists())
        self.assertNotIn(obsolete, protected['paths'])
        self.assertCountEqual(phase_g['keptRuntimeEntrypoints'], [
            'tools/phase-f3/runtime_entrypoint.py', 'tools/phase-f3/runtime_bridge.mjs',
            'tools/phase-f3/runtime_bridge.ts',
        ])
        for path in [*protected['paths'], *phase_g['keptRuntimeEntrypoints']]:
            self.assertTrue((ROOT / path).is_file(), path)
        for spec in SPECS:
            links = graph['phaseDSkillWrappers'][spec['skill']]
            self.assertEqual(links, {k:spec[k] for k in links})
            path = 'skills/' + spec['skill'] + '/SKILL.md'
            self.assertIn(path, graph['edges']['config/vn30-agent-registry.json'])
            self.assertIn(path, protected['paths'])
