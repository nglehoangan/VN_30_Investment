import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

from test_delegated_approval import DelegationFixture
from tools.scoring.vn30_delegation_operator import OperatorStore
from tools.scoring.delegated_approval import resolve_delegated


class OperatorDelegationTests(DelegationFixture, unittest.TestCase):
    def setUp(self):
        self.configure_delegation()
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        directory = Path(folder.name)
        (directory / "owner-public.pem").write_bytes(self.key.read_bytes())
        self.store = OperatorStore(directory)

    def test_issue_verify_revoke_and_refuse_reissue(self):
        issued = self.store.issue(self.parent, self.private_key)
        self.assertEqual(issued["allowed"], ["REVERSIBLE_CLEANUP"])
        self.assertFalse(self.store.revoked(issued["id"], issued["sha256"]))
        revoked = self.store.revoke(issued["id"], self.private_key, "fixture revocation")
        self.assertEqual(revoked["status"], "REVOKED")
        self.assertEqual(revoked["allowed"], [])
        self.assertTrue(self.store.revoked(issued["id"], issued["sha256"]))
        with self.assertRaisesRegex(ValueError, "ALREADY_ISSUED"):
            self.store.issue(self.parent, self.private_key)

    def test_rejects_mutated_record_and_unauthorized_scope(self):
        with self.assertRaisesRegex(ValueError, "UNSUPPORTED_OR_CONFLICTING_OPERATION"):
            self.store.issue(self.parent | {"allowedOperations": ["TRADING"]}, self.private_key)
        issued = self.store.issue(self.parent, self.private_key)
        path = self.store.path(issued["id"], "delegation")
        path.write_text(path.read_text().replace("fixture-host", "forged-host"))
        with self.assertRaisesRegex(ValueError, "DELEGATION_HASH_MISMATCH"):
            self.store.load(issued["id"])

    def test_operator_commands_report_decisions(self):
        payload = self.store.directory / "unsigned.json"
        payload.write_text(json.dumps(self.parent))

        def command(*args):
            result = subprocess.run(
                [sys.executable, "-B", "-m", "tools.scoring.vn30_delegation_operator",
                 "--store", str(self.store.directory), *args], capture_output=True, text=True,
            )
            return result.returncode, json.loads(result.stdout)

        status, issued = command("issue", "--payload", str(payload), "--key", str(self.private_key))
        self.assertEqual((status, issued["status"]), (0, "ACTIVE"))
        self.assertEqual(len(command("list")[1]), 1)
        status, decision = command("verify", "--id", issued["id"], "--operation", "PUBLICATION")
        self.assertEqual(status, 1)
        self.assertFalse(decision["operationDecision"]["permitted"])
        self.assertEqual(command("revoke", "--id", issued["id"], "--key", str(self.private_key),
                                 "--reason", "test")[0], 0)
        self.assertEqual(command("verify", "--id", issued["id"])[0], 1)
        self.assertEqual(command("list"), (0, []))

    def test_revocation_after_validation_stops_protected_operation(self):
        issued = self.store.issue(self.parent, self.private_key)
        signed = self.store.load(issued["id"])
        request = self.subject | {"operation": "REVERSIBLE_CLEANUP", "methodology": "scoring-cleanup-v1",
                                  "subjectId": "fixture", "subjectHash": "a" * 64}

        def validation(_):
            self.store.revoke(issued["id"], self.private_key, "revoked after validation")
            return {"valid": True}

        with self.assertRaisesRegex(ValueError, "DELEGATION_REVOKED"):
            resolve_delegated(signed, public_key=self.store.key, executor="fixture-host", request=request,
                              criteria={"version": "scoring-cleanup-v1", "reviewerMode": "SCOPED_DELEGATED_AI",
                                        "requiredPriorReceipts": [], "checks": ["valid"]},
                              revocation_lookup=self.store.revoked, validate=validation, prior_receipts=lambda _: {},
                              attempted=lambda _: 0, consumed=lambda _: False)
