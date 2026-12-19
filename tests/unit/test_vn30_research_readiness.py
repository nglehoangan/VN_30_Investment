"""Readiness contract and accepted-result validation without financial workers."""
from copy import deepcopy
import json
import subprocess
import unittest

from tools.scoring import vn30_research_readiness as readiness


class ResearchReadiness(unittest.TestCase):
    def setUp(self):
        self.index = readiness.read(readiness.DIRECTORY / 'FPT_APPROVED_RESEARCH_RESULT_INDEX.json')
        self.scope = readiness.read(readiness.DIRECTORY / 'VN30_ROLLOUT_READINESS_MATRIX.json')
        self.command = ['python3', '-B', 'tools/scoring/vn30_research_readiness.py',
                        '--universe-version', self.scope['universeVersion']]

    def cli(self, *args):
        return subprocess.run(self.command + list(args), cwd=readiness.ROOT, capture_output=True, check=False)

    def test_readback_binds_accepted_execution_and_distinguishes_provisional(self):
        result = readiness.readback(self.index, 'FPT', '2026-11-13')
        row = result['record']
        self.assertEqual(row['researchScore'], 47)
        self.assertIsNone(row['formalScore'])
        self.assertEqual(row['coverage']['provisional']['count'], 7)
        self.assertEqual(result['workersInvoked'], 0)
        self.assertTrue(all(r['directCurrentPoints'] is None for r in row['rubrics'] if r['status'] == 'PROVISIONAL'))

    def test_readback_blocks_wrong_date_method_binding_and_authority(self):
        cases = [
            ({}, '2026-11-14', 'RESEARCH_INDEX_IDENTITY'),
            ({'methodology': 'FORMAL'}, '2026-11-13', 'RESEARCH_METHOD_OR_CUTOFF_MISMATCH'),
            ({'status': 'RESEARCH_CANDIDATE'}, '2026-11-13', 'RESEARCH_INDEX_IDENTITY'),
            ({'rankingAuthorized': True}, '2026-11-13', 'RESEARCH_PUBLICATION_OR_RANKING_DENIED'),
            ({'officialOverwriteAuthorized': True}, '2026-11-13', 'RESEARCH_PUBLICATION_OR_RANKING_DENIED'),
            ({'researchPublicationAuthorized': True}, '2026-11-13', 'RESEARCH_PUBLICATION_OR_RANKING_DENIED'),
        ]
        for changes, date, expected in cases:
            with self.subTest(changes=changes, date=date):
                with self.assertRaisesRegex(ValueError, expected):
                    readiness.readback({**self.index, **changes}, 'FPT', date)
        missing = dict(self.index)
        del missing['acceptance']
        with self.assertRaises(KeyError):
            readiness.readback(missing, 'FPT', '2026-11-13')

    def test_partial_never_presents_full_total_and_preserves_zero(self):
        accepted = readiness.document(self.index['acceptedResult'])
        rows = deepcopy(accepted['rubrics'])
        coverage = deepcopy(accepted['coverage'])
        row = next(r for r in rows if r['id'] == 'CA-DIL')
        row.update(effectivePoints=None, directCurrentPoints=None, status='N/R')
        coverage.update(effective={'count': 22, 'weight': 99, 'points': 46},
                        confirmedCurrent={'count': 15, 'weight': 71, 'points': 30},
                        genuineNR={'count': 1, 'weight': 1, 'points': 0})
        self.assertEqual(next(r for r in rows if r['id'] == 'VAL-RET')['effectivePoints'], 0)
        readiness.validate_coverage(rows, coverage, None)
        with self.assertRaisesRegex(ValueError, 'RESEARCH_FULL_VS_PARTIAL'):
            readiness.validate_coverage(rows, coverage, 46)
        origin = next(r for r in rows if r['status'] == 'PROVISIONAL')
        origin['historicalOrigin'] = None
        with self.assertRaisesRegex(ValueError, 'RESEARCH_PROVISIONAL_DISCLOSURE'):
            readiness.validate_coverage(rows, coverage, None)

    def test_four_reused_contexts_are_isolated(self):
        expected = {'FPT':'INDUSTRIAL', 'VNM':'RETAIL', 'ACB':'BANK', 'TCB':'BANK'}
        for ticker, info in self.scope['contexts'].items():
            trial = self.cli('--ticker', ticker, '--cutoff', info['cutoff'], '--mode', 'dry-run')
            self.assertEqual(trial.returncode, 0, trial.stderr)
            result = json.loads(trial.stdout)
            self.assertEqual(result['context']['request']['ticker'], ticker)
            self.assertEqual(result['context']['request']['referenceDate'], info['cutoff'])
            self.assertEqual(result['context']['request']['sector'], expected[ticker])
            self.assertEqual(len(result['routePlan']), 23)
            self.assertEqual(result['workersInvoked'], 0)
            self.assertEqual(result['scoreWrites'], 0)
            self.assertEqual(result['evidenceAcquired'], 0)
            self.assertFalse(any(result['context']['permissions'].values()))
            self.assertEqual(result['retainedDataOrder'][-1], 'authorized necessary acquisition only')
            self.assertEqual({row['id'] for row in result['routePlan'] if row['rej'] == 'APPROVED_RUBRIC_ROUTE'},
                             {'CA-DIL', 'CA-REINV'})

    def test_one_ticker_modes_and_scope_fail_closed(self):
        base = ('--ticker','FPT','--cutoff','2026-11-13')
        for mode in ('prepare-only','plan-only'):
            operation = self.cli(*base, '--mode', mode)
            self.assertEqual(operation.returncode, 0, operation.stderr)
            self.assertEqual(json.loads(operation.stdout)['workersInvoked'], 0)
        for mode in ('full-research-assessment', 'incremental-research-assessment'):
            self.assertIn(b'MATCHING_OWNER_EXECUTION_AUTHORIZATION_REQUIRED', self.cli(*base, '--mode', mode).stderr)
        for extra in (('--ticker','FPT'), ('--sector','BANK'), ('--methodology-version','formal')):
            self.assertNotEqual(self.cli(*base, '--mode', 'dry-run', *extra).returncode, 0)
        self.assertNotEqual(self.cli('--ticker','FPT,TCB','--cutoff','2026-11-13','--mode','dry-run').returncode, 0)
        self.assertNotEqual(self.cli('--ticker','FPT','--cutoff','2026-11-30','--sector','INDUSTRIAL','--mode','dry-run').returncode, 0)

    def test_registry_bindings_and_shared_skill_roles(self):
        matrix = readiness.read(readiness.DIRECTORY / 'VN30_23_RUBRIC_ASSESSMENT_MATRIX.json')['rubrics']
        registry = readiness.read(readiness.DIRECTORY / 'VN30_RESEARCH_METHODOLOGY_REGISTRY.json')['methods']
        by_id = {method['id']: method for method in registry}
        self.assertEqual(sum(row['maximum'] for row in matrix), 100)
        self.assertEqual(by_id['REJ_FORMAL']['status'], 'NOT_AUTHORIZED')
        self.assertEqual(by_id['reasoned-economic-judgment-v1.0']['rubrics'], ['CA-REINV', 'CA-DIL'])
        for method in registry:
            for pin in method['approvalAndSources']:
                readiness.pinned(readiness.ROOT, pin)
        for row in matrix:
            self.assertTrue(all(method in by_id for method in row['sources']))
        skill = readiness.read(readiness.DIRECTORY / 'VN30_SKILL_RESPONSIBILITY_MATRIX.json')['skills']
        self.assertEqual(len(skill), 7)
        for row in skill:
            self.assertIn('VN30_UNIFIED_RESEARCH_METHODOLOGY_v1.0.md', (readiness.ROOT / row['path']).read_text())
