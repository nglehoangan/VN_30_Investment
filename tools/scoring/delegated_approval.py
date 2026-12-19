"""Resolve a signed, exact delegation inside a trusted operator process."""
from datetime import datetime, timezone
import re
import subprocess
import os
from pathlib import Path
from tempfile import TemporaryDirectory
from pathlib import Path

from tools.maintenance.common import canonical_json, digest_json, require_ticker

ISOLATED_COMPANY_OPERATIONS = frozenset({"ISOLATED_COMPANY_MATERIALIZE", "ISOLATED_COMPANY_PUBLISH"})
ISOLATED_RESEARCH_ACCEPT = "ISOLATED_RESEARCH_ACCEPT"
OPERATIONS = frozenset({"REVERSIBLE_CLEANUP", ISOLATED_RESEARCH_ACCEPT}) | ISOLATED_COMPANY_OPERATIONS
SCOPE = ("ticker", "sector", "universe", "cutoff", "purpose", "environment")
HEX = re.compile(r"[0-9a-f]{64}")


def openssl_executable():
    if os.name == "nt":
        candidates = (
            r"C:\Program Files\Git\usr\bin\openssl.exe",
            r"C:\Program Files\OpenSSL-Win64\bin\openssl.exe",
            r"C:\OpenSSL-Win64\bin\openssl.exe",
        )
        resolved = next((candidate for candidate in candidates if Path(candidate).is_file()), None)
        if resolved:
            return resolved
    return "/usr/bin/openssl"


def require(condition, reason):
    if not condition:
        raise ValueError(reason)


def instant(value):
    result = datetime.fromisoformat(value)
    require(result.tzinfo is not None, "TIMEZONE_REQUIRED")
    return result.astimezone(timezone.utc)


def verify_signature(public_key, payload, signature):
    # Verify canonical payload bytes using an operator-provisioned public key.
    with TemporaryDirectory() as folder:
        proof = Path(folder) / "signature"
        proof.write_bytes(bytes.fromhex(signature))
        openssl = openssl_executable()
        result = subprocess.run(
            [openssl, "dgst", "-sha256", "-verify", str(public_key),
             "-signature", str(proof)],
            input=canonical_json(payload).encode(), capture_output=True, check=False,
        )
    require(result.returncode == 0, "INVALID_OWNER_PROVENANCE")


def resolve_delegated(envelope, *, public_key, executor, request, criteria, revocation_lookup,
                      validate, prior_receipts, attempted, consumed):
    """Call only from a trusted gate. Callbacks must read actual gate state."""
    require(isinstance(envelope, dict), "OWNER_DELEGATION_REQUIRED")
    parent = envelope["payload"]
    verify_signature(public_key, parent, envelope["signature"])
    parent_hash = digest_json(parent)
    require(envelope["sha256"] == parent_hash, "DELEGATION_HASH_MISMATCH")
    now = datetime.now(timezone.utc)
    require(parent["contract"] == "vn30-owner-delegation-v1" and bool(parent["id"])
            and bool(parent["ownerAuthorizationReference"]), "DELEGATION_CONTRACT")
    require(parent["executor"] == executor and bool(executor), "EXECUTOR_MISMATCH")
    require(instant(parent["validFrom"]) <= now < instant(parent["expiresAt"]), "DELEGATION_INACTIVE")
    require(parent["revoked"] is False and revocation_lookup(parent["id"], parent_hash) is False,
            "DELEGATION_REVOKED_OR_STATUS_UNKNOWN")
    require(require_ticker(request["ticker"]) == request["ticker"], "INVALID_TICKER_SCOPE")
    for field in SCOPE:
        require(bool(request[field]) and request[field] == parent["scope"][field], f"SCOPE_MISMATCH_{field}")
    operation = request["operation"]
    allowed = parent["allowedOperations"]
    require(isinstance(allowed, list) and set(allowed) <= OPERATIONS, "AUTHORITY_EXPANSION")
    require(operation in allowed and operation not in parent["forbiddenOperations"], "OPERATION_NOT_DELEGATED")
    if ISOLATED_RESEARCH_ACCEPT in allowed:
        require(request["environment"] == "ISOLATED_FIXTURE" and set(allowed) == {ISOLATED_RESEARCH_ACCEPT},
                "ISOLATED_RESEARCH_OPERATION_SCOPE_REQUIRED")
    if set(allowed) & ISOLATED_COMPANY_OPERATIONS:
        require(request["environment"] == "ISOLATED_FIXTURE" and set(allowed) <= ISOLATED_COMPANY_OPERATIONS,
                "ISOLATED_COMPANY_OPERATION_SCOPE_REQUIRED")
    require(criteria["version"] == parent["acceptanceCriteriaVersion"], "CRITERIA_NOT_DELEGATED")
    require(request["methodology"] in parent["methodologyVersions"], "METHODOLOGY_NOT_DELEGATED")
    require(parent["materialChangePolicy"] == "EXACT_SUBJECT_REVALIDATION_REQUIRED", "MATERIAL_CHANGE_POLICY")
    require(criteria["reviewerMode"] == "SCOPED_DELEGATED_AI", "INDEPENDENT_REVIEW_REQUIRED")
    require(request["subjectId"] and HEX.fullmatch(request["subjectHash"]), "INVALID_SUBJECT")
    operation_id = digest_json({key: request[key] for key in (*SCOPE, "operation", "subjectId", "subjectHash")})
    require(consumed(operation_id) is False, "OPERATION_CONSUMED_OR_STATUS_UNKNOWN")
    attempts = attempted(operation_id)
    limit = parent["maximumRetries"]
    require(type(limit) is int and 0 <= limit <= 2 and type(attempts) is int and 0 <= attempts <= limit,
            "RETRY_LIMIT")
    previous = prior_receipts(request)
    require(isinstance(previous, dict) and set(previous) == set(criteria["requiredPriorReceipts"])
            and all(isinstance(value, str) and HEX.fullmatch(value) for value in previous.values()),
            "REQUIRED_PRIOR_RECEIPT_MISSING")
    results = validate(request)
    require(isinstance(results, dict) and bool(results) and set(results) == set(criteria["checks"])
            and all(value is True for value in results.values()), "ACCEPTANCE_CHECK_FAILED")
    approved_at = datetime.now(timezone.utc)
    require(approved_at < instant(parent["expiresAt"]), "DELEGATION_INACTIVE")
    require(revocation_lookup(parent["id"], parent_hash) is False, "DELEGATION_REVOKED_OR_STATUS_UNKNOWN")
    return {"contract": "vn30-delegated-child-v1", "delegationId": parent["id"],
            "delegationHash": parent_hash, "executor": executor,
            "ownerAuthorizationReference": parent["ownerAuthorizationReference"],
            "request": request, "previousReceipts": previous, "validation": results,
            "reviewerMode": criteria["reviewerMode"], "acceptanceCriteria": criteria["version"],
            "reviewResult": "PASS", "policyResult": "APPROVED", "approvedAt": approved_at.isoformat(),
            "expiresAt": parent["expiresAt"], "revocationResult": "ACTIVE",
            "operationId": operation_id}
