"""Fail-closed approved snapshot binding. No artifact grants formal authority by itself."""

from copy import deepcopy
import hashlib
import json
from pathlib import Path
import re


def sha256_bytes(raw):
    return hashlib.sha256(raw).hexdigest()


def verify_pinned_text_file(path, expected, *, allow_crlf_normalization=False):
    raw = path.read_bytes()
    if sha256_bytes(raw) == expected:
        return {"diskSha256": sha256_bytes(raw), "canonicalSha256": expected,
                "lineEnding": "EXACT"}
    if allow_crlf_normalization:
        canonical = raw.replace(b"\r\n", b"\n")
        if sha256_bytes(canonical) == expected:
            return {"diskSha256": sha256_bytes(raw), "canonicalSha256": expected,
                    "lineEnding": "CRLF_NORMALIZED"}
    raise ValueError("RETAINED_ACB_PROVENANCE_HASH_MISMATCH")


def require(condition, reason):
    if not condition:
        raise ValueError(reason)


class ApprovedSnapshotAdapter:
    """Read one exact retained artifact and verify scope, hash and explicit approval."""

    def __init__(self, root):
        self.root = Path(root).resolve()

    def read(self, artifact_id, *, ticker, cutoff, universe_version, methodology_id,
             sector, purpose="FORMAL"):
        require(isinstance(artifact_id, str) and re.fullmatch(r"art-[0-9a-f]{64}", artifact_id),
                "APPROVED_ARTIFACT_ID_REQUIRED")
        require(purpose in ("FORMAL",), "FORMAL_APPROVED_PURPOSE_REQUIRED")
        path = self.root / (artifact_id + ".json")
        require(path.resolve() == path and path.is_file(), "APPROVED_ARTIFACT_MISSING")
        raw = path.read_bytes()
        value = json.loads(raw.decode("utf-8"))
        require(isinstance(value, dict), "APPROVED_ARTIFACT_SCHEMA")
        require(value.get("artifactId") == artifact_id, "APPROVED_ARTIFACT_ID_MISMATCH")
        require(isinstance(value.get("body"), dict), "APPROVED_ARTIFACT_BODY_REQUIRED")
        body_hash = sha256_bytes(json.dumps(value["body"], ensure_ascii=False,
                                          sort_keys=True, separators=(",", ":")).encode("utf-8"))
        require(value.get("bodyHash") == body_hash, "APPROVED_ARTIFACT_BODY_HASH_MISMATCH")
        required = ("ticker", "cutoff", "universeVersion", "methodologyId", "sector",
                    "approvalStatus", "authorityScope", "sourceLineage")
        require(all(key in value for key in required), "APPROVED_ARTIFACT_BINDINGS_REQUIRED")
        require(value["ticker"] == ticker, "APPROVED_ARTIFACT_TICKER_MISMATCH")
        require(value["cutoff"] == cutoff, "APPROVED_ARTIFACT_CUTOFF_MISMATCH")
        require(value["universeVersion"] == universe_version, "APPROVED_ARTIFACT_UNIVERSE_MISMATCH")
        require(value["methodologyId"] == methodology_id, "APPROVED_ARTIFACT_METHOD_MISMATCH")
        require(value["sector"] == sector, "APPROVED_ARTIFACT_SECTOR_MISMATCH")
        require(value["approvalStatus"] == "APPROVED", "APPROVED_ARTIFACT_NOT_APPROVED")
        require(isinstance(value["authorityScope"], dict),
                "APPROVED_ARTIFACT_AUTHORITY_SCOPE_REQUIRED")
        scope = value["authorityScope"]
        require(scope.get("purpose") == purpose and scope.get("ticker") == ticker
                and scope.get("cutoff") == cutoff and scope.get("universeVersion") == universe_version
                and scope.get("methodologyId") == methodology_id,
                "APPROVED_ARTIFACT_AUTHORITY_SCOPE_MISMATCH")
        lineage = value["sourceLineage"]
        require(isinstance(lineage, dict) and isinstance(lineage.get("sources"), list),
                "APPROVED_ARTIFACT_SOURCE_LINEAGE_REQUIRED")
        for source in lineage["sources"]:
            require(isinstance(source, dict)
                    and set(("path", "sha256")).issubset(source)
                    and isinstance(source["path"], str)
                    and re.fullmatch(r"[0-9a-f]{64}", source["sha256"]),
                    "APPROVED_ARTIFACT_SOURCE_HASH_REQUIRED")
        return deepcopy(value)

    def read_retained_acb_bundle(self):
        """Verify the retained ACB research/publication bundle as a read-only pilot."""
        closure = self.root / "docs/fundamental-data-engine/acb-autonomous-production/2026-11-30/ACB_AUTONOMOUS_PRODUCTION_FINAL_CLOSURE_RECEIPT.json"
        require(closure.resolve() == closure and closure.is_file(), "RETAINED_ACB_CLOSURE_MISSING")
        raw = closure.read_bytes()
        value = json.loads(raw.decode("utf-8"))
        require(isinstance(value, dict), "RETAINED_ACB_CLOSURE_SCHEMA")
        scope = value.get("scope")
        require(isinstance(scope, dict)
                and scope.get("ticker") == "ACB"
                and scope.get("cutoff") == "2026-11-30"
                and scope.get("universeVersion") == "vn30-20260803-lifecycle-20261130"
                and scope.get("sector") == "BANK"
                and scope.get("securityId") == "658fafbe-65b3-4176-999f-d4d32e1bd838",
                "RETAINED_ACB_SCOPE_MISMATCH")
        require(value.get("purpose") == "COMPANY_ASSESSMENT_ONLY",
                "RETAINED_ACB_SCOPE_NOT_READ_ONLY_ASSESSMENT")
        require(value.get("status") == "PRODUCTION_CLOSED",
                "RETAINED_ACB_NOT_CLOSED")

        profile = scope["universe"]["profile"]
        require(isinstance(profile, dict), "RETAINED_ACB_UNIVERSE_PROFILE_REQUIRED")
        profile_path = self.root / profile["path"]
        require(profile_path.resolve() == profile_path and profile_path.is_file(),
                "RETAINED_ACB_UNIVERSE_PROFILE_MISSING")
        profile_integrity = verify_pinned_text_file(
            profile_path, profile["sha256"], allow_crlf_normalization=True)

        ca01 = value["CA01"]
        ca02 = value["CA02"]
        ca03 = value["CA03"]
        require(ca01.get("status") == "APPROVED"
                and ca02.get("status") == "APPROVED"
                and ca03.get("status") == "APPROVED",
                "RETAINED_ACB_APPROVAL_CHAIN_MISSING")
        require(ca02.get("formalScoringAuthorized") is False,
                "RETAINED_ACB_FORMAL_SCORING_NOT_AUTHORIZED")

        subject = ca03["subject"]
        require(subject == {
            "scorecardId": value["formalScorecard"]["id"],
            "scorecardHash": value["formalScorecard"]["scorecardHash"],
            "datasetHash": value["formalScorecard"]["datasetHash"],
            "methodologyHash": ca03["subject"]["methodologyHash"],
            "reviewHash": value["formalScorecard"]["reviewHash"],
            "securityId": "658fafbe-65b3-4176-999f-d4d32e1bd838",
            "ticker": "ACB",
            "purpose": "COMPANY_ASSESSMENT_ONLY",
        }, "RETAINED_ACB_SUBJECT_MISMATCH")

        pin_entries = (
            ca01["ownerApproval"],
            ca02["registration"],
            ca02["authority"],
            ca03["qualifiedRelease"],
            ca03["ownerApproval"],
            value["deploymentReceipt"],
            value["closureReceipt"] if isinstance(value["closureReceipt"], dict) and "path" in value["closureReceipt"] else None,
        )
        for pin in pin_entries:
            if pin is None:
                continue
            require(isinstance(pin, dict) and isinstance(pin.get("path"), str)
                    and re.fullmatch(r"[0-9a-f]{64}", pin.get("sha256", "")),
                    "RETAINED_ACB_PROVENANCE_PIN_REQUIRED")
            target = self.root / pin["path"]
            require(target.resolve() == target and target.is_file(),
                    "RETAINED_ACB_PROVENANCE_MISSING")
            verify_pinned_text_file(target, pin["sha256"], allow_crlf_normalization=True)

        return deepcopy({
            "contract": "retained-acb-approved-snapshot-readonly-v1",
            "closurePath": str(closure.relative_to(self.root)).replace("\\", "/"),
            "closureSha256": sha256_bytes(raw),
            "scope": scope,
            "profileIntegrity": profile_integrity,
            "purpose": value["purpose"],
            "formalScorecard": value["formalScorecard"],
            "coverage": value["coverage"],
            "formalScoringAuthorized": False,
            "rankingEligibility": "INELIGIBLE",
            "investmentActionability": "BLOCKED",
            "publicationAuthorized": True,
            "runtimeDispatch": False,
        })
