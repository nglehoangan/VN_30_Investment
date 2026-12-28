"""Run the scoped close graph with retained evidence and no economic worker."""
from contextlib import redirect_stdout
from io import StringIO
import json
import os
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch

from tools.scoring import vn30_lifecycle, vn30_sg01_release as release
from tools.scoring.vn30_delegation_operator import fixture_key, envelope
from tools.maintenance.common import sha256_file
from control import ROOT


class ReleaseTests(unittest.TestCase):
    def goal(self, folder):
        args = ["--mode", "goal", "--ticker", "VCB", "--cutoff", "2026-11-30",
                "--universe-version", release.SCOPE[-1], "--target-stage", "close",
                "--delegation", "auto", "--store", str(folder / "goal")]
        output = StringIO()
        with (redirect_stdout(output), patch("tools.scoring.vn30_goal.published_snapshot", return_value=None),
              patch("tools.scoring.vn30_issuer_preparation.issuer_inventory", return_value={}),
              patch("tools.scoring.vn30_goal.exact_grant", return_value={
                  "status": "BLOCKED", "code": "EXACT_WR01_GRANT_REQUIRED", "matchingGrants": 0}),
              patch("tools.scoring.vn30_goal.research.run") as worker):
            self.assertEqual(vn30_lifecycle.main(args), 1)
            worker.assert_not_called()
        return json.loads(output.getvalue())

    def test_preflight_registration_and_revocation(self):
        with TemporaryDirectory() as temp, patch.dict(os.environ, {"VN30_DELEGATION_EXECUTOR": ""}):
            base = Path(temp).resolve()
            store = base / "operator"
            store.mkdir(mode=0o700)
            keys = {r: fixture_key(base / "keys", r, store / (r+"-public.pem"), enroll=True)
                    for r in ("owner", "reviewer")}
            os.environ["VN30_OPERATOR_STORE"] = str(store)
            with patch.object(release, "REVIEWER", sha256_file(store/"reviewer-public.pem")):
                pending = self.goal(base)
                gate = pending["blockers"]["normalize"]
                self.assertEqual(gate["code"], "SG01_RELEASE_REGISTRATION_REQUIRED")
                self.assertIn("normalize", pending["waiting"]["assess"])
                self.assertEqual(len(gate["historicalDrift"]), 4)
                subject = gate["release"]["subject"]
                self.assertFalse(subject["executionAuthorized"])
                self.assertEqual(len(subject["replacements"]), 4)
                catalog = ROOT / subject["catalog"]["path"]
                before = catalog.read_bytes()
                record = {"payload": subject, **{r+"Signature": envelope(subject, k)["signature"]
                                                 for r,k in keys.items()}}
                path = store / subject["operatorRecord"]
                path.write_text(json.dumps(record))
                result = self.goal(base)
                self.assertIn("normalize", result["completedStages"], str(result["blockers"])[:400])
                # Registration clears normalization only. The annual-first chain
                # still requires the trusted FR receipt before incremental work.
                waiting = result["waiting"]
                self.assertEqual(waiting["assess"], ["incremental_assessment", "execution_authority"])
                self.assertIn("annual_baseline", waiting["incremental_assessment"])
                self.assertEqual(waiting["annual_baseline"], ["execution_authority", "financial_execution"])
                self.assertEqual(waiting["financial_execution"], ["execution_authority"])
                self.assertEqual(before, catalog.read_bytes())
                path.write_text(json.dumps({**record, "reviewerSignature": record["ownerSignature"]}))
                with self.assertRaises(ValueError):
                    release.registered(subject)
                path.write_text(json.dumps(record))
                with self.assertRaisesRegex(ValueError, "SUBJECT_CHANGED"):
                    release.registered({**subject, "executionAuthorized": True})
                (store/(release.RECORD+".revoked.json")).touch()
                self.assertFalse(release.registered(subject))
                again = self.goal(base)
                self.assertEqual(again["blockers"]["normalize"]["code"], "SG01_RELEASE_REGISTRATION_REQUIRED")
                self.assertGreaterEqual(len(list((base / "goal/goals").glob("*/r-*.json"))), 4)
                with self.assertRaisesRegex(ValueError, "RELEASE_SCOPE"):
                    release.candidate({**pending["goalIdentity"], "cutoff": "2026-11-29"})
                self.assertFalse(release.applies({**pending["goalIdentity"], "ticker": "MBB"}))
