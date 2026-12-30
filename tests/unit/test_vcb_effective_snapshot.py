import json
from copy import deepcopy
from unittest import TestCase
from tools.scoring import vn30_current_snapshot_v2 as v2


class EffectiveSnapshot(TestCase):
    def test_accepted_projection(self):
        doc = v2.prepare()
        c = doc["coverage"]
        self.assertEqual((doc["researchEffectiveScore"], c["effective"]["weight"]), (42, 100))
        self.assertEqual((c["confirmedCurrent"]["count"], c["provisionalCurrent"]["count"],
                          c["provisional"]["count"]), (0, 21, 2))
        self.assertIsNone(doc["confirmedCurrentScore"])
        self.assertIsNone(doc["companyAssessmentScore"])
        self.assertFalse(doc["publicationAuthorized"])
        rows = {r["id"]: r for r in doc["rubrics"]}
        self.assertEqual(rows["RG-UNC"]["directCurrentPoints"], 0)
        for k in ("CA-DIL", "CA-PSV"):
            self.assertEqual(rows[k]["historicalOrigin"], "2026-03-27")
            self.assertIsNone(rows[k]["directCurrentPoints"])
            self.assertEqual(rows[k]["applicability"]["status"], "MATERIAL_REVIEW_PENDING")

    def test_reject_missing_review_expiry_invalidation_or_current_zero(self):
        row = next(r for r in v2.prepare()["rubrics"] if r["id"] == "CA-DIL")
        for change in ("missing", "expiry", "invalid", "zero", "drift"):
            h = deepcopy(row["effectiveLineage"])
            review = row["independentAnalysis"]
            if change == "missing":
                review = None
            elif change == "expiry":
                h["applicabilityReview"]["validUntil"] = "2026-11-29"
            elif change == "invalid":
                h["applicabilityReview"]["events"][0]["impact"] = "INVALIDATING"
            elif change == "zero":
                h["currentReassessmentPoints"] = 0
            else:
                h["underlyingAssessmentCutoff"] = "2025-12-31"
            with self.subTest(change=change), self.assertRaises(ValueError):
                v2._project(row["evidence"], h, review, "2026-11-30")

    def test_native_barrier(self):
        pin = dict(path="docs/maintenance/uto-v1/VCB_FR_PORTABLE.json",
                   sha256="7ce3f6b19e0512c8f48bef8fb99957ad8de7381b4e7efa928537b437f6c95e25")
        identity = json.loads((v2.ROOT / pin["path"]).read_bytes())["identity"]
        with self.assertRaisesRegex(ValueError, "FR_EXECUTION_INCOMPLETE:2026-03-27:BQ-EQ"):
            v2.bind_financial_execution(identity, pin)
