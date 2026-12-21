from contextlib import redirect_stdout
from datetime import timedelta
from io import StringIO
import json
from pathlib import Path
from tempfile import TemporaryDirectory
from types import SimpleNamespace
from unittest import TestCase
from unittest.mock import patch

from test_delegated_approval import DelegationFixture
from tools.scoring import vn30_lifecycle
from tools.scoring.delegated_approval import ISOLATED_COMPANY_OPERATIONS, instant, resolve_delegated
from tools.scoring.vn30_delegation_discovery import discover
from tools.scoring.vn30_delegation_operator import OperatorStore


class AutoDelegationTests(DelegationFixture, TestCase):
    def setUp(self):
        self.configure_delegation()
        folder = TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        directory = Path(folder.name)
        (directory / "owner-public.pem").write_bytes(self.key.read_bytes())
        self.operator = OperatorStore(directory)
        self.universe = SimpleNamespace(pin=self.subject["universe"],
                                        eligible=lambda *_: {"securityId": "qualified-security"})
        self.arguments = dict(universe=self.universe, security_id="qualified-security",
                              scope=self.subject, executor=self.parent["executor"],
                              operations=ISOLATED_COMPANY_OPERATIONS, methodology="company-v1",
                              criteria="release-v1")
        self.parent.update(allowedOperations=sorted(ISOLATED_COMPANY_OPERATIONS),
                           methodologyVersions=["company-v1"], acceptanceCriteriaVersion="release-v1")

    def issue(self, name, **changes):
        return self.operator.issue(self.parent | {"id": name} | changes, self.private_key)

    def discover(self, **changes):
        return discover(self.operator, **(self.arguments | changes))

    def test_single_match_least_privilege_and_equivalent_grants(self):
        first = self.issue("first", maximumRetries=0)
        self.assertEqual(self.discover()["delegationHash"], first["sha256"])
        self.issue("broader")
        self.assertEqual(self.discover()["delegationId"], "first")
        self.issue("equivalent", maximumRetries=0)
        result = self.discover()
        self.assertEqual((result["status"], result["candidateIds"]), ("AMBIGUOUS", ["equivalent", "first"]))

    def test_provider_switch_does_not_inherit_signed_executor(self):
        self.issue("research", executor="Codex")
        self.assertEqual(self.discover(executor="Codex")["delegationId"], "research")
        result = self.discover(executor="GitHub Copilot")
        self.assertEqual(result["status"], "NO_MATCH")
        self.assertEqual(result["rejected"], {"research": "EXECUTOR_MISMATCH"})

    def test_rejected_records_and_no_match(self):
        self.assertEqual(self.discover()["status"], "NO_MATCH")
        start = instant(self.parent["validFrom"])
        self.issue("expired", expiresAt=(start + timedelta(minutes=1)).isoformat())
        self.issue("revoked")
        self.operator.revoke("revoked", self.private_key, "fixture")
        for key, value in {"ticker": "MBB", "cutoff": "2026-11-30", "universe": {"version": "other"},
                           "sector": "OTHER", "purpose": "OTHER"}.items():
            self.issue(key, scope=self.subject | {key: value})
        self.issue("executor", executor="other")
        self.issue("insufficient", allowedOperations=[sorted(ISOLATED_COMPANY_OPERATIONS)[0]])
        self.issue("methodology", methodologyVersions=["other"])
        self.issue("criteria", acceptanceCriteriaVersion="other")
        for name, field, value in (("signature", "signature", "00"), ("hash", "sha256", "0" * 64)):
            self.issue(name)
            path = self.operator.path(name, "delegation")
            path.write_text(json.dumps(json.loads(path.read_text()) | {field: value}))
        result = self.discover()
        self.assertEqual(result["status"], "NO_MATCH")
        self.assertEqual(result["rejected"], {
            "expired": "EXPIRED", "revoked": "REVOKED", "ticker": "SCOPE_MISMATCH_ticker",
            "cutoff": "SCOPE_MISMATCH_cutoff", "universe": "SCOPE_MISMATCH_universe",
            "sector": "SCOPE_MISMATCH_sector", "purpose": "SCOPE_MISMATCH_purpose",
            "executor": "EXECUTOR_MISMATCH", "insufficient": "INSUFFICIENT_OPERATION_SCOPE",
            "methodology": "METHODOLOGY_NOT_DELEGATED", "criteria": "CRITERIA_NOT_DELEGATED",
            "signature": "INVALID_OWNER_PROVENANCE", "hash": "DELEGATION_HASH_MISMATCH",
        })

    def test_fixture_grant_cannot_match_production_or_another_security(self):
        self.issue("isolated")
        result = self.discover(scope=self.subject | {"environment": "PRODUCTION"})
        self.assertEqual(result["rejected"], {"isolated": "SCOPE_MISMATCH_environment"})
        with self.assertRaisesRegex(ValueError, "SECURITY_OR_UNIVERSE"):
            self.discover(security_id="wrong-security")

    def test_resume_and_revocation_between_discovery_and_gate(self):
        self.issue("selected")
        selected = self.discover()
        self.issue("alternate", maximumRetries=0)
        checkpoint = {key: selected[key] for key in ("delegationId", "delegationHash")}
        self.assertEqual(self.discover(checkpoint=checkpoint)["reason"], "EXACT_CHECKPOINT")
        signed = self.operator.load("selected")
        self.operator.revoke("selected", self.private_key, "between selection and execution")
        self.assertEqual(self.discover(checkpoint=checkpoint)["status"], "CHECKPOINT_AUTHORITY_UNAVAILABLE")
        with self.assertRaisesRegex(ValueError, "DELEGATION_REVOKED"):
            resolve_delegated(
                signed, public_key=self.operator.key, executor=self.arguments["executor"],
                request=self.subject | {"operation": sorted(ISOLATED_COMPANY_OPERATIONS)[0]},
                criteria={}, revocation_lookup=self.operator.revoked, validate=lambda _: {},
                prior_receipts=lambda _: {}, attempted=lambda _: 0, consumed=lambda _: False,
            )

    def test_mbb_status_and_cli_modes(self):
        def invoke(mode, environment):
            stdout = StringIO()
            with patch.dict("os.environ", environment, clear=True), redirect_stdout(stdout):
                code = vn30_lifecycle.main(("--ticker", "MBB", "--cutoff", "2026-11-30",
                                            "--mode", "status", "--delegation", mode))
            return code, json.loads(stdout.getvalue())

        for environment, expected in (({}, "OPERATOR_STORE_NOT_CONFIGURED"),
                                      ({"VN30_OPERATOR_STORE": str(self.operator.directory / "absent")},
                                       "OPERATOR_STORE_UNAVAILABLE")):
            code, report = invoke("auto", environment)
            self.assertEqual((code, report["status"]), (0, "READ_ONLY"))
            self.assertEqual(report["delegationResolution"]["status"], expected)
        code, report = invoke("none", {"VN30_OPERATOR_STORE": "/unavailable"})
        self.assertEqual((code, report["delegationId"]), (0, None))
        self.assertNotIn("delegationResolution", report)
        self.assertEqual(invoke("explicit-fixture", {})[1]["reason"],
                         "REPLAY_AND_STATUS_REQUIRE_READ_ONLY_REPORT_SCOPE")
