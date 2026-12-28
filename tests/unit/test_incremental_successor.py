"""Offline fixtures exercise routing only. No economic band is inferred from financial data."""
from copy import deepcopy
from pathlib import Path
import sys
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / 'skills/vn30-rollout-orchestrator/scripts'))
from incremental import IncrementalRunner, GROUP, METHODOLOGY, _rubrics, digest, sha256_file
from handoff import read, REGISTRY, registry
from unittest.mock import patch

VERSION = 'vn30-20260803-reviewed-20261115'
RUBRICS = _rubrics(dict(path=METHODOLOGY, sha256=sha256_file(ROOT / METHODOLOGY)))
DAY = '2026-10-30'


def fixture():
    inputs = {}
    for key in GROUP:
        inputs[key] = dict(ticker='VNM', artifactId='art-' + digest(key), sourceHash=digest(['fixture',key]),
                           effectiveDate='2025-12-31', knownAt='2026-03-20', calculatedAt='2026-03-21',
                           validThrough='2026-12-31', methodologyId='fixture-v1', sectorRuleId='retail-v1',
                           unit='fixture-unit', scope='CONSOLIDATED', revision='v1', valueHash=digest([key,1]))
    for row in inputs.values():
        row['artifactId'] = 'art-' + digest({k:v for k,v in row.items() if k not in ('artifactId','calculatedAt')})
    identity = dict(ticker='VNM', sector='RETAIL', cutoff=DAY)
    report = dict(id='fy', kind='ANNUAL', audited=True, source='fixture', publishedOn=DAY,
                  periodEnd='2025-12-31', qualified=True, dependencies=['earnings'])
    return dict(identity, inputs=inputs, complete=True, disclosures=dict(identity, events=[report]))


def scenario(name):
    data = fixture()
    rows = data['inputs']
    if name in ('price','shares','portfolio','methodology','sector','resume'):
        key = 'price' if name == 'resume' else name
        rows[key].update(valueHash=digest([key,2]), revision='v2')
        if key == 'methodology':
            rows[key]['methodologyId'] = 'fixture-v2'
        if key == 'sector':
            rows[key]['sectorRuleId'] = 'retail-v2'
    elif name == 'report':
        rows['asset_quality'].update(effectiveDate='2026-09-30', knownAt=DAY, calculatedAt=DAY,
                                     revision='Q3', sourceHash=digest('Q3'))
        data['disclosures']['events'].append(dict(id='q3', kind='QUARTERLY', source='fixture',
            publishedOn=DAY, periodEnd='2026-09-30', qualified=True, dependencies=['asset_quality']))
    elif name == 'expiry':
        rows['industry']['validThrough'] = '2026-10-29'
    elif name == 'blocked':
        del rows['shares']
    for row in rows.values():
        row['artifactId'] = 'art-' + digest({k:v for k,v in row.items() if k not in ('artifactId','calculatedAt')})
    return data


class Fixture:
    def __init__(self, store):
        self.calls = []
        self.stop = None
        self.nr = set()
        self.runner = IncrementalRunner(store, VERSION, verify=lambda *args: True,
            applicable=lambda *args: True, assess=self.assess, adapter_hash=digest('fixture-v1'))

    def assess(self, packet):
        if self.stop == len(self.calls):
            raise ValueError('FIXTURE_INTERRUPT')
        rubric, = packet['affectedRubricIds']
        self.calls.append(rubric)
        row = dict(state='VERIFIED', validThrough='2026-12-31', reviewHash=digest(packet),
                   confidence=80, points=0, band=RUBRICS[rubric]['bands'][0]['label'])
        if rubric in self.nr:
            row.update(state='N/R', points=None, band=None)
        elif 'price' in packet['changedInputs'] and packet['priorResult'] and rubric == 'VAL-RET':
            row.update(points=1, confidence=81)
        return row


