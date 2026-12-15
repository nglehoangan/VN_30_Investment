"""Exercise the real successor and CryptoKit verifier in a disposable user store."""
import json
import os
from pathlib import Path
import subprocess
import sys
from tempfile import TemporaryDirectory
from unittest import TestCase, skipUnless

from tools.maintenance.common import digest_json
from tools.scoring import vn30_personal_owner_user as owner
from tools.scoring import vn30_user_snapshot_successor as successor
from tools.scoring.wp5_bank_host import ROOT


@skipUnless(sys.platform == "darwin", "macOS CryptoKit verifier")
class SnapshotSuccessor(TestCase):
    def test_real_signature_receipt_resume_and_corruption(self):
        path = ROOT / ("outputs/vn30-rollout/acceptance/mbb-2026-11-30/"
                       "WP5_HISTORICAL_NORMALIZED_CANDIDATE/MBB_CURRENT_SNAPSHOT_RESUME.json")
        candidate = json.loads(path.read_text())["currentSnapshotCandidate"]
        self.assertEqual(digest_json(candidate), "6328a9d939d15b30f47c999ba40de3a9e5ac574261185b5318b00e239e67c500")
        with TemporaryDirectory() as directory:
            store = Path(directory).resolve()
            key = store / "fixture.pem"
            subprocess.run(["/usr/bin/openssl", "ecparam", "-name", "prime256v1", "-genkey", "-noout",
                            "-out", str(key)], check=True)
            der = subprocess.check_output(["/usr/bin/openssl", "ec", "-in", str(key), "-pubout",
                                           "-outform", "DER"], stderr=subprocess.DEVNULL)
            public = der[-65:]
            fingerprint = owner.digest(public)
            owner.save(store / "public-key", public)
            executable = Path(successor.__file__)
            executable_pin = {"path": str(executable.relative_to(ROOT)),
                              "sha256": owner.digest(executable.read_bytes())}
            registration = {"profile": successor.PROFILE, "identity": candidate["identity"],
                            "candidateSha256": digest_json(candidate), "destination": candidate["destination"],
                            "successorExecutable": executable_pin, "credentialPublicKeySha256": fingerprint}
            approval_id = "b" * 32
            approval_path = store / f"{approval_id}.json"
            subject_path = store / "subject.json"
            subject = {"contract": owner.SUBJECT, "ownerUid": os.getuid(), "repository": str(ROOT),
                       "machine": owner.machine(), "expiresAt": "2099-12-31T23:59:59+07:00",
                       "executablePins": [executable_pin], "investmentActionability": False,
                       "historicalPitEligible": False, "operations": sorted(successor.REQUIRED_OPERATIONS),
                       "scope": {key: registration[key] for key in
                                 ("profile", "identity", "candidateSha256", "destination", "credentialPublicKeySha256")}}
            subject["scope"].update(reviewSha256=candidate["reviewSha256"],
                                    reviewAttestation="OWNER_ATTESTED_CIO_REVIEW")
            def write_approval():
                raw = owner.canonical(subject)
                subject_path.write_bytes(raw)
                body = {"contract": owner.CONTRACT, "approvalId": approval_id,
                        "publicKeySha256": fingerprint, "subject": subject,
                        "subjectSha256": owner.digest(raw), "approvedAt": owner.now().isoformat()}
                signature = subprocess.check_output(
                    ["/usr/bin/openssl", "dgst", "-sha256", "-sign", str(key)],
                    input=owner.canonical(body)).hex()
                if approval_path.exists():
                    approval_path.unlink()
                owner.save(approval_path, owner.canonical({"payload": body, "signature": signature}))

            def run():
                return successor.run(registration, subject_path, approval_id, candidate, store=store)

            write_approval()
            first = run()
            self.assertEqual(first, run())
            company = first["companyPrepare"]
            self.assertEqual(sum(r["effectivePoints"] for r in company["candidate"]["rubrics"]), 41)
            self.assertEqual(company["ratedWeight"], 100)
            self.assertFalse(first["publicationAuthorized"])
            receipt = store / "snapshot-receipts" / f"{approval_id}.json"
            receipt.write_text("{}")
            with self.assertRaisesRegex(ValueError, "SNAPSHOT_SUCCESSOR_RECEIPT_DRIFT"):
                run()
            subject["operations"] = ["ACTIVATE_PERSONAL_OWNER_USER"]
            write_approval()
            with self.assertRaisesRegex(ValueError, "USER_OWNER_OPERATION_OUT_OF_SCOPE"):
                run()
