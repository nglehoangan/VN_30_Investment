"""Isolated WR01 transactions. All observations and assessments are synthetic."""
from argparse import Namespace
from copy import deepcopy
from hashlib import sha256
import json
from pathlib import Path
import shutil
import sys
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parent))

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
        # This class exercises the legacy, pre-FR transaction/replay contract.
        # The prospective receipt gate and real FR queue have separate tests.
        historical_gate = patch('tools.scoring.vn30_research_worker.financial_trace', return_value=None)
        historical_gate.start()
        self.addCleanup(historical_gate.stop)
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

    def test_signed_reviewer_ingestion_reuses_actual_wr01_worker(self):
        from test_delegated_approval import DelegationFixture
        from tools.scoring.vn30_delegation_operator import OperatorStore, envelope
        from tools.scoring.vn30_standing_research import CRITERIA as STANDING_CRITERIA, submit_review

        fixture = type("ReviewFixture", (DelegationFixture,), {})()
        fixture.addCleanup = self.addCleanup
        fixture.configure_delegation()
        self.args.sector = "RETAIL"
        started = readiness.run(self.args)
        dispatch = started["dispatch"]
        analyst, reviewer = self.records(started)
        self.write("signed-analyst.json", analyst)
        self.args.analyst = self.inputs / "signed-analyst.json"
        self.assertEqual(readiness.run(self.args)["status"], "AWAITING_REVIEWER")
        self.args.analyst = None
        operator_path = self.store.parent / "signed-review-operator"
        operator_path.mkdir(mode=0o700)
        (operator_path / "owner-public.pem").write_bytes(fixture.key.read_bytes())
        operator = OperatorStore(operator_path)
        identity = dispatch["identity"]
        member = self.universe.eligible("VNM", identity["cutoff"])
        parent = fixture.parent | {
            "contract": "vn30-standing-research-v2", "allowedOperations": ["RESEARCH_EVALUATE_ISOLATED"],
            "acceptanceCriteriaVersion": STANDING_CRITERIA,
            "scope": {**{k: identity[k] for k in ("ticker", "sector", "cutoff", "universe")},
                      "environment": "ISOLATED_RESEARCH", "purpose": "RETROSPECTIVE_RESEARCH"},
            "methodologyVersions": [identity["methodology"]],
            "research": {"securityId": member["securityId"], "through": identity["cutoff"],
                         "worker": digest(dispatch["worker"]), "methodologyPinsHash": digest(dispatch["methodologyPins"]),
                         "sourcePolicies": [digest(POLICY)], "analyst": dispatch["analyst"],
                         "reviewer": dispatch["reviewer"],
                         "reviewerKeyHash": sha256(fixture.key.read_bytes()).hexdigest()},
        }
        operator.issue(parent, fixture.private_key)
        self.write("signed-review.json", envelope(reviewer, fixture.private_key))
        options = dict(universe=self.universe, operator=operator, executor=parent["executor"],
                       envelope_path=self.inputs / "signed-review.json", reviewer_key=fixture.key)
        result, proof = submit_review(self.args, **options)
        self.assertEqual(result["status"], "COMPLETED")
        card = next(row["result"] for row in result["evidence"] if row["stage"] == "SCORING")
        self.assertEqual(card["coverage"]["completedAssessments"], 23)
        self.assertEqual(proof["envelopeHash"], card["reviewHash"])
        self.assertEqual(submit_review(self.args, **options), (result, proof))

        from control import Rollout
        from tools.scoring.delegated_research_acceptance import (
            CRITERIA, ISOLATED_RESEARCH_ACCEPT, prepare_formal_lineage,
        )

        acceptance = fixture.parent | {
            "id": "signed-review-research-acceptance",
            "scope": parent["scope"] | {"environment": "ISOLATED_FIXTURE"},
            "allowedOperations": [ISOLATED_RESEARCH_ACCEPT],
            "methodologyVersions": parent["methodologyVersions"],
            "acceptanceCriteriaVersion": CRITERIA,
        }
        operator.issue(acceptance, fixture.private_key)
        self.args.result_readback = True
        candidate = prepare_formal_lineage(
            args=self.args, rollout=Rollout(self.store, self.universe),
            operator=operator, executor=parent["executor"], delegation_id=acceptance["id"],
        )
        self.assertEqual(candidate["research"]["executionId"], result["executionId"])
        self.assertEqual(candidate["research"]["reviewHash"], proof["envelopeHash"])
        self.assertEqual(candidate["research"]["scorecardHash"], digest(card))
        self.assertEqual(candidate["state"], "PENDING_PURPOSE_SPECIFIC_ADMISSION")


    def test_standing_dispatch_without_direct_grant_and_native_zero(self):
        from test_delegated_approval import DelegationFixture
        from tools.scoring.vn30_delegation_operator import OperatorStore, envelope
        from tools.scoring.vn30_standing_research import CRITERIA, StandingExecution
        from tools.scoring.vn30_research_worker import resolve_worker

        import os

        durable = os.environ.get("VN30_RETAIN_NATIVE_VALIDATION") == "1"
        if durable:
            self.store = readiness.ROOT / "outputs/vn30-rollout/acceptance/native-validation-v1"
            self.store.mkdir()
            self.inputs = self.store / "fixture-inputs"
            self.inputs.mkdir()
            self.args.store = self.store
            fresh_registry = patch("tools.scoring.vn30_research_worker.WR01", self.inputs)
            fresh_registry.start()
            self.addCleanup(fresh_registry.stop)
            self.write("RESEARCH_WORKER_REGISTRY.json", self.registry)
            self.authorize()
        fixture = type("StandingFixture", (DelegationFixture,), {})()
        fixture.addCleanup = self.addCleanup
        fixture.configure_delegation()
        operator_path = (self.store if durable else self.store.parent) / "standing-operator"
        operator_path.mkdir(mode=0o700)
        (operator_path / "owner-public.pem").write_bytes(fixture.key.read_bytes())
        operator = OperatorStore(operator_path)
        direct_registry = self.inputs / "RESEARCH_EXECUTION_AUTHORIZATIONS.json"
        grant = readiness.document(readiness.read(direct_registry)["grants"][0])
        direct_registry.unlink()
        self.args.authorization = None
        self.args.sector = "RETAIL"
        freeze = readiness.document(grant["freeze"])
        identity = freeze["identity"]
        note = {"rationale": "Controlled fixture evidence for adverse balance sheet", "refs": ["s"]}
        band = self.matrix["FH-BS"]["canonicalBands"][0]["label"]
        assessment = {"id": "FH-BS", "method": "NONFINANCIAL", "materialFunding": False,
                      "counter": note | {"resolved": True}, "maximumSupported": False,
                      "exceptionalJustification": "", "proposed": {"points": 0, "band": band},
                      "topics": {key: note for key in ("capital", "asset_quality", "leverage_context")}}
        native_pin = self.write("native-input.json", {"contract": "vn30-wr01-native-input-v1",
            "identity": identity, "author": grant["analyst"], "rubric": "FH-BS", "assessment": assessment})
        freeze["sources"]["native"] = freeze["sources"]["s"] | {"pin": native_pin}
        freeze["dependencies"]["FH-BS"].append("native")
        subject = {"contract": "vn30-standing-wr01-subject-v1", "freeze": self.write("native-freeze.json", freeze),
                   "analyst": grant["analyst"], "reviewer": grant["reviewer"], "nativeInputs": {"FH-BS": "native"}}
        registered = resolve_worker(MODES[0], identity["sector"])
        parent = fixture.parent | {
            "contract": "vn30-standing-research-v2", "allowedOperations": ["RESEARCH_EVALUATE_ISOLATED"],
            "acceptanceCriteriaVersion": CRITERIA, "methodologyVersions": [identity["methodology"]],
            "scope": {**{key: identity[key] for key in ("ticker", "sector", "cutoff", "universe")},
                      "environment": "ISOLATED_RESEARCH", "purpose": "RETROSPECTIVE_RESEARCH"},
            "research": {"securityId": self.universe.eligible("VNM", identity["cutoff"])["securityId"],
                         "through": identity["cutoff"], "worker": digest(StandingExecution.worker_identity(registered)),
                         "methodologyPinsHash": digest(methodology_pins()), "sourcePolicies": [digest(POLICY)],
                         "analyst": grant["analyst"], "reviewer": grant["reviewer"],
                         "reviewerKeyHash": sha256(fixture.key.read_bytes()).hexdigest()},
        }
        operator.issue(parent, fixture.private_key)
        operator.issue(parent | {"id": "equal-scope"}, fixture.private_key)
        runner = StandingExecution(operator, parent["executor"], subject)
        with self.assertRaisesRegex(ValueError, "STANDING_RESEARCH_AUTHORITY_AMBIGUOUS"):
            runner.run(self.args)
        operator.revoke("equal-scope", fixture.private_key, "fixture disambiguation")
        from contextlib import redirect_stdout
        from io import StringIO
        from tools.scoring import vn30_lifecycle

        subject_path = operator.path(f"wr01-VNM-{identity['cutoff']}", "subject")
        subject_path.write_text(json.dumps(subject))
        command = ("--mode", "resume", "--target-stage", "effective_scores", "--ticker", "VNM",
                   "--cutoff", identity["cutoff"], "--universe-version", self.universe.pin["version"],
                   "--delegation", "auto", "--isolated-operator-store", str(operator_path),
                   "--isolated-executor", parent["executor"], "--store", str(self.store),
                   "--standing-subject", str(subject_path))
        stdout = StringIO()
        with patch.dict("os.environ", {"VN30_OPERATOR_STORE": "", "VN30_DELEGATION_EXECUTOR": ""}):
            with redirect_stdout(stdout):
                status = vn30_lifecycle.main(command)
        self.assertEqual(status, 0, stdout.getvalue())
        started = json.loads(stdout.getvalue())["research"]
        self.assertEqual(started["status"], "AWAITING_ANALYST")
        result = started["dispatch"]["nativeResults"]["FH-BS"]
        self.assertEqual((result["status"], result["output"]["points"]), ("NATIVE_NUMERIC", 0))
        self.assertEqual(runner.run(self.args), started)
        analyst, reviewer = self.records(started)
        analyst["rows"]["CA-REINV"].pop("historical")
        reviewer["rows"]["CA-REINV"].pop("historical")
        reviewer["rows"]["CA-REINV"].pop("applicability")
        analyst["rows"]["FH-BS"]["current"]["points"] = 1
        self.write("standing-analyst.json", analyst)
        self.args.analyst = self.inputs / "standing-analyst.json"
        with self.assertRaisesRegex(ValueError, "WR01_NATIVE_ANALYST_RESULT_MISMATCH"):
            runner.run(self.args)
        from tools.scoring.vn30_wr01_native import draft_rows

        native_row = draft_rows(started["dispatch"]["nativeResults"])["FH-BS"]["current"]
        current = analyst["rows"]["FH-BS"]["current"]
        current.update(native_row | {"judgment": current["judgment"] | native_row["judgment"]})
        reviewer["rows"]["FH-BS"]["current"]["proposalHash"] = digest(analyst["rows"]["FH-BS"]["current"])
        reviewer["analystHash"] = digest(analyst)
        self.write("standing-analyst.json", analyst)
        self.assertEqual(runner.run(self.args)["status"], "AWAITING_REVIEWER")
        self.args.analyst = None
        reviewed = StandingExecution(operator, parent["executor"], subject, reviewer_key=fixture.key,
                                     review=envelope(reviewer, fixture.private_key))
        scored = reviewed.run(self.args)
        self.assertEqual(scored["status"], "COMPLETED")
        from control import Rollout
        from tools.scoring.delegated_research_acceptance import (
            CRITERIA as ACCEPTANCE_CRITERIA, ISOLATED_RESEARCH_ACCEPT, prepare_formal_lineage,
        )

        acceptance = fixture.parent | {
            "id": "standing-accepted-result", "scope": parent["scope"] | {"environment": "ISOLATED_FIXTURE"},
            "allowedOperations": [ISOLATED_RESEARCH_ACCEPT], "acceptanceCriteriaVersion": ACCEPTANCE_CRITERIA,
            "methodologyVersions": parent["methodologyVersions"],
        }
        operator.issue(acceptance, fixture.private_key)
        self.args.result_readback = True
        lineage = prepare_formal_lineage(args=self.args, rollout=Rollout(self.store, self.universe),
            operator=operator, executor=parent["executor"], delegation_id=acceptance["id"], standing=runner)
        self.assertEqual(lineage["research"]["executionId"], scored["executionId"])
        self.assertEqual(lineage["state"], "PENDING_PURPOSE_SPECIFIC_ADMISSION")
        if durable:
            self.assertEqual(prepare_formal_lineage(args=self.args, rollout=Rollout(self.store, self.universe),
                operator=operator, executor=parent["executor"], delegation_id=acceptance["id"], standing=runner), lineage)
            return
        operator.revoke(parent["id"], fixture.private_key, "fixture revocation")
        self.args.result_readback = True
        with self.assertRaisesRegex(ValueError, "STANDING_RESEARCH_AUTHORITY_UNAVAILABLE"):
            runner.run(self.args)

    def test_goal_preflight_surfaces_empty_evidence_before_dispatch(self):
        from tools.scoring.vn30_goal import research_preflight

        registry = readiness.read(self.inputs / "RESEARCH_EXECUTION_AUTHORIZATIONS.json")
        grant_pin = registry["grants"][0]
        grant = readiness.document(grant_pin)
        identity = grant["identity"]
        self.assertEqual(research_preflight(identity, grant_pin)["status"], "COMPLETED")
        freeze = readiness.document(grant["freeze"])
        freeze["dependencies"]["BQ-MOAT"] = []
        grant["freeze"] = self.write("empty-freeze.json", freeze)
        grant_pin = self.write("empty-grant.json", grant)
        self.write("RESEARCH_EXECUTION_AUTHORIZATIONS.json", registry | {"grants": [grant_pin]})
        result = research_preflight(identity, grant_pin)
        self.assertEqual(result["code"], "WR01_REVIEW_REQUIRES_ELIGIBLE_REFERENCES")
        self.assertEqual(result["rubrics"], ["BQ-MOAT"])
        self.assertFalse(self.store.exists())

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

    def test_codex_cli_handoff_uses_pinned_dispatch_and_actual_review_submission(self):
        from contextlib import redirect_stdout
        from io import StringIO
        from tools.scoring import vn30_lifecycle

        command = ("--ticker", "VNM", "--cutoff", self.args.cutoff, "--mode", "resume",
                   "--target-stage", "effective_scores", "--research-mode", "full",
                   "--research-authorization", self.args.authorization, "--store", str(self.store))

        def invoke(*flags):
            output = StringIO()
            with redirect_stdout(output):
                code = vn30_lifecycle.main((*command, *flags))
            packet = json.loads(output.getvalue())
            self.assertEqual(code, 0, packet)
            return packet

        started = invoke()
        analyst, reviewer = self.records(started["research"])
        handoff = started["codexHandoff"]
        self.assertEqual(handoff["submissionHeader"], {k: v for k, v in analyst.items() if k != "rows"})
        self.assertEqual(handoff["evidence"]["identity"], analyst["identity"])
        self.assertFalse(handoff["independentReviewClaimed"])
        self.write("codex-analyst.json", analyst)
        reviewed = invoke("--analyst", str(self.inputs / "codex-analyst.json"))
        self.assertEqual(reviewed["codexHandoff"]["submissionHeader"],
                         {k: v for k, v in reviewer.items() if k != "rows"})
        self.write("codex-reviewer.json", reviewer)
        done = invoke("--reviewer", str(self.inputs / "codex-reviewer.json"))
        self.assertEqual(done["status"], "COMPLETED")
        self.assertEqual(invoke("--research-result-readback")["research"], done["research"])

    def test_signed_research_acceptance_uses_same_persisted_wr01_campaign(self):
        from datetime import datetime, timedelta, timezone
        import subprocess
        from control import Rollout
        from tools.scoring.delegated_research_acceptance import accept, CRITERIA, ISOLATED_RESEARCH_ACCEPT
        from tools.scoring.vn30_delegation_operator import OperatorStore

        from tools.maintenance.campaign_retention import CAMPAIGNS
        base = readiness.ROOT / CAMPAIGNS
        base.mkdir(parents=True, exist_ok=True)
        retained = TemporaryDirectory(dir=base, prefix="VNM-retention-test-")
        self.addCleanup(retained.cleanup)
        self.store = Path(retained.name)
        self.args.store = self.store
        started = readiness.run(self.args)
        card = self.submit(*self.records(started))
        directory = self.store / "acceptance-operator"
        directory.mkdir(mode=0o700)
        key = self.inputs / "fixture-key.pem"
        openssl = shutil.which("openssl")
        if openssl is None:
            self.skipTest("OpenSSL is unavailable on this host")
        subprocess.run([openssl, "genrsa", "-out", str(key), "2048"],
                       check=True, capture_output=True)
        subprocess.run([openssl, "rsa", "-in", str(key), "-pubout", "-out",
                        str(directory / "owner-public.pem")], check=True, capture_output=True)
        operator = OperatorStore(directory)
        identity = card["identity"]
        now = datetime.now(timezone.utc)
        payload = {"contract": "vn30-owner-delegation-v1", "id": "accept-fixture",
                   "ownerAuthorizationReference": "test key only", "executor": "test-codex",
                   "scope": {**{k: identity[k] for k in ("ticker", "sector", "cutoff", "universe")},
                             "purpose": "RETROSPECTIVE_RESEARCH", "environment": "ISOLATED_FIXTURE"},
                   "allowedOperations": [ISOLATED_RESEARCH_ACCEPT], "forbiddenOperations": [],
                   "methodologyVersions": [identity["methodology"]], "acceptanceCriteriaVersion": CRITERIA,
                   "validFrom": (now - timedelta(minutes=1)).isoformat(),
                   "expiresAt": (now + timedelta(minutes=2)).isoformat(), "revoked": False, "maximumRetries": 0,
                   "materialChangePolicy": "EXACT_SUBJECT_REVALIDATION_REQUIRED"}
        self.args.result_readback = True
        options = dict(args=self.args, rollout=Rollout(self.store, self.universe),
                       operator=operator, executor="test-codex", delegation_id=payload["id"])
        with self.assertRaises(FileNotFoundError):
            accept(**options)
        variants = (
            ("wrong-purpose", {**payload["scope"], "purpose": "COMPANY_ASSESSMENT_ONLY"},
             "SCOPE_MISMATCH_purpose", payload["expiresAt"], False),
            ("wrong-ticker", {**payload["scope"], "ticker": "FPT"},
             "SCOPE_MISMATCH_ticker", payload["expiresAt"], False),
            ("wrong-cutoff", {**payload["scope"], "cutoff": "2026-10-29"},
             "SCOPE_MISMATCH_cutoff", payload["expiresAt"], False),
            ("expired", payload["scope"], "DELEGATION_INACTIVE", (now - timedelta(seconds=1)).isoformat(), False),
            ("revoked", payload["scope"], "DELEGATION_REVOKED", payload["expiresAt"], True),
        )
        for name, scope, blocker, expiry, revoke in variants:
            operator.issue({**payload, "id": name, "scope": scope, "expiresAt": expiry}, key)
            if revoke:
                operator.revoke(name, key, "fixture revocation before acceptance")
            with self.assertRaisesRegex(ValueError, blocker):
                accept(**(options | {"delegation_id": name}))
        operator.issue({**payload, "id": "wrong-operation", "allowedOperations": ["REVERSIBLE_CLEANUP"]}, key)
        with self.assertRaisesRegex(ValueError, "OPERATION_NOT_DELEGATED"):
            accept(**(options | {"delegation_id": "wrong-operation"}))
        with self.assertRaisesRegex(ValueError, "ISOLATED_RESEARCH_OPERATION_SCOPE_REQUIRED"):
            operator.issue({**payload, "scope": {**payload["scope"], "environment": "LIVE"}}, key)
        operator.issue(payload, key)
        envelope_path = operator.path(payload["id"], "delegation")
        signed_bytes = envelope_path.read_bytes()
        altered = json.loads(signed_bytes)
        altered["signature"] = "00"
        envelope_path.write_text(json.dumps(altered))
        with self.assertRaisesRegex(ValueError, "INVALID_OWNER_PROVENANCE"):
            accept(**options)
        envelope_path.write_bytes(signed_bytes)
        with self.assertRaisesRegex(ValueError, "EXECUTOR_MISMATCH"):
            accept(**(options | {"executor": "other"}))
        rollout = options["rollout"]
        job = rollout.jobs(started["queueId"])[0]
        state = rollout.state(job)
        result_path = rollout.home(job) / state["resultFile"]
        saved_result = result_path.read_bytes()
        changed_result = json.loads(saved_result)
        changed_result["evidence"][-1]["result"]["researchScore"] += 1
        result_path.write_text(json.dumps(changed_result))
        with self.assertRaisesRegex(ValueError, "EXECUTION_RESULT_INTEGRITY"):
            accept(**options)
        result_path.write_bytes(saved_result)
        from contextlib import redirect_stdout
        from io import StringIO
        from tools.scoring import vn30_lifecycle

        command = (
            "--ticker", self.args.ticker[0], "--cutoff", self.args.cutoff, "--mode", "resume",
            "--target-stage", "research_adoption", "--research-mode", "full",
            "--research-authorization", self.args.authorization, "--research-result-readback",
            "--isolated-operator-store", str(directory), "--store", str(self.store),
        )
        with patch.dict("os.environ", {"VN30_OPERATOR_STORE": "", "VN30_DELEGATION_EXECUTOR": ""}):
            output = StringIO()
            with redirect_stdout(output):
                code = vn30_lifecycle.main((*command, "--delegation", "auto", "--isolated-executor", "wrong-host"))
            blocked = json.loads(output.getvalue())
            self.assertEqual((code, blocked["reason"]), (1, "NO_MATCH"))
            proposal = blocked["delegationResolution"]["unsignedProposal"]
            self.assertEqual(proposal["allowedOperations"], [ISOLATED_RESEARCH_ACCEPT])
            self.assertEqual(proposal["scope"], payload["scope"])
            self.assertFalse((rollout.home(job) / "DELEGATED_RESEARCH_ACCEPTANCE.json").exists())
            output = StringIO()
            with patch.dict("os.environ", {"VN30_OPERATOR_STORE": str(directory / "unavailable")}):
                with redirect_stdout(output):
                    code = vn30_lifecycle.main((*command, "--delegation", "auto", "--isolated-executor", "test-codex"))
            unavailable = json.loads(output.getvalue())["delegationResolution"]
            self.assertEqual((code, unavailable["status"]), (1, "OPERATOR_STORE_UNAVAILABLE"))
            self.assertEqual(unavailable["unsignedProposal"]["executor"], "test-codex")
            self.assertEqual(unavailable["subject"], blocked["delegationResolution"]["subject"])
            self.assertFalse((rollout.home(job) / "DELEGATED_RESEARCH_ACCEPTANCE.json").exists())
            output = StringIO()
            with redirect_stdout(output):
                status = vn30_lifecycle.main((*command, "--delegation", "auto", "--isolated-executor", "test-codex"))
        self.assertEqual(status, 0, output.getvalue())
        report = json.loads(output.getvalue())
        self.assertEqual(report["delegationResolution"]["delegationId"], payload["id"])
        self.assertEqual(report["resumeAt"], "source_admission")
        receipt = report["researchAcceptance"]
        self.acceptance_receipt = receipt
        self.assertEqual(receipt["campaignId"], started["executionId"])
        self.assertEqual(receipt["subject"]["scorecardHash"], digest(card))
        self.assertFalse(receipt["formalAuthority"])
        self.assertEqual(receipt, accept(**options))
        from tools.scoring.delegated_research_acceptance import prepare_formal_lineage

        lineage = prepare_formal_lineage(**options)
        self.assertEqual(lineage["research"]["scorecardHash"], digest(card))
        self.assertEqual(lineage["research"]["executionId"], started["executionId"])
        self.assertEqual(lineage["research"]["reviewHash"], card["reviewHash"])
        self.assertEqual(lineage["state"], "PENDING_PURPOSE_SPECIFIC_ADMISSION")
        self.assertFalse(lineage["formalAuthority"])
        operator.revoke(payload["id"], key, "fixture revocation before formal handoff")
        with self.assertRaisesRegex(ValueError, "DELEGATION_REVOKED"):
            prepare_formal_lineage(**options)
