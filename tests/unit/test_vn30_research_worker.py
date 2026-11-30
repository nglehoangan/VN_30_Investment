"""Isolated WR01 transactions. All observations and assessments are synthetic."""
from argparse import Namespace
from copy import deepcopy
from hashlib import sha256
import json
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch

from tools.scoring import vn30_research_readiness as readiness
from tools.scoring.vn30_research_worker import CHECKS, MODES, POLICY, REJ, WR01, digest, methodology_pins


class WorkerTransaction(unittest.TestCase):
    def setUp(self):
        output = TemporaryDirectory()
        inputs = TemporaryDirectory(dir=readiness.ROOT, prefix='.wr01-test-')
        self.addCleanup(output.cleanup)
        self.addCleanup(inputs.cleanup)
        self.store = Path(output.name) / 'execution'
        self.inputs = Path(inputs.name)
        self.registry = readiness.read(WR01 / 'RESEARCH_WORKER_REGISTRY.json')
        self.write('RESEARCH_WORKER_REGISTRY.json', self.registry)
        self.patch = patch('tools.scoring.vn30_research_worker.WR01', self.inputs)
        self.patch.start()
        self.addCleanup(self.patch.stop)
        self.matrix = {row['rubric']: row for row in readiness.read(
            readiness.DIRECTORY / 'VN30_23_RUBRIC_ASSESSMENT_MATRIX.json')['rubrics']}
        self.universe = readiness.Universe('vn30-20260803-reviewed-20261115')
        self.args = Namespace(ticker=['VNM'], cutoff='2026-10-30', sector=None, mode=MODES[0],
                              universe_version=self.universe.pin['version'], methodology_version=readiness.METHOD,
                              authorization=None, store=self.store, analyst=None, reviewer=None, result_readback=False)
        self.authorize()

    def write(self, filename, payload):
        path = self.inputs / filename
        path.write_text(json.dumps(payload))
        return {'path': str(path.relative_to(readiness.ROOT)), 'sha256': sha256(path.read_bytes()).hexdigest()}

    def authorize(self, change=None, alter=None):
        symbol = self.args.ticker[0]
        sector = {'VNM': 'RETAIL', 'FPT': 'INDUSTRIAL', 'ACB': 'BANK', 'TCB': 'BANK'}[symbol]
        identity = {'ticker': symbol, 'cutoff': self.args.cutoff, 'sector': sector, 'mode': self.args.mode,
                    'universe': self.universe.pin, 'methodology': readiness.METHOD}
        source = {'ticker': symbol, 'cutoff': identity['cutoff'], 'periodEnd': '2025-12-31',
                  'availableBy': '2026-04-08', 'scope': 'Synthetic consolidated', 'unit': 'VND',
                  'qualification': 'Synthetic historical observation', 'locator': '/value',
                  'pin': self.write('source.json', {'value': 15})}
        freeze = {'contract': 'vn30-wr01-freeze-v1', 'identity': identity, 'evidencePolicy': 'RETAINED_ONLY',
                  'sectorNormalization': 'Synthetic sector route qualification',
                  'utilization': 'Synthetic idle fixture, no acquisition',
                  'sources': {'s': source, 'changed': {**source, 'pin': self.write('changed.json', {'value': 16})}},
                  'dependencies': {key: ['changed' if change and key == 'BQ-MOAT' else 's'] for key in self.matrix}}
        rej_method = next(m for m in readiness.read(readiness.DIRECTORY / 'VN30_RESEARCH_METHODOLOGY_REGISTRY.json')
                          ['methods'] if m['id'] == REJ)
        grant = {'contract': 'vn30-wr01-grant-v1', 'status': 'OWNER_AUTHORIZED', 'identity': identity,
                 **POLICY, 'worker': digest(self.registry['workers'][0]), 'methodologyPins': methodology_pins(),
                 'ownerDirection': self.write('direction.json', 'Synthetic test permission only'),
                 'freeze': self.write('freeze.json', freeze), 'analyst': 'Fixture Analyst',
                 'reviewer': 'Fixture Reviewer', 'incremental': change,
                 'alternateRoutes': {'CA-REINV': {'REJ': {'method': REJ, 'source': rej_method['approvalAndSources'][0],
                                                          'provisionalAllowed': True}}}}
        if alter:
            alter(grant)
        pin = self.write('grant-' + digest(grant) + '.json', grant)
        self.write('RESEARCH_EXECUTION_AUTHORIZATIONS.json',
                   {'contract': 'vn30-wr01-owner-authorizations-v1', 'grants': [pin]})
        self.args.authorization = pin['sha256']

    def records(self, prepared):
        dispatch = prepared['dispatch']
        base = {'dispatchHash': prepared['dispatchHash'], 'identity': dispatch['identity']}
        analyst = {**base, 'contract': 'vn30-wr01-analyst-v1', 'author': dispatch['analyst'], 'rows': {}}
        reviewer = {**base, 'contract': 'vn30-wr01-review-v1', 'author': dispatch['reviewer'], 'rows': {}}
        for key in dispatch['rubricIds']:
            ref = 'changed' if self.args.mode == MODES[1] and key == 'BQ-MOAT' else 's'
            entry = {'statement': 'Qualified synthetic fixture', 'refs': [ref]}
            band = self.matrix[key]['canonicalBands'][0]['label']
            judgment = {'rubric': key, 'methodology': readiness.METHOD, 'band': band, 'judgment': 'Fixture economics',
                        'facts': [entry], 'calculations': [entry], 'support': [entry], 'estimates': [],
                        'counterevidence': [entry], 'limitations': 'Fixture only', 'confidence': [1] * 5}
            proposal = {'route': 'CANONICAL', 'points': 0, 'judgment': judgment}
            if key == 'CA-REINV':
                judgment.update(methodology=REJ, band=None, dependency='Synthetic missing growth',
                                whyNoBand='The simulated current observations leave the band unresolved')
                proposal.update(route='REJ', points=None, nrCode='MATERIAL_ECONOMIC_INSUFFICIENCY')
            review = {'proposalHash': digest(proposal), 'checks': {check: entry for check in CHECKS},
                      'disposition': 'ACCEPTED_WITH_LIMITATIONS', 'blockers': []}
            analyst['rows'][key] = {'current': proposal}
            reviewer['rows'][key] = {'current': review}
            if key == 'CA-REINV':
                review.update(disposition='RETAIN_NR', blockers=[{
                    'code': 'RB01', 'challenge': 'Fixture challenge', 'requirement': 'Scope',
                    'defect': 'Current scope', 'effectOnBand': 'N/R', 'alternative': 'No current band'}])
                historical = deepcopy(proposal)
                historical.update(points=1)
                historical['judgment']['band'] = 'PORTFOLIO_REASONABLE_MIXED'
                analyst['rows'][key]['historical'] = {'cutoff': '2026-04-08', 'assessment': historical}
                reviewer['rows'][key].update(
                    historical={**review, 'disposition': 'ACCEPTED_WITH_LIMITATIONS', 'blockers': [],
                                'proposalHash': digest(historical)},
                    applicability={'reviewedAt': self.args.cutoff, 'applicable': True, 'materialInvalidation': False,
                                   'basis': entry, 'expiresOn': '2026-11-15', 'nextReviewTrigger': 'New material data'})
        reviewer['analystHash'] = digest(analyst)
        return analyst, reviewer

    def submit(self, analyst, reviewer):
        for filename, packet in [('analyst.json', analyst), ('reviewer.json', reviewer)]:
            self.write(filename, packet)
        self.args.analyst = self.inputs / 'analyst.json'
        self.assertEqual(readiness.run(self.args)['status'], 'AWAITING_REVIEWER')
        self.args.analyst = None
        self.args.reviewer = self.inputs / 'reviewer.json'
        result = readiness.run(self.args)
        self.args.reviewer = None
        self.assertEqual(result['status'], 'COMPLETED', result)
        self.args.result_readback = True
        self.assertEqual(readiness.run(self.args), result)
        self.args.result_readback = False
        return next(row['result'] for row in result['evidence'] if row['stage'] == 'SCORING')

    def test_full_then_incremental_preserves_predecessor_and_provisional(self):
        started = readiness.run(self.args)
        self.assertEqual(started['status'], 'AWAITING_ANALYST')
        self.assertEqual(started['dispatch']['rubricIds'], list(self.matrix))
        with self.assertRaisesRegex(ValueError, 'RESEARCH_RESULT_NOT_COMPLETE'):
            readiness.run(Namespace(**{**vars(self.args), 'result_readback': True}))
        full = self.submit(*self.records(started))
        self.assertEqual(full['researchScore'], 1)
        self.assertEqual(full['coverage']['provisional']['count'], 1)
        result = self.write('predecessor.json', full)
        acceptance = self.write('acceptance.json', {
            'contract': 'vn30-wr01-accepted-predecessor-v1', 'status': 'ACCEPTED_RESEARCH_ONLY',
            'result': result, 'identity': full['identity'], 'executionAuthorization': full['authorization']})
        self.args.mode = MODES[1]
        self.args.cutoff = '2026-11-01'
        self.args.sector = 'RETAIL'
        review = {'reviewedAt': self.args.cutoff, 'applicable': True, 'materialInvalidation': False,
                  'basis': {'statement': 'Unchanged scope', 'refs': ['s']}, 'expiresOn': '2026-11-15',
                  'nextReviewTrigger': 'New material data'}
        change = {'result': result, 'acceptance': acceptance, 'materialChanges': {}, 'authorizedRubrics': ['BQ-MOAT'],
                  'applicability': {key: review for key in self.matrix if key != 'BQ-MOAT'}}
        self.authorize(change)
        scoped = readiness.run(self.args)
        self.assertEqual(scoped['dispatch']['rubricIds'], ['BQ-MOAT'])
        successor = self.submit(*self.records(scoped))
        self.assertEqual(successor['version'], 2)
        self.assertEqual(successor['researchScore'], 1)
        unchanged = lambda score: [row for row in score['rubrics'] if row['id'] != 'BQ-MOAT']
        self.assertEqual(unchanged(successor), unchanged(full))
        self.assertEqual(readiness.document(result), full)
        self.authorize({**change, 'authorizedRubrics': ['CA-DIL']})
        with self.assertRaisesRegex(ValueError, 'INCREMENTAL_REQUIRED_SCOPE_DECISION'):
            readiness.run(self.args)
        wrong_method = deepcopy(full)
        wrong_method['identity']['methodology'] = 'legacy'
        wrong_pin = self.write('different-method.json', wrong_method)
        self.authorize({**change, 'result': wrong_pin})
        with self.assertRaisesRegex(ValueError, 'INCREMENTAL_COMPARABILITY_REQUIRED_SCOPE_DECISION'):
            readiness.run(self.args)

    def test_all_retained_sector_dispatches(self):
        for symbol, sector, cutoff in [('FPT', 'INDUSTRIAL', '2026-11-13'), ('VNM', 'RETAIL', '2026-10-30'),
                                       ('ACB', 'BANK', '2026-10-30'), ('TCB', 'BANK', '2026-10-30')]:
            with self.subTest(symbol=symbol):
                self.args.ticker = [symbol]
                self.args.cutoff = cutoff
                self.authorize()
                started = readiness.run(self.args)
                self.assertEqual(started['dispatch']['identity']['sector'], sector)
                self.assertEqual(self.submit(*self.records(started))['coverage']['effective']['count'], 23)

    def test_rejects_request_and_authority_mismatches(self):
        cases = [
            ({'ticker': ['FPT'], 'sector': 'INDUSTRIAL'}, 'RESEARCH_EXECUTION_AUTHORITY_SCOPE'),
            ({'cutoff': '2026-10-31', 'sector': 'RETAIL'}, 'RESEARCH_EXECUTION_AUTHORITY_SCOPE'),
            ({'cutoff': '2026-11-30', 'sector': 'RETAIL'}, 'REFERENCE_DATE_COVERAGE_UNVERIFIED'),
            ({'cutoff': '2026-11-01', 'sector': 'REAL_ESTATE'}, 'SECTOR_NOT_EXECUTION_QUALIFIED'),
            ({'methodology_version': 'wrong'}, 'UNSUPPORTED_RESEARCH_METHODOLOGY'),
            ({'authorization': 'unregistered'}, 'MATCHING_OWNER_EXECUTION_AUTHORIZATION_REQUIRED'),
        ]
        for overrides, error in cases:
            with self.subTest(error=error), self.assertRaisesRegex(ValueError, error):
                readiness.run(Namespace(**{**vars(self.args), **overrides}))
        for invalid in [{'evidencePolicy': 'DOWNLOAD'}, {'outputScope': 'PRODUCTION'},
                        {'status': 'DRY_RUN'}, {'publicationAuthorized': True}]:
            self.authorize(alter=lambda grant: grant.update(invalid))
            with self.assertRaisesRegex(ValueError, 'RESEARCH_EXECUTION_AUTHORITY_SCOPE'):
                readiness.run(self.args)
        self.write('RESEARCH_WORKER_REGISTRY.json', {**self.registry, 'workers': []})
        with self.assertRaisesRegex(ValueError, 'RESEARCH_WORKER_NOT_REGISTERED'):
            readiness.run(self.args)

    def test_missing_or_cross_ticker_records_and_completed_mutation(self):
        started = readiness.run(self.args)
        analyst, reviewer = self.records(started)
        self.write('reviewer.json', reviewer)
        self.args.reviewer = self.inputs / 'reviewer.json'
        with self.assertRaisesRegex(ValueError, 'ANALYST_OUTPUT_REQUIRED_BEFORE_REVIEW'):
            readiness.run(self.args)
        self.args.reviewer = None
        wrong = deepcopy(analyst)
        wrong['identity']['ticker'] = 'ACB'
        self.write('wrong.json', wrong)
        self.args.analyst = self.inputs / 'wrong.json'
        with self.assertRaisesRegex(ValueError, 'SUBMISSION_IDENTITY_OR_ROLE'):
            readiness.run(self.args)
        self.args.analyst = None
        self.submit(analyst, reviewer)
        self.args.analyst = self.inputs / 'wrong.json'
        with self.assertRaisesRegex(ValueError, 'COMPLETED_SCORE_MUTATION_DENIED'):
            readiness.run(self.args)

    def test_bounded_revision_preserves_initial_records(self):
        started = readiness.run(self.args)
        analyst, reviewer = self.records(started)
        self.write('analyst.json', analyst)
        self.args.analyst = self.inputs / 'analyst.json'
        self.assertEqual(readiness.run(self.args)['status'], 'AWAITING_REVIEWER')
        self.args.analyst = None
        challenged = deepcopy(reviewer)
        test_row = challenged['rows']['BQ-MOAT']['current']
        test_row.update(disposition='REVISION_REQUIRED',
                        blockers=reviewer['rows']['CA-REINV']['current']['blockers'])
        self.write('challenge.json', challenged)
        self.args.reviewer = self.inputs / 'challenge.json'
        self.assertEqual(readiness.run(self.args)['status'], 'REVIEW_CHALLENGE_RECORDED')
        revised = {**analyst, 'supersedes': digest(analyst)}
        reviewer['analystHash'] = digest(revised)
        self.args.reviewer = None
        self.submit(revised, reviewer)
        home = next(self.store.glob('executions/VNM/exec-*'))
        self.assertEqual(readiness.read(home / 'ANALYST.json'), analyst)
        self.assertEqual(readiness.read(home / 'CHALLENGE.json'), challenged)

    def test_invalid_band_and_missing_fact_foundation(self):
        from tools.scoring.vn30_research_worker import validate_judgment
        analyst, reviewer = self.records(readiness.run(self.args))
        proposal = analyst['rows']['BQ-MOAT']['current']
        review = reviewer['rows']['BQ-MOAT']['current']
        for invalid, code in [({'points': 600}, 'INVALID_RUBRIC_BAND'),
                              ({'judgment': {**proposal['judgment'], 'facts': []}},
                               'ASSESSMENT_FACTUAL_FOUNDATION_REQUIRED')]:
            changed = {**proposal, **invalid}
            with self.assertRaisesRegex(ValueError, code):
                validate_judgment('BQ-MOAT', changed, {**review, 'proposalHash': digest(changed)},
                                  {'s'}, self.matrix['BQ-MOAT'], {}, [])
