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


class RuntimePreflightTests(unittest.TestCase):
    def run_cli(self, *args):
        import subprocess
        return subprocess.run([sys.executable, '-B', str(ROOT / 'skills/vn30-rollout-orchestrator/scripts/runtime.py'),
                               'execute-runtime', *args], cwd=ROOT, capture_output=True, text=True, timeout=20)

    def test_registered_pilot_never_dispatches(self):
        rows = json.loads((ROOT / 'config/vn30-agent-registry.json').read_text())['phaseF']['functions']
        self.assertEqual(len(rows), 6)
        for row in rows:
            with self.subTest(function=row['function']):
                run = self.run_cli('--function', row['function'], '--ticker', 'ACB', '--cutoff', '2026-11-30')
                self.assertEqual(run.returncode, 1)
                report = json.loads(run.stderr)
                self.assertEqual(report['status'], row['runtimeAuthorizationStatus'])
                self.assertEqual(report['requiredArtifacts'], row['inputArtifacts'])
                self.assertEqual(report['reason'], 'READ_ONLY_SNAPSHOT_NO_DISPATCH')
                self.assertFalse(report['formalScoringAuthorized'])
                self.assertFalse(report['runtimeDispatchEnabled'])
                self.assertEqual(report['workersInvoked'], 0)

    def test_no_pilot_fallback(self):
        for symbol, cutoff in [('MBB', '2026-11-30'), ('ACB', '2026-12-01'), ('ALL', '2026-11-30')]:
            run = self.run_cli('--function', 'ranking', '--ticker', symbol, '--cutoff', cutoff)
            self.assertEqual(run.returncode, 1)
            report = json.loads(run.stderr)
            self.assertNotIn('closureSha256', report)
            self.assertEqual(report['status'], 'BLOCKED_BY_DATA')
            self.assertEqual(report['workersInvoked'], 0)

    def test_no_mixed_or_repeated_scope(self):
        for extra in [('--fixture',), ('--ticker', 'ACB'), ('--cutoff', '2026-11-30'), ('--scenario', 'retry')]:
            run = self.run_cli('--function', 'decision', '--ticker', 'ACB', '--cutoff', '2026-11-30', *extra)
            self.assertEqual(run.returncode, 2)
            self.assertIn('REQUIRE_ONE_TICKER', run.stderr)
