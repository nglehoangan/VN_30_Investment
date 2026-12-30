"""Read back immutable issuer evidence separately from isolated FR policy tests."""
from unittest import TestCase
from unittest.mock import patch

from tools.maintenance.common import sha256_file
from tools.scoring import annual_reassessment as fr
from control import ROOT, Universe, prepare, read
from runtime import run_financial_research
from tempfile import TemporaryDirectory


class RetainedResearch(TestCase):
    def test_vcb_accepted_successor_and_placeholder(self):
        root = ROOT / 'docs/maintenance/vcb-20261130/research/fy2025-effective'
        acceptance = read(root / 'OWNER_RESEARCH_ACCEPTANCE.json')
        self.assertEqual(sha256_file(root / 'OWNER_RESEARCH_ACCEPTANCE.json'),
                         '4bef9189c2235afd1191b421dea1cb543785d1e50a1a4774120fbcdaeeb3bbc8')
        self.assertEqual(acceptance['scope'], 'RESEARCH_ONLY')
        self.assertEqual(sha256_file(root / 'OWNER_RESEARCH_SUBJECT.json'), acceptance['subjectSha256'])
        self.assertEqual(sha256_file(root / 'WORKPAPER.json'), acceptance['candidateSha256'])
        subject = read(root / 'OWNER_RESEARCH_SUBJECT.json')
        work = read(root / 'WORKPAPER.json')
        self.assertEqual(subject['workpaperSha256'], acceptance['candidateSha256'])
        self.assertEqual(sha256_file(root / 'FR.json'), work['FR'])
        rows = subject['rows']
        self.assertEqual({r['id'] for r in rows}, set(fr.RUBRIC_DEPENDENCIES))
        self.assertEqual((len(rows), sum(r['points'] for r in rows), sum(r['weight'] for r in rows)), (23, 42, 100))
        self.assertTrue(all(r['status'] == 'PROVISIONAL' for r in rows))
        self.assertEqual(acceptance['validThrough'], '2026-11-30')
        for key in ('CA-DIL', 'CA-PSV'):
            row = next(r for r in work['effective'] if r['id'] == key)
            self.assertIsNone(row['currentReassessmentPoints'])
            self.assertEqual((row['points'], row['underlyingAssessmentCutoff']), (1, '2026-03-27'))
            self.assertEqual(row['inheritance']['status'], 'MATERIAL_REVIEW_PENDING')
            self.assertEqual(row['inheritance']['validUntil'], acceptance['cutoff'])
        pin = read(ROOT / 'docs/maintenance/uto-v1/wr01-VCB-2026-11-30.subject.json')['financialReporting']
        record = fr.artifact(pin)
        trace = fr.inspect_financial_execution(record['identity'], pin)
        self.assertEqual([s['date'] for s in trace['checkpoints']],
                         [s['date'] for s in read(root / 'FR.json')['checkpoints']])
        self.assertEqual(trace['coverage']['OPEN']['count'], 23)
        with self.assertRaisesRegex(ValueError, 'FR_EXECUTION_INCOMPLETE:2026-03-27'):
            fr.require_financial_execution(record['identity'], pin)

    def test_retained_limitations(self):
        acb = read(ROOT / 'docs/fundamental-data-engine/acb-public-information-resolution/2026-11-30/ACB_FINAL_RESEARCH_APPROVED_BASELINE_v1.0.json')
        self.assertEqual(acb['provisionalRubrics']['CA-DIST'], [0, 1])
        self.assertEqual(acb['researchScore'], 40)
        home = ROOT / 'outputs/vn30-rollout/acceptance'
        tcb = read(home / 'tcb-2026-11-30/TCB_WR01_ACCEPTED_SCORECARD_PAYLOAD.json')
        self.assertEqual(len(tcb['rubrics']), 23)
        self.assertEqual(sum(r['effectivePoints'] is None for r in tcb['rubrics']), 14)
        mbb = read(home / 'mbb-2026-11-30/MBB_CAMPAIGN_V2_FINAL_BOUNDED_WP5_CLOSURE.json')
        self.assertEqual(len(mbb['rows']), 3)
        self.assertTrue(all(r['disposition'] == 'OPEN' and not r['genuineNR'] for r in mbb['rows'].values()))