class IncrementalTests(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.f = Fixture(temp.name)
        self.r = self.f.runner
        self.base, metrics = self.r.run(fixture())
        self.key = self.base['newScorecardId']
        self.assertEqual(metrics['rubricCalls'],23)
        self.f.calls.clear()

    def successor(self, data):
        return self.r.run(data, prior=self.key)[0]

    def test_no_change(self):
        card = self.successor(fixture())
        self.assertEqual(len(card['reusedRubrics']),23)
        self.assertFalse(self.f.calls)
        self.assertFalse(card['affectedRubrics'])

    def test_price(self):
        card = self.successor(scenario('price'))
        self.assertEqual(set(self.f.calls), {'VAL-PRIMARY','VAL-RET','VAL-MOS','RG-UNC'})
        self.assertEqual(card['scoreDelta'],1)
        self.assertEqual(card['confidenceDelta']['VAL-RET'],1)
        self.assertEqual(len(card['reusedRubrics']),19)

    def test_shares(self):
        card = self.successor(scenario('shares'))
        self.assertEqual(set(card['affectedRubrics']),
                         {'GQ-HIST','VAL-PRIMARY','VAL-RET','VAL-MOS','RG-UNC','CA-DIL','CA-PSV'})

    def test_period(self):
        card = self.successor(scenario('report'))
        self.assertEqual(card['affectedRubrics'],['FH-BS'])
        self.assertEqual(self.f.calls,['FH-BS'])

    def test_method(self):
        self.assertEqual(len(self.successor(scenario('methodology'))['invalidatedRubrics']),23)

    def test_sector(self):
        self.assertEqual(len(self.successor(scenario('sector'))['reassessedRubrics']),23)

    def test_expiry(self):
        card = self.successor(scenario('expiry'))
        self.assertEqual(len(card['blockers']),5)
        self.assertEqual(card['states']['IC-IND'],'INVALIDATED')
        self.assertNotIn('IC-IND',card['results'])
        self.assertFalse(self.f.calls)

    def test_independent(self):
        data = scenario('blocked')
        data['inputs']['asset_quality']['revision']='changed'
        card = self.successor(data)
        self.assertEqual(self.f.calls,['FH-BS'])
        self.assertEqual(len(card['blockers']),7)

    def test_no_hidden_rerun(self):
        data = scenario('portfolio')
        data['inputs']['price']['calculatedAt']=DAY
        self.assertTrue(self.successor(data)['downstreamReview'])
        self.assertFalse(self.f.calls)

    def test_unknown(self):
        data = fixture()
        data['inputs']['unmapped'] = {}
        with self.assertRaisesRegex(ValueError,'UNKNOWN_DEPENDENCY'):
            self.successor(data)

    def test_immutable_link(self):
        path = self.r.path(self.key)
        original = path.read_bytes()
        card = self.successor(scenario('price'))
        self.assertEqual(card['priorScorecardHash'], self.key[4:])
        self.assertEqual(card['priorScorecardId'],self.key)
        self.assertEqual(path.read_bytes(),original)
        path.write_bytes(original.replace(b'VERIFIED',b'ALTERED'))
        with self.assertRaisesRegex(ValueError,'INTEGRITY'):
            self.successor(fixture())

    def test_cross_ticker(self):
        data = fixture()
        data['ticker']='ACB'
        with self.assertRaisesRegex(ValueError,'PRIOR_SCOPE'):
            self.successor(data)

    def test_retry(self):
        card = self.successor(scenario('price'))
        self.assertEqual(card, self.successor(scenario('price')))
        self.assertEqual(len(self.f.calls),4)

    def test_resume(self):
        self.f.stop = 2
        with self.assertRaisesRegex(ValueError,'FIXTURE_INTERRUPT'):
            self.successor(scenario('price'))
        second = Fixture(self.r.queue.store)
        card, m = second.runner.run(scenario('price'), prior=self.key)
        self.assertEqual(m['rubricCalls'],2)
        self.assertEqual(len(set(self.f.calls + second.calls)),4)
        self.assertEqual(len(card['reassessedRubrics']),4)

    def test_planned(self):
        with self.assertRaisesRegex(ValueError,'IMPLEMENTATION_PENDING'):
            self.r.host.run('formal_scoring','VNM',DAY,'RETAIL',[],self.f.assess)

    def test_source_and_known_at(self):
        data = fixture()
        data['inputs']['asset_quality']['sourceHash']=digest('replacement')
        self.assertEqual(self.successor(data)['affectedRubrics'],['FH-BS'])
        data['inputs']['asset_quality']['knownAt']='2026-11-01'
        self.assertIn('FH-BS',self.successor(data)['blockers'])

    def test_nr(self):
        self.f.nr.add('FH-BS')
        card = self.successor(scenario('report'))
        self.assertIn('FH-BS',card['historicalCandidates'])
        self.assertIsNone(card['results']['FH-BS']['points'])
        self.assertEqual(card['effectiveBasis']['FH-BS'], 'INHERITED')
        self.assertEqual(card['effectiveResults']['FH-BS']['points'], 0)
        self.assertEqual(card['coverageChanges']['after']['weight'], 100)
        self.assertEqual(len(card['historicalChecks']), 23)
        data = scenario('portfolio')
        data['inputs']['asset_quality']=scenario('report')['inputs']['asset_quality']
        data['disclosures']=scenario('report')['disclosures']
        next_card,_=self.r.run(data,prior=card['newScorecardId'])
        self.assertEqual(next_card['states']['FH-BS'],'N_R_RETAINED')

    def test_cached_inheritance_is_rechecked(self):
        self.f.nr.add('FH-BS')
        self.successor(scenario('report'))
        self.r.applicable = lambda *args: args[-1] != 'HISTORICAL'
        with self.assertRaisesRegex(ValueError, 'CACHED_HISTORICAL_APPLICABILITY_CHANGED'):
            self.successor(scenario('report'))

    def test_invalid_authority(self):
        config = read(REGISTRY)
        config['researchSuccessor']['canScore']=True
        with patch('handoff.read',return_value=config), self.assertRaisesRegex(ValueError,'RESEARCH_SUCCESSOR'):
            registry()

    def test_revoke_on_cached_successor(self):
        self.successor(fixture())
        self.r.verify = lambda key, *_: key != 'price'
        card = self.successor(fixture())
        self.assertEqual(set(card['blockers']), {'VAL-PRIMARY','VAL-RET','VAL-MOS','RG-UNC'})
        self.assertEqual(len(card['reusedRubrics']), 19)

    def test_expired_prior_review(self):
        self.r.applicable = lambda key, row, scope, mode: not (mode == 'CARRY' and key == 'IC-IND')
        card = self.successor(fixture())
        self.assertEqual(card['affectedRubrics'], ['IC-IND'])
        self.assertEqual(self.f.calls, ['IC-IND'])

    def test_later_cutoff_and_expiry(self):
        data = fixture()
        data['inputs']['asset_quality']['validThrough'] = DAY
        first = self.successor(data)
        data['cutoff'] = data['disclosures']['cutoff'] = '2026-10-31'
        card, _ = self.r.run(data, prior=first['newScorecardId'])
        self.assertEqual(card['invalidatedRubrics'], ['FH-BS'])
        self.assertNotIn('FH-BS', card['results'])

    def test_intermediate_report_cannot_be_skipped(self):
        data = scenario('report')
        data['cutoff'] = data['disclosures']['cutoff'] = '2026-11-02'
        data['disclosures']['events'][1]['publishedOn'] = '2026-10-31'
        with self.assertRaisesRegex(ValueError, 'INTERMEDIATE_SNAPSHOT'):
            self.successor(data)
        interim = deepcopy(data)
        interim['cutoff'] = interim['disclosures']['cutoff'] = '2026-10-31'
        sequence = self.r.timeline([interim, data], prior=self.key)
        self.assertEqual(sequence[-1][0]['priorScorecardId'], sequence[0][0]['newScorecardId'])
        self.assertEqual(self.f.calls, ['FH-BS'])

    def test_context_minimal(self):
        _, m = self.r.run(scenario('report'), prior=self.key)
        self.assertEqual(len(m['contextManifest']), 1)
        self.assertEqual(m['contextManifest'][0]['rubric'], 'FH-BS')
        self.assertNotIn(fixture()['inputs']['portfolio']['artifactId'], m['contextManifest'][0]['inputArtifactIds'])

    def test_unsupported_band_rejected(self):
        adapter = self.r.assess
        self.r.assess = lambda packet: dict(adapter(packet), points=100)
        with self.assertRaisesRegex(ValueError, 'INVALID_BAND'):
            self.successor(scenario('report'))

    def test_review_failure_does_not_erase_direct_zero(self):
        self.r.assess = lambda packet: {'blocker':'REVIEW_PENDING'}
        card = self.successor(scenario('report'))
        self.assertEqual(card['states']['FH-BS'], 'BLOCKED')
        self.assertEqual(card['historicalCandidates']['FH-BS']['scorecardId'], self.key)
        self.assertNotIn('FH-BS', card['results'])
        self.assertEqual(card['results']['BQ-EQ']['points'], 0)

    def test_replay_hash_denied(self):
        from agent_registry import TCB
        data = fixture()
        data['inputs']['evidence']['sourceHash'] = TCB
        with self.assertRaisesRegex(ValueError, 'REPLAY_ONLY'):
            self.successor(data)

    def test_display_only(self):
        card = self.successor(dict(fixture(), displayHash=digest('presentation')))
        self.assertEqual(card['changedInputGroups'], [])
        self.assertEqual(card['origins'], self.base['origins'])
        self.assertEqual(self.f.calls, [])

    def test_no_evidence_no_inference(self):
        data = fixture()
        data['disclosures']['events'][0]['qualified'] = False
        with self.assertRaisesRegex(ValueError,'FR_NO_ELIGIBLE_REPORT'):
            self.successor(data)

    def test_first_snapshot_must_start_at_baseline(self):
        data = fixture()
        data['disclosures']['events'][0]['publishedOn']='2026-10-29'
        with self.assertRaisesRegex(ValueError, 'FR_BASELINE_SNAPSHOT_REQUIRED'):
            self.r.run(data)

    def test_graph_binding(self):
        from incremental import graph, GROUPS
        import json
        g = json.loads((ROOT/'docs/architecture/agent-stack-reference-graph.json').read_bytes())
        self.assertEqual(g['phaseE']['rubrics'],graph())
        self.assertEqual(g['phaseE']['groups'],GROUPS)
        self.assertEqual(len(graph()),23)


class IncrementalTransferTests(unittest.TestCase):
    def test_price_round_trip_uses_only_two_remaining_rubrics(self):
        from tools.maintenance import campaign_retention as transfer
        from tools.maintenance.common import atomic_json
        with tempfile.TemporaryDirectory() as tmp, tempfile.TemporaryDirectory(
                dir=ROOT / 'outputs/vn30-rollout/acceptance') as docs, patch.object(
                    transfer, '_host', return_value='macOS') as host:
            root = Path(tmp).resolve()
            evidence = Path(docs) / 'source.json'
            atomic_json(evidence, {'ticker':'VNM','source':'synthetic'})
            first, changed = fixture(), scenario('price')
            for data in (first, changed):
                for row in data['inputs'].values():
                    row['sourceHash'] = sha256_file(evidence)
                    row['artifactId'] = 'art-' + digest({k:v for k,v in row.items()
                                                        if k not in ('artifactId','calculatedAt')})
            a = Fixture(root / 'A')
            prior = a.runner.run(first)[0]['newScorecardId']
            a.calls.clear()
            a.stop = 2
            with self.assertRaisesRegex(ValueError, 'FIXTURE_INTERRUPT'):
                a.runner.run(changed, prior=prior)
            q = next(p.name for p in (root / 'A').glob('queue-*')
                     if a.runner.queue.status(p.name)['jobs'][0]['status'] == 'FAILED')
            package = root / 'out'
            with self.assertRaisesRegex(ValueError, 'UNRESOLVED_EVIDENCE'):
                transfer.prepare_transfer(a.runner.queue,q,'VNM',package)
            result = transfer.prepare_transfer(a.runner.queue,q,'VNM',package,
                                                [evidence.relative_to(ROOT).as_posix()])
            host.return_value = 'Windows'
            transfer.verify_transfer(package,result['manifestSha256'],'VNM',destination=root/'B')
            # Simulate fresh clients. Only store, queue and simulated OS cross the process boundary.
            import json
            import subprocess
            def fresh(store, system):
                script = """
import json, sys
from pathlib import Path
from unittest.mock import patch
sys.path.insert(0, str(Path.cwd() / 'tests/unit'))
from test_incremental_successor import Fixture, read, digest
from tools.maintenance import campaign_retention
with patch.object(campaign_retention, '_host', return_value=sys.argv[3]):
    client = Fixture(Path(sys.argv[1]))
    job, = client.runner.queue.jobs(sys.argv[2])
    params = job['request']['parameters']
    data = read(client.runner.path(params['snapshot']))
    if 'art-' + digest(data) != params['snapshot']:
        raise ValueError('SNAPSHOT_CHANGED')
    card, metrics = client.runner.run(data, prior=params['prior'])
    print(json.dumps([card, metrics, client.calls]))
"""
                return json.loads(subprocess.check_output(
                    [sys.executable, '-I', '-B', '-c', 'import sys; sys.path.insert(0, ".")\n' + script,
                     str(store), q, system], cwd=ROOT))
            card, metrics, calls = fresh(root/'B', 'Windows')
            b = Fixture(root/'B')
            self.assertEqual((metrics['rubricCalls'],metrics['reused']), (2,19))
            self.assertEqual(len(set(a.calls+calls)),4)
            self.assertEqual(card['executionId'],result['executionId'])
            back = transfer.prepare_transfer(b.runner.queue,q,'VNM',root/'back')
            host.return_value = 'macOS'
            transfer.verify_transfer(root/'back',back['manifestSha256'],'VNM',root/'A',root/'C')
            returned, _, reverse_calls = fresh(root/'C', 'macOS')
            self.assertEqual(returned, card)
            self.assertEqual(reverse_calls, [])
            uninterrupted = Fixture(root/'reference')
            original = uninterrupted.runner.run(first)[0]['newScorecardId']
            self.assertEqual(uninterrupted.runner.run(changed, prior=original)[0], card)
