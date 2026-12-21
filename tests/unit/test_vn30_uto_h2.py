import copy
from hashlib import sha256
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch

from tools.maintenance.common import canonical_json, digest_json, sha256_file
from tools.scoring import vn30_uto as legacy
from tools.scoring import vn30_uto_h2 as h2


class FixtureHost:
    def __init__(self):
        self.device = {"platform": "darwin", "machine": "a" * 64, "accountHash": "b" * 64}
        self.record = None
        self.sources = {}
        self.evidence = set()
        self.anchor = None
        self.calls = 0

    def identity(self):
        return self.device

    def executor(self):
        return "fixture-executor"

    def verify_owner(self, approval_id):
        self.calls += 1
        if self.record is None:
            raise ValueError("FIXTURE_OWNER_UNVERIFIED")
        return copy.deepcopy(self.record)

    def read_review(self, source):
        if source not in self.sources:
            raise ValueError("FIXTURE_REVIEW_SOURCE_UNKNOWN")
        return self.sources[source]

    def verify_review_evidence(self, digest):
        return digest in self.evidence

    def checkpoint_anchor(self, approval_id, request_hash):
        return self.anchor


class HybridIsolatedTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.universe, cls.identity = legacy.identity("VCB", "2026-11-30", legacy.sg01.SCOPE[-1])
        cls.subject = legacy.read(legacy.ROOT / "docs/maintenance/VCB_SG01_PREFLIGHT_20261130.json")
        cls.binding = legacy.read(legacy.ROOT / "docs/maintenance/uto-v1/PILOT.json")["intake"]
        cls.intake = legacy.read(legacy.ROOT / "docs/maintenance/uto-v1/wr01-VCB-2026-11-30.subject.json")

    def setUp(self):
        self.host = FixtureHost()
        self.subject = copy.deepcopy(self.subject)
        self.request = {
            "contract": h2.CONTRACT,
            "environment": "ISOLATED_FIXTURE",
            "operation": "REGISTER_EXACT_RESEARCH_PREFLIGHT_PINS",
            "host": copy.deepcopy(self.host.device),
            "provider": "codex",
            "executor": "fixture-executor",
            "identity": copy.deepcopy(self.identity),
            "analyst": "Codex",
            "subjectSha256": digest_json(self.subject),
            "evidenceSha256": "c" * 64,
            "reviewSha256": None,
            "executablePins": [
                {"path": path, "sha256": sha256_file(legacy.ROOT / path)}
                for path in sorted(h2.REQUIRED_FIXTURE_PIN_PATHS)
            ],
        }
        self.decision = {
            "contract": "vn30-independent-analytical-decision-v1",
            "author": "fixture-reviewer",
            "reviewerContext": "fixture-independent-context",
            "subjectSha256": self.request["subjectSha256"],
            "evidenceSha256": self.request["evidenceSha256"],
            "disposition": "ACCEPT",
            "rationale": "The fixture decision reviews the exact research preflight subject.",
        }
        raw = canonical_json(self.decision).encode()
        self.review = {
            "contract": h2.REVIEW_CONTRACT,
            "provenance": "OWNER_ATTESTED",
            "analyst": "Codex",
            "reviewer": "fixture-reviewer",
            "reviewerContext": "fixture-independent-context",
            "reviewerRole": "INDEPENDENT_ANALYTICAL_REVIEWER",
            "source": "fixture-source",
            "issuedAt": "2020-01-01T00:00:00Z",
            "receivedAt": "2020-01-02T00:00:00Z",
            "decisionSha256": sha256(raw).hexdigest(),
            "subjectSha256": self.request["subjectSha256"],
            "evidenceSha256": self.request["evidenceSha256"],
        }
        self.request["reviewSha256"] = digest_json(self.review)
        self.host.sources["fixture-source"] = raw
        self.host.evidence.add(self.request["evidenceSha256"])
        self.approve()

    def approve(self):
        self.host.record = {
            "contract": h2.APPROVAL_CONTRACT,
            "approvalId": "fixture-owner",
            "requestSha256": digest_json(self.request),
            "host": copy.deepcopy(self.request["host"]),
            "provider": self.request["provider"],
            "executor": self.request["executor"],
            "operation": self.request["operation"],
            "environment": "ISOLATED_FIXTURE",
            "validFrom": "2020-01-01T00:00:00Z",
            "expiresAt": "2090-01-01T00:00:00Z",
            "revoked": False,
        }

    def resolve(self, **kwargs):
        return h2.resolve("PERSONAL_ISOLATED", request=self.request, host=self.host,
                          approval_id="fixture-owner", subject=self.subject,
                          review=self.review, **kwargs)

    def test_exact_sg01_and_review_never_grant_authority(self):
        result = self.resolve()
        self.assertEqual(result["status"], "ISOLATED_FIXTURE_ONLY")
        self.assertEqual(result["native"]["subjectSha256"],
                         "f0fc846631d8e62cdd6ebe61b07446905d4d6d4c1c8e43cfee47dd931f5040a8")
        for field in ("hostAuthenticated", "reviewOriginAuthenticated",
                      "executableIntegrityQualified", "replayProtectionQualified"):
            self.assertFalse(result[field])
        self.assertFalse(result["authorityGranted"])
        self.assertFalse(result["dispatchAuthorized"])
        self.assertFalse(result["productionAuthorized"])
        self.request["operation"] = "ATTEST_INDEPENDENT_ANALYTICAL_REVIEW"
        self.approve()
        result = self.resolve()
        self.assertEqual(result["native"]["reviewProvenance"], "OWNER_ATTESTED")
        self.assertFalse(result["native"]["reviewerSignatureVerified"])

    def test_discovery_and_wr01_reuse_native_validators(self):
        self.request.update(operation="PERSONAL_OPERATOR_DISCOVERY", reviewSha256=None,
                            subjectSha256=digest_json(self.identity))
        self.subject = copy.deepcopy(self.identity)
        self.review = None
        self.approve()
        result = self.resolve()
        self.assertFalse(result["authorityGranted"])
        self.request.update(operation="AUTHORIZE_EXACT_ISOLATED_RESEARCH",
                            evidenceSha256=self.binding["freezeHash"])
        self.subject = {"intake": copy.deepcopy(self.intake), "binding": copy.deepcopy(self.binding)}
        self.request["subjectSha256"] = digest_json(self.subject)
        self.approve()
        with patch.object(legacy, "intake", return_value=self.binding) as native:
            result = self.resolve()
            self.assertEqual(result["native"]["bindingSha256"], digest_json(self.binding))
            native.assert_called_once()
            self.subject["binding"]["worker"] = "0" * 64
            self.request["subjectSha256"] = digest_json(self.subject)
            self.approve()
            with self.assertRaisesRegex(ValueError, "WR01_BINDING_CHANGED"):
                self.resolve()

    def test_wr01_binding_drift_is_rejected(self):
        self.request.update(operation="AUTHORIZE_EXACT_ISOLATED_RESEARCH",
                            reviewSha256=None, evidenceSha256=self.binding["freezeHash"])
        self.review = None
        with patch.object(legacy, "intake", return_value=self.binding):
            for field in ("methodologyPinsHash", "sourcePolicyHash", "freezeHash", "inputHash"):
                with self.subTest(field=field):
                    self.subject = {"intake": copy.deepcopy(self.intake),
                                    "binding": copy.deepcopy(self.binding)}
                    self.subject["binding"][field] = "0" * 64
                    self.request["subjectSha256"] = digest_json(self.subject)
                    self.approve()
                    with self.assertRaisesRegex(ValueError, "WR01_BINDING_CHANGED"):
                        self.resolve()

    def test_callback_cannot_mutate_the_validated_input_snapshot(self):
        expected = digest_json(self.request)
        approval = copy.deepcopy(self.host.record)

        def mutate_originals(_):
            self.request["operation"] = "PUBLISH_COMPANY_ASSESSMENT"
            self.request["environment"] = "PRODUCTION"
            self.subject["purpose"] = "changed"
            self.review["provenance"] = "REVIEWER_SIGNATURE_VERIFIED"
            return copy.deepcopy(approval)

        with patch.object(self.host, "verify_owner", side_effect=mutate_originals):
            result = self.resolve()
        self.assertEqual(result["requestSha256"], expected)
        self.assertEqual(result["status"], "ISOLATED_FIXTURE_ONLY")
        self.assertFalse(result["hostAuthenticated"])
        self.assertFalse(result["executableIntegrityQualified"])
        self.assertFalse(result["replayProtectionQualified"])
        self.assertFalse(result["productionAuthorized"])

    def test_same_analyst_and_untrusted_or_fabricated_review_rejected(self):
        self.review["reviewer"] = "Codex"
        self.request["reviewSha256"] = digest_json(self.review)
        self.approve()
        with self.assertRaisesRegex(ValueError, "REVIEWER_SEPARATION"):
            self.resolve()
        self.review["reviewer"] = "fixture-reviewer"
        self.request["reviewSha256"] = digest_json(self.review)
        self.approve()
        self.host.sources["fixture-source"] += b" "
        with self.assertRaisesRegex(ValueError, "REVIEW_SOURCE_UNVERIFIED"):
            self.resolve()
        self.host.sources["fixture-source"] = canonical_json(self.decision).encode()
        self.host.evidence.clear()
        with self.assertRaisesRegex(ValueError, "REVIEW_SOURCE_UNVERIFIED"):
            self.resolve()

    def test_reviewer_signature_claim_and_placeholder_decision_rejected(self):
        self.review["provenance"] = "REVIEWER_SIGNATURE_VERIFIED"
        self.request["reviewSha256"] = digest_json(self.review)
        self.approve()
        with self.assertRaisesRegex(ValueError, "REVIEW_PROVENANCE"):
            self.resolve()
        self.review["provenance"] = "OWNER_ATTESTED"
        self.decision["rationale"] = "TODO"
        raw = canonical_json(self.decision).encode()
        self.review["decisionSha256"] = sha256(raw).hexdigest()
        self.host.sources["fixture-source"] = raw
        self.request["reviewSha256"] = digest_json(self.review)
        self.approve()
        with self.assertRaisesRegex(ValueError, "REVIEW_DECISION_MISMATCH"):
            self.resolve()

    def test_adverse_decision_cannot_register_preflight(self):
        for disposition in ("REJECT", "REVISE"):
            with self.subTest(disposition=disposition):
                self.decision["disposition"] = disposition
                raw = canonical_json(self.decision).encode()
                self.review["decisionSha256"] = sha256(raw).hexdigest()
                self.host.sources["fixture-source"] = raw
                self.request["reviewSha256"] = digest_json(self.review)
                self.approve()
                with self.assertRaisesRegex(ValueError, "REVIEW_NOT_ACCEPTED"):
                    self.resolve()
                self.request["operation"] = "ATTEST_INDEPENDENT_ANALYTICAL_REVIEW"
                self.approve()
                self.assertEqual(self.resolve()["native"]["disposition"], disposition)
                self.request["operation"] = "REGISTER_EXACT_RESEARCH_PREFLIGHT_PINS"

    def test_missing_or_changed_owner_authority_rejected(self):
        self.host.record = None
        with self.assertRaisesRegex(ValueError, "OWNER_UNVERIFIED"):
            self.resolve()
        self.approve()
        self.request["evidenceSha256"] = "d" * 64
        with self.assertRaisesRegex(ValueError, "APPROVAL_SCOPE"):
            self.resolve()
        self.approve()
        self.host.record["revoked"] = True
        with self.assertRaisesRegex(ValueError, "APPROVAL_INACTIVE"):
            self.resolve()
        self.host.record["revoked"] = False
        self.host.record["expiresAt"] = "2021-01-01T00:00:00Z"
        with self.assertRaisesRegex(ValueError, "APPROVAL_INACTIVE"):
            self.resolve()

    def test_explicit_rsa_failure_never_falls_back(self):
        with patch.object(legacy, "resolve", side_effect=ValueError("RSA_INVALID")):
            with self.assertRaisesRegex(ValueError, "RSA_INVALID"):
                h2.resolve("RSA", host=self.host, rsa_arguments={})
        self.assertEqual(self.host.calls, 0)

    def test_host_provider_executor_and_issuer_scope(self):
        for field, value in (("provider", "github-copilot"), ("executor", "other")):
            with self.subTest(field=field):
                original = self.request[field]
                self.request[field] = value
                with self.assertRaisesRegex(ValueError, "HOST_PROVIDER_EXECUTOR"):
                    self.resolve()
                self.request[field] = original
        self.request["host"]["machine"] = "f" * 64
        with self.assertRaisesRegex(ValueError, "HOST_PROVIDER_EXECUTOR"):
            self.resolve()
        self.request["host"] = copy.deepcopy(self.host.device)
        self.request["identity"]["securityId"] = "wrong"
        with self.assertRaisesRegex(ValueError, "ISSUER_OR_CUTOFF"):
            self.resolve()
        self.request["identity"] = copy.deepcopy(self.identity)
        self.request["identity"]["cutoff"] = "2026-11-29"
        with self.assertRaises(ValueError):
            self.resolve()

    def test_malformed_identity_and_unknown_platform_rejected(self):
        self.request["identity"] = None
        with self.assertRaisesRegex(ValueError, "IDENTITY_REQUIRED"):
            self.resolve()
        self.request["identity"] = copy.deepcopy(self.identity)
        self.host.device["platform"] = "unknown"
        self.request["host"] = copy.deepcopy(self.host.device)
        self.request["provider"] = None
        with self.assertRaisesRegex(ValueError, "HOST_PROVIDER_EXECUTOR"):
            self.resolve()

    def test_tampered_subject_and_executable_pins(self):
        self.subject["purpose"] = "changed"
        with self.assertRaisesRegex(ValueError, "SUBJECT_CHANGED"):
            self.resolve()
        self.subject = copy.deepcopy(self.__class__.subject)
        self.request["executablePins"][0]["sha256"] = "0" * 64
        with self.assertRaises(ValueError):
            self.resolve()

    def test_incomplete_or_duplicate_fixture_pins_rejected(self):
        pin = self.request["executablePins"].pop()
        with self.assertRaisesRegex(ValueError, "FIXTURE_PIN_SET_INCOMPLETE"):
            self.resolve()
        self.request["executablePins"].extend([pin, copy.deepcopy(pin)])
        with self.assertRaisesRegex(ValueError, "FIXTURE_PIN_SET_INCOMPLETE"):
            self.resolve()

    def test_fixture_pins_require_exact_bytes(self):
        self.request["executablePins"][0]["sha256"] = sha256(b"line\n").hexdigest()
        with patch.object(h2, "pinned", return_value=b"line\r\n"):
            with self.assertRaisesRegex(ValueError, "FIXTURE_PIN_BYTES_CHANGED"):
                self.resolve()

    def test_real_canonical_text_fallback_cannot_bypass_fixture_pin(self):
        with TemporaryDirectory() as folder:
            root = Path(folder)
            for pin in self.request["executablePins"]:
                path = root / pin["path"]
                path.parent.mkdir(parents=True, exist_ok=True)
                path.write_bytes(b"line\r\n")
                pin["sha256"] = sha256(b"line\n").hexdigest()
            with patch.object(legacy, "ROOT", root):
                with self.assertRaisesRegex(ValueError, "FIXTURE_PIN_BYTES_CHANGED"):
                    self.resolve()

    def test_checkpoint_anchor_mismatch_and_recheck(self):
        checkpoint = {"contract": h2.CHECKPOINT_CONTRACT, "approvalId": "fixture-owner",
                      "requestSha256": digest_json(self.request), "sequence": 2}
        self.host.anchor = digest_json(checkpoint)
        with self.assertRaisesRegex(ValueError, "CHECKPOINT_REQUIRED"):
            self.resolve()
        self.assertEqual(self.resolve(checkpoint=checkpoint)["status"], "ISOLATED_FIXTURE_ONLY")
        with self.assertRaisesRegex(ValueError, "CHECKPOINT_ANCHOR_MISMATCH"):
            self.resolve(checkpoint=dict(checkpoint, sequence=1))
        with patch.object(self.host, "verify_owner", side_effect=[
                copy.deepcopy(self.host.record), dict(self.host.record, revoked=True)]):
            with self.assertRaisesRegex(ValueError, "APPROVAL_INACTIVE"):
                self.resolve(checkpoint=checkpoint)

    def test_production_and_unapproved_operations_rejected(self):
        self.request["environment"] = "PRODUCTION"
        with self.assertRaisesRegex(ValueError, "ISOLATED_SCOPE"):
            self.resolve()
        self.request["environment"] = "ISOLATED_FIXTURE"
        self.request["operation"] = "PUBLISH_COMPANY_ASSESSMENT"
        with self.assertRaisesRegex(ValueError, "ISOLATED_SCOPE"):
            self.resolve()

    def test_windows_fixture_platform_does_not_authorize_production(self):
        self.host.device["platform"] = "win32"
        self.request["host"] = copy.deepcopy(self.host.device)
        self.request["provider"] = "github-copilot"
        self.request["analyst"] = "GitHub Copilot"
        self.review["analyst"] = "GitHub Copilot"
        self.request["reviewSha256"] = digest_json(self.review)
        self.approve()
        result = self.resolve()
        self.assertFalse(result["dispatchAuthorized"])
        self.assertFalse(result["productionAuthorized"])


if __name__ == "__main__":
    unittest.main()
