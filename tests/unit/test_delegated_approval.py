from contextlib import closing
from datetime import datetime, timedelta, timezone
from pathlib import Path
import subprocess
import tempfile
from types import SimpleNamespace
from unittest.mock import patch
import unittest
import sqlite3
import json

from tools.maintenance.common import canonical_json, digest_json
from tools.maintenance import delegated_scoring_cleanup as successor
from tools.maintenance.scoring_cleanup import plan, restore
from tools.scoring.delegated_approval import openssl_executable, resolve_delegated
from tools.scoring.vn30_delegation_operator import OperatorStore
from tools.scoring import vn30_company_assessment  # Installs the existing rollout module path.
from control import Rollout
import test_scoring_cleanup


class DelegationFixture:
    def configure_delegation(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.private_key = Path(folder.name) / "owner.pem"
        self.key = Path(folder.name) / "owner.pub"
        subprocess.run([openssl_executable(), "genrsa", "-out", str(self.private_key), "2048"],
                       capture_output=True, check=True)
        subprocess.run([openssl_executable(), "rsa", "-in", str(self.private_key), "-pubout",
                        "-out", str(self.key)], capture_output=True, check=True)
        now = datetime.now(timezone.utc)
        self.subject = dict(ticker="ACB", cutoff="2026-10-30", sector="BANK", environment="ISOLATED_FIXTURE",
                            purpose="CURRENT_FORMAL_VALUATION", universe={"version": "fixture"})
        self.parent = dict(contract="vn30-owner-delegation-v1", id="fixture-only",
                           ownerAuthorizationReference="isolated test key", executor="fixture-host",
                           scope=self.subject.copy(), allowedOperations=["REVERSIBLE_CLEANUP"],
                           forbiddenOperations=["PUBLICATION"], acceptanceCriteriaVersion="scoring-cleanup-v1",
                           methodologyVersions=["scoring-cleanup-v1"], revoked=False, maximumRetries=2,
                           materialChangePolicy="EXACT_SUBJECT_REVALIDATION_REQUIRED",
                           validFrom=(now - timedelta(hours=1)).isoformat(),
                           expiresAt=(now + timedelta(hours=1)).isoformat())

    def sign(self, parent):
        signature = subprocess.run(
            [openssl_executable(), "dgst", "-sha256", "-sign", str(self.private_key)],
            input=canonical_json(parent).encode(), capture_output=True, check=True,
        ).stdout.hex()
        return {"payload": parent, "sha256": digest_json(parent), "signature": signature}


class DelegationTests(DelegationFixture, unittest.TestCase):
    def setUp(self):
        self.configure_delegation()
        self.request = dict(self.subject, operation="REVERSIBLE_CLEANUP", methodology="scoring-cleanup-v1",
                            subjectId="fixture-plan", subjectHash="a" * 64)
        self.criteria = successor.CRITERIA

    def resolve(self, envelope, **overrides):
        arguments = dict(public_key=self.key, executor="fixture-host", request=self.request,
                         criteria=self.criteria, revocation_lookup=lambda *_: False,
                         validate=lambda _: dict.fromkeys(self.criteria["checks"], True),
                         prior_receipts=lambda _: {"websiteReadback": "b" * 64},
                         attempted=lambda _: 0, consumed=lambda _: False)
        return resolve_delegated(envelope, **(arguments | overrides))

    def test_exact_signed_scope_and_receipt(self):
        receipt = self.resolve(self.sign(self.parent))
        self.assertEqual(receipt["policyResult"], "APPROVED")
        self.assertEqual(receipt["request"], self.request)
        self.assertEqual(receipt["reviewerMode"], "SCOPED_DELEGATED_AI")

    def test_invalid_provenance_and_tampering(self):
        signed = self.sign(self.parent.copy())
        for envelope in (None, signed | {"signature": "ab"}, signed | {"sha256": "b" * 64},
                         signed | {"payload": self.parent | {"maximumRetries": 1}}):
            with self.subTest(envelope=envelope is None), self.assertRaises(ValueError):
                self.resolve(envelope)

    def test_scope_mismatch_and_denied_operations(self):
        signed = self.sign(self.parent)
        variations = {"ticker": "FPT", "cutoff": "2026-11-13", "sector": "TECHNOLOGY",
                      "universe": {"version": "other"}, "purpose": "RESEARCH", "environment": "LIVE",
                      "methodology": "unapproved", "subjectHash": "invalid"}
        for field, value in variations.items():
            with self.subTest(field=field), self.assertRaises(ValueError):
                self.resolve(signed, request=self.request | {field: value})
        for operation in ("PUBLICATION", "PERMANENT_CLEANUP", "M1_ACTIVATION", "ACTIONABILITY_ACTIVATION"):
            with self.subTest(operation=operation), self.assertRaises(ValueError):
                self.resolve(signed, request=self.request | {"operation": operation})
        with self.assertRaisesRegex(ValueError, "AUTHORITY_EXPANSION"):
            self.resolve(self.sign(self.parent | {"allowedOperations": ["REVERSIBLE_CLEANUP", "PUBLICATION"]}))

    def test_runtime_checks_stop_expiry_revocation_and_duplicate(self):
        signed = self.sign(self.parent)
        cases = ({"revocation_lookup": lambda *_: True}, {"revocation_lookup": lambda *_: None},
                 {"prior_receipts": lambda _: {}}, {"consumed": lambda _: True}, {"attempted": lambda _: 3},
                 {"executor": "different-host"}, {"validate": lambda _: {}},
                 {"criteria": self.criteria | {"reviewerMode": "INDEPENDENT_HUMAN"}})
        for case in cases:
            with self.subTest(check=list(case)), self.assertRaises(ValueError):
                self.resolve(signed, **case)
        expired = self.parent | {"expiresAt": (datetime.now(timezone.utc) - timedelta(minutes=10)).isoformat()}
        with self.assertRaisesRegex(ValueError, "DELEGATION_INACTIVE"):
            self.resolve(self.sign(expired))


class DelegatedCleanupTests(DelegationFixture, unittest.TestCase):
    def setUp(self):
        # Reuse the existing isolated legacy publication and cleanup fixture.
        self.fixture = test_scoring_cleanup.ScoringCleanupTests("test_revocation_blocks_even_with_receipt")
        self.fixture.setUp()
        self.addCleanup(self.fixture.doCleanups)
        self.configure_delegation()

    def test_server_gate_applies_and_rolls_back_exact_fixture_plan(self):
        fixture = self.fixture
        with closing(sqlite3.connect(fixture.db)) as db, db:
            raw = db.execute("SELECT body FROM current_score_artifact").fetchone()[0]
            bundle = json.loads(raw)
            bundle["card"].update(securityId="fixture-security", input={"normalization": {"sector": "BANK"},
                                      "reference": {"data": {"version": "fixture"}}})
            bundle["authorization"]["purpose"] = self.subject["purpose"]
            pub = json.loads(db.execute("SELECT body FROM analytical_artifact").fetchone()[0])
            pub["scorecardHash"] = digest_json(bundle["card"])
            db.execute("UPDATE current_score_artifact SET body=?, body_hash=?",
                       (canonical_json(bundle), digest_json(bundle)))
            db.execute("UPDATE analytical_artifact SET body=?, body_hash=?",
                       (canonical_json(pub), digest_json(pub)))
        readback = json.loads(fixture.receipt.read_text())
        readback["publicationHash"] = digest_json(pub)
        fixture.receipt.write_text(canonical_json(readback))
        fixture.request["websiteReadback"] = fixture.readback | {"sha256": digest_json(readback)}
        report = plan(fixture.root, "ACB", fixture.request, fixture.db)
        plan_hash = digest_json(report)
        universe = SimpleNamespace(pin=self.subject["universe"], sectors=["BANK"],
                                   eligible=lambda *_: {"securityId": "fixture-security"})
        rollout = Rollout(fixture.root.parent / "operator-store", universe)
        options = dict(rollout=rollout, scope=self.subject, inventory=fixture.request, database=fixture.db,
                       archive=fixture.archive, envelope=self.sign(self.parent), public_key=self.key,
                       executor="fixture-host", environment="ISOLATED_FIXTURE", revocation_lookup=lambda *_: False,
                       expected_plan_hash=plan_hash)
        with patch.object(successor.cleanup, "ROOT", fixture.root):
            with self.assertRaisesRegex(ValueError, "ACCEPTANCE_CHECK_FAILED"):
                successor.apply_delegated(**(options | {"expected_plan_hash": "0" * 64}))
            operator_directory = fixture.root.parent / "owner-store"
            operator_directory.mkdir(mode=0o700)
            (operator_directory / "owner-public.pem").write_bytes(self.key.read_bytes())
            operator = OperatorStore(operator_directory)
            operator.issue(self.parent, self.private_key)
            host_options = {key: value for key, value in options.items()
                            if key not in ("envelope", "public_key", "revocation_lookup")}
            receipt = successor.apply_registered(
                operator_store=operator, delegation_id=None, auto=True, **host_options,
            )
            self.assertEqual(receipt["executionOutcome"], "APPLIED")
            self.assertEqual(receipt["delegationResolution"]["reason"], "UNIQUE_LEAST_PRIVILEGE_MATCH")
            self.assertFalse(fixture.scratch.exists())
            restore(fixture.root, fixture.archive, report)
            with self.assertRaisesRegex(ValueError, "OPERATION_CONSUMED"):
                successor.apply_delegated(**options)
        self.assertTrue(fixture.scratch.is_file())
        self.assertTrue(fixture.approval.is_file())
