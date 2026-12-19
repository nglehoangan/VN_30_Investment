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

    def test_standing_research_binds_exact_run_and_review(self):
        from hashlib import sha256

        from tools.maintenance.common import digest_json
        from tools.scoring.vn30_delegation_operator import envelope
        from tools.scoring.vn30_research_readiness import Universe
        from tools.scoring.vn30_standing_research import CRITERIA, select_operation, verify_reviewer_submission

        universe = Universe("vn30-20260803-reviewed-20261115")
        member = universe.eligible("VNM", "2026-10-30")
        policy = {
            "securityId": member["securityId"], "through": "2026-11-15", "worker": "a" * 64,
            "methodologyPinsHash": "b" * 64, "sourcePolicies": ["c" * 64],
            "analyst": "fixture Analyst", "reviewer": "fixture Reviewer",
            "reviewerKeyHash": sha256(self.key.read_bytes()).hexdigest(),
        }
        scope = {"ticker": "VNM", "sector": "RETAIL", "universe": universe.pin,
                 "cutoff": "2026-10-30", "purpose": "RETROSPECTIVE_RESEARCH",
                 "environment": "ISOLATED_RESEARCH"}
        operation = "RESEARCH_EVALUATE_ISOLATED"
        parent = self.parent | {"contract": "vn30-standing-research-v2", "research": policy,
                                "scope": scope, "allowedOperations": [operation], "acceptanceCriteriaVersion": CRITERIA}
        self.store.issue(parent, self.private_key)
        binding = {key: scope[key] for key in ("ticker", "sector", "universe", "cutoff")}
        binding.update({key: policy[key] for key in (
            "securityId", "worker", "methodologyPinsHash", "analyst", "reviewer")})
        binding.update(methodology=parent["methodologyVersions"][0], sourcePolicyHash="c" * 64,
                       inputHash="d" * 64, freezeHash="e" * 64)
        options = dict(universe=universe, executor=parent["executor"], operation=operation)
        authority = select_operation(self.store, binding=binding, **options)
        with self.assertRaisesRegex(ValueError, "STANDING_CHECKPOINT_BINDING_MISMATCH"):
            select_operation(self.store, binding=binding | {"freezeHash": "f" * 64},
                             checkpoint=authority, **options)
        dispatch = {"identity": scope, "reviewer": policy["reviewer"], "analyst": policy["analyst"]}
        analyst = {"author": policy["analyst"]}
        review = {"contract": "vn30-wr01-review-v1", "identity": scope, "author": policy["reviewer"],
                  "dispatchHash": digest_json(dispatch), "analystHash": digest_json(analyst)}
        signed = envelope(review, self.private_key)
        self.assertEqual(verify_reviewer_submission(signed, self.key, authority, dispatch, analyst), review)
        with self.assertRaisesRegex(ValueError, "WR01_SIGNED_REVIEW_SCOPE"):
            verify_reviewer_submission(signed, self.key, authority, dispatch, {"author": "other"})
        self.store.revoke(parent["id"], self.private_key, "fixture")
        with self.assertRaisesRegex(ValueError, "STANDING_RESEARCH_AUTHORITY_UNAVAILABLE"):
            select_operation(self.store, binding=binding, **options)
