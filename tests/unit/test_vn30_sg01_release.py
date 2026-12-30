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
    def test_preflight_registration_and_revocation(self):
        with TemporaryDirectory() as temp, patch.dict(os.environ, {"VN30_DELEGATION_EXECUTOR": ""}):
            base = Path(temp).resolve()
            store = base / "operator"
            store.mkdir(mode=0o700)
            keys = {r: fixture_key(base / "keys", r, store / (r+"-public.pem"), enroll=True)
                    for r in ("owner", "reviewer")}
            os.environ["VN30_OPERATOR_STORE"] = str(store)
            with patch.object(release, "REVIEWER", sha256_file(store/"reviewer-public.pem")):
                from control import Universe
                ticker, cutoff, sector, security, version = release.SCOPE
                identity = dict(ticker=ticker, cutoff=cutoff, sector=sector, securityId=security,
                                universe=Universe(version).pin, exchange="HOSE")
                subject = release.candidate(identity)
                self.assertFalse(release.registered(subject))
                self.assertFalse(subject["executionAuthorized"])
                self.assertEqual(len(subject["replacements"]), 4)
                catalog = ROOT / subject["catalog"]["path"]
                before = catalog.read_bytes()
                record = {"payload": subject, **{r+"Signature": envelope(subject, k)["signature"]
                                                 for r,k in keys.items()}}
                path = store / subject["operatorRecord"]
                path.write_text(json.dumps(record))
                self.assertTrue(release.registered(subject))
                self.assertEqual(before, catalog.read_bytes())
                path.write_text(json.dumps({**record, "reviewerSignature": record["ownerSignature"]}))
                with self.assertRaises(ValueError):
                    release.registered(subject)
                path.write_text(json.dumps(record))
                with self.assertRaisesRegex(ValueError, "SUBJECT_CHANGED"):
                    release.registered({**subject, "executionAuthorized": True})
                (store/(release.RECORD+".revoked.json")).touch()
                self.assertFalse(release.registered(subject))
                with self.assertRaisesRegex(ValueError, "RELEASE_SCOPE"):
                    release.candidate({**identity, "cutoff": "2026-11-29"})
                self.assertFalse(release.applies({**identity, "ticker": "MBB"}))
