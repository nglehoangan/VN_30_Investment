"""Controlled WP3 input exercises the approved compound evaluator."""
from pathlib import Path
from tempfile import TemporaryDirectory, TemporaryFile
import unittest

from tools.scoring import vn30_research_readiness as research
from tools.scoring import vn30_wr01_native as native
from tools.maintenance.common import atomic_json, sha256_file


class EvidenceExpiryTests(unittest.TestCase):
    def test_provisional_native_result_cannot_verify_as_current(self):
        output = {"route": "HISTORICAL", "points": 0, "band": "RETAINED",
                  "historicalCarry": {"cutoff": "2026-03-20"}}
        receipts = {"BQ-MOAT": {"status": "NATIVE_NUMERIC", "output": output}}
        alternate = {"BQ-MOAT": {"HISTORICAL": {"provisionalAllowed": True}}}
        assessment = {"route": "HISTORICAL", "points": 0, "judgment": {"band": "RETAINED"}}
        with self.assertRaisesRegex(ValueError, "WR01_NATIVE_HISTORICAL_CLASSIFICATION"):
            native.verify_proposal({"BQ-MOAT": {"current": assessment}}, receipts, alternate)
        native.verify_proposal({"BQ-MOAT": {"current": {"points": None},
                                           "historical": {"cutoff": "2026-03-20",
                                                          "assessment": assessment}}}, receipts, alternate)

    def test_policy_precedence_and_article_10_earlier_limits(self):
        from tools.scoring.vn30_wr01_compatibility import annual_disclosure_boundary, policy_evidence_expiry

        annual = "ANNUAL_REPORT"
        audited = "AUDITED_ANNUAL_STATEMENTS"
        self.assertEqual(annual_disclosure_boundary("2026-12-31", annual), "2027-04-20")
        self.assertEqual(annual_disclosure_boundary("2026-12-31", audited), "2027-03-31")
        self.assertEqual(annual_disclosure_boundary(
            "2026-12-31", annual, audited_published_on="2027-03-10"), "2027-03-30")
        self.assertEqual(annual_disclosure_boundary(
            "2026-12-31", audited, audit_signed_on="2027-03-10"), "2027-03-20")
        basis = {"authority": "Controlled source", "calculation": "Fixture basis",
                 "limitations": "Controlled dates", "confidence": "Fixture"}
        source = {"ref": "annual", "role": "DECISIVE", "periodic": True, "periodEnd": "2025-12-31",
                  "nextPublicationBases": {"STATUTORY_DEADLINE": basis | {"date": "2027-04-20"},
                                           "HISTORICAL_PATTERN": basis | {"date": "2027-03-10"}}}
        self.assertEqual(policy_evidence_expiry([source])["proposedExpiresOn"], "2027-04-21")
        source["nextPublicationBases"]["ISSUER_SCHEDULE"] = basis | {"date": "2027-04-02"}
        self.assertEqual(policy_evidence_expiry([source])["proposedExpiresOn"], "2027-04-02")

    def test_decisive_schedule_caps_and_material_event(self):
        from tools.scoring.vn30_wr01_compatibility import propose_evidence_expiry

        annual = {"ref": "annual", "role": "DECISIVE", "periodic": True,
                  "periodEnd": "2025-12-31", "publicationDate": "2026-03-20",
                  "expectedNextPublication": "2027-03-25"}
        statements = annual | {"ref": "statements", "expectedNextPublication": "2027-03-12"}
        context = annual | {"ref": "context", "role": "CONTEXTUAL", "expectedNextPublication": "2026-11-30"}
        evidence = [annual, statements, context]
        self.assertEqual(propose_evidence_expiry(evidence)["proposedExpiresOn"], "2027-03-12")
        self.assertEqual(propose_evidence_expiry(
            evidence, existing_review={"legacyValidThrough": "2027-02-28"}
        )["proposedExpiresOn"], "2027-03-01")
        self.assertEqual(propose_evidence_expiry(
            evidence, material_review_dates=["2026-12-07"]
        )["proposedExpiresOn"], "2026-12-07")

    def test_missing_periodic_schedule_and_explicit_nonperiodic_cap(self):
        from tools.scoring.vn30_wr01_compatibility import propose_evidence_expiry

        source = {"ref": "source", "role": "DECISIVE", "periodic": True,
                  "publicationDate": "2026-08-31", "periodEnd": "2026-06-30"}
        self.assertEqual(propose_evidence_expiry([source], default_months=6),
                         {"proposedExpiresOn": None, "knownUpperBound": None,
                          "unresolvedDecisiveRefs": ["source"]})
        event = source | {"periodic": False}
        self.assertIsNone(propose_evidence_expiry([event])["proposedExpiresOn"])
        self.assertEqual(propose_evidence_expiry([event], default_months=6)["proposedExpiresOn"], "2027-02-28")


