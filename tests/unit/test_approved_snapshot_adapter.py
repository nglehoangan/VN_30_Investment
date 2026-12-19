import hashlib
import json
from pathlib import Path
import sys
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "skills/vn30-rollout-orchestrator/scripts"))
from approved_snapshot_adapter import ApprovedSnapshotAdapter


class ApprovedSnapshotAdapterTests(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.root = Path(temp.name)
        self.body = {"snapshotRunId": "run-1", "scorecard": "retained"}
        canonical = json.dumps(self.body, ensure_ascii=False, sort_keys=True, separators=(",", ":"))
        self.body_hash = hashlib.sha256(canonical.encode("utf-8")).hexdigest()
        self.artifact_id = "art-" + "a" * 64
        self.record = {
            "artifactId": self.artifact_id,
            "bodyHash": self.body_hash,
            "ticker": "ACB",
            "cutoff": "2026-11-30",
            "universeVersion": "vn30-20260803-lifecycle-20261130",
            "methodologyId": "bank-method-v1",
            "sector": "BANK",
            "approvalStatus": "APPROVED",
            "authorityScope": {
                "purpose": "FORMAL",
                "ticker": "ACB",
                "cutoff": "2026-11-30",
                "universeVersion": "vn30-20260803-lifecycle-20261130",
                "methodologyId": "bank-method-v1",
            },
            "sourceLineage": {"sources": [{"path": "retained/source.json", "sha256": "b" * 64}]},
            "body": self.body,
        }
        (self.root / (self.artifact_id + ".json")).write_text(json.dumps(self.record), encoding="utf-8")
        self.adapter = ApprovedSnapshotAdapter(self.root)

    def read(self):
        return self.adapter.read(
            self.artifact_id,
            ticker="ACB",
            cutoff="2026-11-30",
            universe_version="vn30-20260803-lifecycle-20261130",
            methodology_id="bank-method-v1",
            sector="BANK",
        )

    def test_approved_binding(self):
        self.assertEqual(self.read()["artifactId"], self.artifact_id)

    def test_body_hash_mismatch(self):
        self.record["bodyHash"] = "c" * 64
        (self.root / (self.artifact_id + ".json")).write_text(json.dumps(self.record), encoding="utf-8")
        with self.assertRaisesRegex(ValueError, "APPROVED_ARTIFACT_BODY_HASH_MISMATCH"):
            self.read()

    def test_cross_ticker_rejected(self):
        with self.assertRaisesRegex(ValueError, "APPROVED_ARTIFACT_TICKER_MISMATCH"):
            self.adapter.read(
                self.artifact_id, ticker="VNM", cutoff="2026-11-30",
                universe_version="vn30-20260803-lifecycle-20261130",
                methodology_id="bank-method-v1", sector="BANK",
            )

    def test_unapproved_rejected(self):
        self.record["approvalStatus"] = "PROVISIONAL"
        (self.root / (self.artifact_id + ".json")).write_text(json.dumps(self.record), encoding="utf-8")
        with self.assertRaisesRegex(ValueError, "APPROVED_ARTIFACT_NOT_APPROVED"):
            self.read()

    def test_authority_scope_rejected(self):
        self.record["authorityScope"]["ticker"] = "VNM"
        (self.root / (self.artifact_id + ".json")).write_text(json.dumps(self.record), encoding="utf-8")
        with self.assertRaisesRegex(ValueError, "APPROVED_ARTIFACT_AUTHORITY_SCOPE_MISMATCH"):
            self.read()

    def test_retained_acb_bundle_readonly_verification(self):
        adapter = ApprovedSnapshotAdapter(ROOT)
        binding = adapter.read_retained_acb_bundle()
        self.assertEqual(binding["scope"]["ticker"], "ACB")
        self.assertEqual(binding["scope"]["cutoff"], "2026-11-30")
        self.assertFalse(binding["formalScoringAuthorized"])
        self.assertEqual(binding["rankingEligibility"], "INELIGIBLE")
        self.assertEqual(binding["investmentActionability"], "BLOCKED")
        self.assertFalse(binding["runtimeDispatch"])
