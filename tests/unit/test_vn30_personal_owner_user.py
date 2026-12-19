"""Fixture signatures exercise the actual CryptoKit verifier without granting authority."""
from datetime import timedelta
from pathlib import Path
import os
import subprocess
import sys
from tempfile import TemporaryDirectory
from unittest import TestCase, skipUnless
from unittest.mock import patch

from tools.scoring import vn30_personal_owner_user as owner


@skipUnless(sys.platform == "darwin", "macOS CryptoKit verifier")
class UserApproval(TestCase):
    def test_signature_scope_tampering_expiry_and_revocation(self):
        with TemporaryDirectory() as temp, patch.object(owner, "machine", return_value="fixture-host"):
            store = Path(temp).resolve()
            key = store / "fixture.pem"
            subprocess.run(["/usr/bin/openssl", "ecparam", "-name", "prime256v1", "-genkey", "-noout",
                            "-out", str(key)], check=True)
            der = subprocess.check_output(["/usr/bin/openssl", "ec", "-in", str(key), "-pubout",
                                           "-outform", "DER"], stderr=subprocess.DEVNULL)
            public = der[-65:]
            fingerprint = owner.digest(public)
            owner.save(store / "public-key", public)
            path = store / "subject.json"
            bridge = owner.BRIDGE.relative_to(owner.ROOT).as_posix()
            subject = {"contract": owner.SUBJECT, "repository": str(owner.ROOT),
                       "machine": "fixture-host", "ownerUid": os.getuid(),
                       "expiresAt": (owner.now() + timedelta(hours=1)).isoformat(),
                       "operations": ["ATTEST_CIO_REVIEW"], "historicalPitEligible": False,
                       "investmentActionability": False,
                       "executablePins": [{"path": bridge, "sha256": owner.digest(owner.BRIDGE.read_bytes())}]}
            approval_id = "a" * 32
            record_path = store / f"{approval_id}.json"

            def write_record(target, payload):
                signature = subprocess.check_output(["/usr/bin/openssl", "dgst", "-sha256", "-sign", str(key)],
                                                    input=owner.canonical(payload)).hex()
                if target.exists():
                    target.unlink()
                owner.save(target, owner.canonical({"payload": payload, "signature": signature}))

            def issue_fixture():
                raw = owner.canonical(subject)
                path.write_bytes(raw)
                payload = {"contract": owner.CONTRACT, "approvalId": approval_id,
                           "approvedAt": owner.now().isoformat(), "subjectSha256": owner.digest(raw),
                           "subject": subject, "publicKeySha256": fingerprint}
                write_record(record_path, payload)
                return payload

            def load(operation="ATTEST_CIO_REVIEW"):
                return owner.load_approval(store, approval_id, path, operation, fingerprint)

            payload = issue_fixture()
            self.assertEqual(load(), payload)
            with self.assertRaisesRegex(ValueError, "USER_OWNER_OPERATION_OUT_OF_SCOPE"):
                load("PUBLISH_COMPANY_ASSESSMENT")
            path.write_bytes(b"{}")
            with self.assertRaisesRegex(ValueError, "USER_OWNER_SUBJECT_CHANGED"):
                load()
            issue_fixture()
            with patch.object(owner, "now", return_value=owner.now() + timedelta(days=1)):
                with self.assertRaisesRegex(ValueError, "USER_OWNER_SUBJECT_SCOPE"):
                    load()
            subject["executablePins"][0]["sha256"] = "0" * 64
            issue_fixture()
            with self.assertRaises(ValueError):
                load()
            subject["executablePins"][0]["sha256"] = owner.digest(owner.BRIDGE.read_bytes())
            payload = issue_fixture()
            write_record(store / f"{approval_id}.revoked.json", {
                "contract": owner.CONTRACT + "/revocation", "approvalId": approval_id,
                "subjectSha256": payload["subjectSha256"], "revokedAt": owner.now().isoformat(),
            })
            with self.assertRaisesRegex(ValueError, "USER_OWNER_REVOKED"):
                load()