class NativeGrowthTests(unittest.TestCase):
    def test_bounded_growth_fallback_zero_and_unqualified_gap(self):
        identity = {"ticker": "VNM", "sector": "RETAIL", "cutoff": "2026-10-30"}
        note = {"rationale": "Controlled evidence ties declining volumes to comparable per-share earnings",
                "refs": ["history"]}
        profile = {name: note for name in (
            "trend", "base_effects", "per_share", "acquisitions", "persistent_deterioration")}
        assessment = {
            "id": "GQ-HIST", "normalization": "NONFINANCIAL", "scopeAligned": True,
            "direct": {"proposal": None, "evidence": {},
                       "detailGap": "NORMALIZED_ORGANIC_AND_PER_SHARE_BRIDGE_UNAVAILABLE", "knownAdverse": False},
            "profile": {"proposal": {"band": "STRUCTURAL_VALUE_DESTRUCTIVE_CONTRACTION", "points": 0,
                                     "rationale": "Adverse observed trend", "higher": "No recovery shown",
                                     "lower": "No lower band"}, "evidence": profile, "reason": ""},
            "counter": [note | {"effectOnBand": "No material contradiction in the fixture",
                                "disposition": "BOUNDED_LIMITATION"}],
            "limitations": ["Limited comparability"], "assumptions": ["Same shareholder perimeter"],
        }
        with TemporaryDirectory(dir=research.ROOT, prefix=".wr01-native-test-") as folder:
            path = Path(folder) / "parameters.json"
            history = Path(folder) / "history.json"
            atomic_json(history, {"prior": 10, "current": 5})

            def run():
                atomic_json(path, {"contract": "vn30-wr01-native-input-v1", "rubric": "GQ-HIST",
                                   "author": "fixture Analyst", "identity": identity, "assessment": assessment})
                freeze = {"identity": identity, "dependencies": {"GQ-HIST": ["history", "input"]},
                          "sources": {
                              "history": {"locator": "/current", "pin": {
                                  "path": str(history.relative_to(research.ROOT)), "sha256": sha256_file(history)}},
                              "input": {"pin": {"path": str(path.relative_to(research.ROOT)),
                                                 "sha256": sha256_file(path)}},
                          }}
                with TemporaryFile() as lease:
                    return native.execute(freeze, "fixture Analyst", {"GQ-HIST": "input"},
                                          recheck=lambda: None, lease=lease.fileno())["GQ-HIST"]

            receipt = run()
            self.assertEqual((receipt["output"]["route"], receipt["output"]["points"]), ("A_PROFILE", 0))
            self.assertTrue(receipt["output"]["routes"]["A"]["evaluated"])
            with self.assertRaisesRegex(ValueError, "NATIVE_ALTERNATE_BAND_BINDING_REQUIRED"):
                native.verify_proposal({}, {"GQ-HIST": receipt})
            directory = research.DIRECTORY
            matrix = {row["rubric"]: row for row in research.read(directory /
                "VN30_23_RUBRIC_ASSESSMENT_MATRIX.json")["rubrics"]}
            registry = research.read(directory / "VN30_RESEARCH_METHODOLOGY_REGISTRY.json")
            exact = native.exact_alternates({"GQ-HIST": receipt}, matrix, registry)
            draft = native.draft_rows({"GQ-HIST": receipt}, exact)
            native.verify_proposal(draft, {"GQ-HIST": receipt}, exact)
            self.assertEqual(exact["GQ-HIST"]["A_PROFILE"]["bands"],
                             [{"label": "STRUCTURAL_VALUE_DESTRUCTIVE_CONTRACTION", "min": 0, "max": 0}])
            self.assertFalse(exact["GQ-HIST"]["A_PROFILE"]["provisionalAllowed"])
            from tools.maintenance.common import digest_json
            from tools.scoring.vn30_research_worker import CHECKS, validate_judgment

            entry = {"statement": "Comparable synthetic earnings fell from ten to five.",
                     "refs": ["history"]}
            calculation = {**entry, "arithmetic": {"operands": ["5", "10"], "operator": "DIVIDE",
                                                   "result": "0.5", "tolerance": "0"}}
            judgment = {"judgment": "Controlled deterioration assessment", "limitations": "Fixture only",
                        "facts": [entry], "calculations": [calculation], "estimates": [],
                        "support": [entry], "counterevidence": [entry], "confidence": [1] * 5}
            dispatch = {"identity": identity, "analyst": "fixture Analyst", "rubricIds": ["GQ-HIST"],
                        "routes": [matrix["GQ-HIST"]], "nativeResults": {"GQ-HIST": receipt},
                        "alternateRoutes": exact}
            submission = {"contract": "vn30-wr01-native-judgments-v1", "identity": identity,
                          "author": dispatch["analyst"], "dispatchHash": digest_json(dispatch),
                          "judgments": {"GQ-HIST": {"inputHash": receipt["inputHash"],
                             "outputHash": receipt["outputHash"], "judgment": judgment}}}
            freeze = {"identity": identity, "dependencies": {"GQ-HIST": ["history", "input"]},
                      "sources": {"history": {"pin": {}}, "input": {"pin": receipt["source"]}}}
            assembled = native.assemble_analyst(dispatch, freeze, submission)
            current = assembled["rows"]["GQ-HIST"]["current"]
            self.assertEqual(current["points"], 0)
            review = {"proposalHash": digest_json(current), "checks": {key: entry for key in CHECKS},
                      "disposition": "ACCEPTED_WITH_LIMITATIONS", "blockers": []}
            validate_judgment("GQ-HIST", current, review, {"history"}, matrix["GQ-HIST"],
                              exact["GQ-HIST"], [])
            submission["judgments"]["GQ-HIST"]["inputHash"] = "0" * 64
            with self.assertRaisesRegex(ValueError, "WR01_NATIVE_JUDGMENT_RESULT_BINDING"):
                native.assemble_analyst(dispatch, freeze, submission)

            assessment["direct"]["detailGap"] = "TECHNICAL_INPUT_MISSING"
            self.assertEqual(run()["status"], "NATIVE_UNQUALIFIED")

    def test_grouped_input_is_bound_to_distinct_enrolled_reviewer(self):
        from test_delegated_approval import DelegationFixture
        from tools.maintenance.common import digest_json
        from tools.scoring.vn30_delegation_operator import envelope

        fixture = type("CompoundNativeFixture", (DelegationFixture,), {})()
        fixture.addCleanup = self.addCleanup
        fixture.configure_delegation()
        freeze = {"identity": {"ticker": "VNM", "cutoff": "2026-10-30"}}
        packet = {"rubric": "VAL-MOS", "assessment": {"model": "controlled fixture"}}
        subject = {"contract": "vn30-native-compound-review-v1", "reviewer": "fixture Reviewer",
                   "analyst": "fixture Analyst", "identity": freeze["identity"], "rubric": packet["rubric"],
                   "assessmentHash": digest_json(packet["assessment"])}
        packet["review"] = envelope(subject, fixture.private_key)
        native.verify_compound(packet, freeze, "fixture Analyst", "fixture Reviewer",
                               fixture.key, sha256_file(fixture.key))
        with self.assertRaisesRegex(ValueError, "NATIVE_INDEPENDENT_KEY_REQUIRED"):
            native.verify_compound(packet, freeze, "fixture Analyst", "fixture Analyst",
                                   fixture.key, sha256_file(fixture.key))
        packet["assessment"] = {"model": "changed fixture"}
        with self.assertRaisesRegex(ValueError, "NATIVE_COMPOUND_REVIEW_BINDING"):
            native.verify_compound(packet, freeze, "fixture Analyst", "fixture Reviewer",
                                   fixture.key, sha256_file(fixture.key))

    def test_existing_wr01_historical_expiry_boundary(self):
        from tools.scoring.vn30_research_worker import applicability

        review = {"reviewedAt": "2026-10-30", "applicable": True, "materialInvalidation": False,
                  "basis": {"refs": ["prior"], "statement": "Controlled applicability finding"},
                  "expiresOn": "2026-10-31", "nextReviewTrigger": "Material event"}
        applicability(review, "2026-10-30", {"prior"}, True)
        with self.assertRaisesRegex(ValueError, "PROVISIONAL_EXPIRY_OR_TRIGGER_REQUIRED"):
            applicability(review | {"expiresOn": "2026-10-30"}, "2026-10-30", {"prior"}, True)

    def test_wr01_accepts_explicit_inclusive_legacy_deadline_without_extension(self):
        from tools.scoring.vn30_research_worker import applicability
        from tools.scoring.vn30_wr01_compatibility import check_method_date

        review = {"reviewedAt": "2026-11-30", "applicable": True, "materialInvalidation": False,
                  "basis": {"refs": ["verified-evidence"], "statement": "Exact retained comparison."},
                  "nextReviewTrigger": "Material change", "legacyValidThrough": "2026-11-30"}
        applicability(review, "2026-11-30", {"verified-evidence"}, True)
        with self.assertRaisesRegex(ValueError, "PROVISIONAL_EXPIRY_OR_TRIGGER_REQUIRED"):
            applicability({**review, "reviewedAt": "2026-12-01"}, "2026-12-01", {"verified-evidence"}, True)
        with self.assertRaisesRegex(ValueError, "PROVISIONAL_EXPIRY_SEMANTICS_CONFLICT"):
            applicability({**review, "expiresOn": "2026-12-02"}, "2026-11-30", {"verified-evidence"}, True)
        with self.assertRaisesRegex(ValueError, "WR01_PROSPECTIVE_METHOD_NOT_EFFECTIVE_AT_CUTOFF"):
            check_method_date({"effectiveDate": "2026-12-02"}, "2026-11-30")
        check_method_date({"effectiveDate": "2026-12-02"}, "2026-12-02")