class Enforcement(TestCase):
    def setUp(self):
        self.universe = Universe('vn30-20260803-lifecycle-20261130')
        self.raw = dict(ticker='VCB', sector='BANK', referenceDate='2026-11-30',
                        skill='equity-s1-s5-assessment', purpose='RETROSPECTIVE_RESEARCH')
        self.index = read(ROOT / 'docs/maintenance/uto-v1/VCB_FR_INDEX.json')
        # Isolated policy fixture only. Never amend the retained issuer index.
        self.index['events'][0]['audited'] = True
        self.plan = fr.financial_reporting_plan(self.raw, self.index)

    def run_trace(self, prior, assess, applicable):
        return fr.execute_financial_reporting(self.raw, self.plan, prior=prior, assess=assess,
            verified=lambda *_: True, applicable=applicable, checkpoint=lambda *_: None)

    def score(self, key, at, points, **extra):
        return dict(dict(id=key+at, rubric=key, ticker='VCB', sector='BANK', points=points, cutoff=at,
                         acceptedOn=at, expiresOn='2026-11-30', status='PROVISIONAL', methodology='fixture',
                         evidence='fixture', review='fixture'), **extra)

    def test_missing_baselines_then_open_inherits_and_zero_wins(self):
        calls = []
        def assess(key, step, *_):
            calls.append((key, step['date']))
            if step['kind'] == 'BASELINE':
                return self.score(key, step['date'], 1)
            if key == 'CA-DIL' and step['date'] == '2026-08-14':
                return self.score(key, step['date'], 0)
            return None
        trace = self.run_trace(lambda *_: [], assess, lambda *_: 'APPLICABLE')
        self.assertEqual(sum(at == '2026-03-27' for _, at in calls), 23)
        rows = {r['rubric']: r for r in trace['rows']}
        for key, points in [('CA-DIL', 0), ('CA-PSV', 1)]:
            self.assertEqual(rows[key]['effective']['original']['points'], points)
            self.assertEqual(rows[key]['effective']['basis'], 'INHERITED')
            self.assertEqual(rows[key]['disposition'], 'OPEN')
        self.assertIsNone(rows['VAL-MOS']['effective'])
        self.assertTrue(fr.financial_blockers(trace))
        rows['CA-PSV']['historicalApplicability'] = []
        self.assertIn('FR_HISTORICAL_OUTCOME_REQUIRED', {r['reason'] for r in fr.financial_blockers(trace)})

    def test_delayed_prior_and_invalidation(self):
        def prior(key, at):
            if key not in ('IC-IND', 'CA-DIL'):
                return []
            rows = [self.score(key, '2026-03-27', 1, acceptedOn='2026-08-14')]
            if at >= '2026-11-02':
                rows.append(self.score(key, '2026-02-01', 1, acceptedOn='2026-11-02'))
            return rows
        def applicable(row, key, step):
            return 'CONTRADICTED' if key == 'CA-DIL' and step['date'] == '2026-08-14' else 'APPLICABLE'
        trace = self.run_trace(prior, lambda *_: None, applicable)
        rows = {r['rubric']: r for r in trace['rows']}
        self.assertEqual(rows['IC-IND']['effective']['original']['cutoff'], '2026-03-27')
        self.assertIsNone(rows['CA-DIL']['effective'])

    def test_explicit_review_gap_cannot_be_nr(self):
        def assess(key, step, *_):
            return dict(status='N/R', points=None, reason='fixture')
        trace = self.run_trace(lambda key, at: [self.score(key, '2026-03-01', 0)], assess,
                               lambda *_: 'REVIEW_REQUIRED')
        self.assertTrue(all(r['disposition'] == 'OPEN' for r in trace['rows']))

    def test_completed_queue_rechecks_history_without_rescoring(self):
        review = ['APPLICABLE']
        calls = []
        def assess(key, step, *_):
            calls.append(key)
            if step['kind'] == 'BASELINE':
                return self.score(key, step['date'], 1)
            return dict(status='OPEN', points=None, reason='fixture')
        with TemporaryDirectory() as store:
            def run():
                return run_financial_research(self.raw, self.universe, store, self.index,
                    prior=lambda *_: [], verified=lambda *_: True, assess=assess,
                    applicable=lambda *_: review[0])
            first = run()
            count = len(calls)
            self.assertEqual(first, run())
            review[0] = 'CONTRADICTED'
            with self.assertRaisesRegex(ValueError, 'FR_EXECUTION_DECISION_DRIFT'):
                run()
            self.assertEqual(count, len(calls))

    def test_strict_decision_replay_rejects_dropped_history(self):
        from tools.scoring import vn30_wr01_native
        authority = dict(ticker='VCB', sector='BANK', universe=self.universe.pin, cutoff='2026-11-30')
        bundle = {'path': 'fixture', 'sha256': '0'*64}
        params = dict(financialNativeBundle=bundle, financialIndexSha256=fr.digest(self.index))
        subject = prepare(dict(self.raw, parameters=params), self.universe)['request']
        prior = lambda key, at: [self.score(key, at, 0)]
        trace = fr.execute_financial_reporting(subject, self.plan, prior=prior, assess=lambda *_: None,
            verified=lambda *_: True, applicable=lambda *_: 'APPLICABLE', checkpoint=lambda *_: None)
        trace['nativeBundle'] = bundle
        with patch.object(fr, 'inspect_financial_execution', return_value=trace), \
             patch.object(fr, 'artifact', side_effect=lambda p: self.index if p == 'index' else {'index': 'index'}), \
             patch.object(vn30_wr01_native, 'FinancialNativeAdapter') as adapter:
            host = adapter.return_value
            host.bundle = dict(indexHash=fr.digest(self.index))
            host.verified.return_value = True
            host.prior.side_effect = prior
            host.applicable.return_value = 'APPLICABLE'
            host.history_errors = []
            self.assertEqual(fr.require_financial_execution(authority, bundle)['coverage'], trace['coverage'])
            trace['checkpoints'][0]['rows'][0]['effective']['original']['points'] = 1
            with self.assertRaisesRegex(ValueError, 'FR_EXECUTION_DECISION_DRIFT'):
                fr.require_financial_execution(authority, bundle)

    def test_annual_first_delayed_availability_and_no_interim_substitution(self):
        annual, interim = self.index['events'][:2]
        older = dict(annual, id='older', periodEnd='2024-12-31', publishedOn='2025-03-20')
        self.index['events'].append(older)
        self.index['acceptedBaselineReports'] = ['older', interim['id']]
        annual['availableBy'] = '2026-04-01'
        interim['availableBy'] = '2026-12-01'
        plan = fr.financial_reporting_plan(self.raw, self.index)
        self.assertTrue(plan['annualBaselineFirst'])
        self.assertEqual(plan['operatingModel'], 'ANNUAL_BASELINE_FIRST')
        self.assertEqual(plan['baseline'], annual)
        self.assertEqual(plan['annualHistory'], [older, annual])
        self.assertEqual(plan['checkpoints'][0]['date'], '2026-04-01')
        self.assertNotIn(interim, [e for s in plan['checkpoints'] for e in s['events']])
        older['audited'] = False
        del annual['audited']
        self.assertEqual(fr.financial_reporting_plan(self.raw, self.index)['blocker'],
                         'FR_AUDITED_ANNUAL_REQUIRED')

    def test_older_history_follows_annual_selector_and_cannot_override_zero(self):
        calls = []
        def assess(key, step, *_):
            calls.append((key, step['date']))
            if step['kind'] == 'BASELINE' and key == 'CA-DIL':
                return self.score(key, step['date'], 0)
        trace = self.run_trace(lambda k, _: [self.score(k, '2025-03-03', 1)], assess, lambda *_: 'APPLICABLE')
        self.assertTrue(trace['annualBaselineFirst'])
        self.assertEqual(trace['operatingModel'], 'ANNUAL_BASELINE_FIRST')
        self.assertEqual(calls[:23], [(k, '2026-03-27') for k in fr.RUBRIC_DEPENDENCIES])
        card = trace['effectiveScorecard']
        self.assertEqual(len(card), 23)
        self.assertEqual(card['CA-DIL']['annualBaseline']['points'], 0)
        self.assertEqual(card['CA-DIL']['finalPoints'], 0)
        self.assertEqual(card['CA-DIL']['inherited']['cutoff'], '2026-03-27')
        self.assertEqual(card['CA-PSV']['annualBaseline']['basis'], 'INHERITED')
        self.assertEqual(len(card['CA-DIL']['intermediate']), 2)
        self.assertIsNone(card['CA-DIL']['directCurrent'])
        self.assertIsNone(card['VAL-MOS']['finalPoints'])
        self.assertTrue(card['VAL-MOS']['limitations'])

    def test_cutoff_first_and_partial_annual_rejected_before_callback(self):
        for key in ('date', 'rubrics'):
            plan = fr.financial_reporting_plan(self.raw, self.index)
            plan['checkpoints'][0][key] = [] if key == 'rubrics' else self.raw['referenceDate']
            self.plan = plan
            with self.assertRaisesRegex(ValueError, 'FR_ANNUAL_SEQUENCE_REQUIRED'):
                self.run_trace(lambda *_: self.fail('premature dispatch'), None, None)
