"""Isolated-only H2 contract validation; never grants or dispatches authority."""
from copy import deepcopy
from datetime import datetime, timezone
from hashlib import sha256
import json
import re

from tools.maintenance.common import digest_json
from tools.scoring import vn30_uto as legacy
from tools.scoring.delegated_approval import instant, require
from control import pinned


CONTRACT = "vn30-uto-personal-isolated-v1"
REVIEW_CONTRACT = "vn30-uto-owner-attested-review-v1"
APPROVAL_CONTRACT = "vn30-uto-personal-owner-fixture-v1"
CHECKPOINT_CONTRACT = "vn30-uto-personal-isolated-checkpoint-v1"
OPERATIONS = frozenset({
    "PERSONAL_OPERATOR_DISCOVERY",
    "REGISTER_EXACT_RESEARCH_PREFLIGHT_PINS",
    "AUTHORIZE_EXACT_ISOLATED_RESEARCH",
    "ATTEST_INDEPENDENT_ANALYTICAL_REVIEW",
})
PROVIDERS = {"darwin": "codex", "win32": "github-copilot"}
REQUIRED_FIXTURE_PIN_PATHS = frozenset({
    "tools/scoring/vn30_uto_h2.py",
    "tools/scoring/vn30_uto.py",
    "tools/scoring/vn30_sg01_release.py",
    "tools/scoring/vn30_standing_research.py",
    "tools/scoring/vn30_research_worker.py",
    "skills/vn30-rollout-orchestrator/scripts/control.py",
})


def _text(value):
    return isinstance(value, str) and bool(value.strip())


def _review(review, host, request, now):
    fields = {
        "contract", "provenance", "analyst", "reviewer", "reviewerContext",
        "reviewerRole", "source", "issuedAt", "receivedAt", "decisionSha256",
        "subjectSha256", "evidenceSha256",
    }
    require(isinstance(review, dict) and set(review) == fields
            and review["contract"] == REVIEW_CONTRACT
            and review["provenance"] == "OWNER_ATTESTED"
            and review["reviewerRole"] == "INDEPENDENT_ANALYTICAL_REVIEWER",
            "H2_REVIEW_PROVENANCE_REQUIRED")
    require(all(_text(review[k]) for k in ("analyst", "reviewer", "reviewerContext", "source"))
            and review["analyst"].casefold().strip() != review["reviewer"].casefold().strip()
            and review["analyst"] == request["analyst"], "H2_REVIEWER_SEPARATION")
    require(instant(review["issuedAt"]) <= instant(review["receivedAt"]) <= now,
            "H2_REVIEW_CHRONOLOGY")
    raw = host.read_review(review["source"])
    require(isinstance(raw, bytes) and sha256(raw).hexdigest() == review["decisionSha256"]
            and host.verify_review_evidence(review["evidenceSha256"]) is True,
            "H2_REVIEW_SOURCE_UNVERIFIED")
    decision = json.loads(raw)
    require(isinstance(decision, dict) and set(decision) == {
        "contract", "author", "reviewerContext", "subjectSha256", "evidenceSha256",
        "disposition", "rationale",
    } and decision["contract"] == "vn30-independent-analytical-decision-v1"
            and decision["author"] == review["reviewer"]
            and decision["reviewerContext"] == review["reviewerContext"]
            and decision["subjectSha256"] == review["subjectSha256"] == request["subjectSha256"]
            and decision["evidenceSha256"] == review["evidenceSha256"] == request["evidenceSha256"]
            and decision["disposition"] in ("ACCEPT", "REJECT", "REVISE")
            and _text(decision["rationale"]) and len(decision["rationale"].strip()) >= 20,
            "H2_REVIEW_DECISION_MISMATCH")
    require(digest_json(review) == request["reviewSha256"], "H2_REVIEW_HASH_MISMATCH")
    return decision["disposition"]


def _approval(host, approval_id, request_hash, request, now):
    """The host must authenticate owner proofs and revocation independently."""
    record = host.verify_owner(approval_id)
    require(isinstance(record, dict) and set(record) == {
        "contract", "approvalId", "requestSha256", "host", "provider", "executor",
        "operation", "environment", "validFrom", "expiresAt", "revoked",
    } and record["contract"] == APPROVAL_CONTRACT and record["approvalId"] == approval_id
            and record["requestSha256"] == request_hash and record["host"] == request["host"]
            and record["provider"] == request["provider"] and record["executor"] == request["executor"]
            and record["operation"] == request["operation"]
            and record["environment"] == "ISOLATED_FIXTURE", "H2_APPROVAL_SCOPE")
    require(record["revoked"] is False
            and instant(record["validFrom"]) <= now < instant(record["expiresAt"]),
            "H2_APPROVAL_INACTIVE")
    return record


def _checkpoint(host, approval_id, request_hash, checkpoint):
    anchor = host.checkpoint_anchor(approval_id, request_hash)
    if checkpoint is None:
        require(anchor is None, "H2_CHECKPOINT_REQUIRED")
        return
    require(isinstance(checkpoint, dict) and set(checkpoint) == {
        "contract", "approvalId", "requestSha256", "sequence",
    } and checkpoint["contract"] == CHECKPOINT_CONTRACT
            and checkpoint["approvalId"] == approval_id
            and checkpoint["requestSha256"] == request_hash
            and type(checkpoint["sequence"]) is int and checkpoint["sequence"] > 0
            and anchor == digest_json(checkpoint), "H2_CHECKPOINT_ANCHOR_MISMATCH")


def resolve_personal(request, *, host, approval_id, subject, review=None, checkpoint=None):
    """Validate fixtures through a host boundary; no registration or worker dispatch."""
    request, subject, review, checkpoint = deepcopy((request, subject, review, checkpoint))
    fields = {
        "contract", "environment", "operation", "host", "provider", "executor",
        "identity", "analyst", "subjectSha256", "evidenceSha256", "reviewSha256",
        "executablePins",
    }
    require(isinstance(request, dict) and set(request) == fields
            and request["contract"] == CONTRACT and request["environment"] == "ISOLATED_FIXTURE"
            and request["operation"] in OPERATIONS, "H2_ISOLATED_SCOPE_REQUIRED")
    h = request["host"]
    require(isinstance(h, dict) and set(h) == {"platform", "machine", "accountHash"}
            and _text(h["platform"]) and h["platform"] in PROVIDERS and h == host.identity()
            and PROVIDERS[h["platform"]] == request["provider"]
            and _text(request["executor"]) and request["executor"] == host.executor()
            and _text(request["analyst"])
            and request["analyst"].casefold().replace(" ", "-") == request["provider"],
            "H2_HOST_PROVIDER_EXECUTOR_MISMATCH")
    require(all(isinstance(request[k], str) and re.fullmatch(r"[a-f0-9]{64}", request[k])
                for k in ("subjectSha256", "evidenceSha256")), "H2_HASH_REQUIRED")
    pins = request["executablePins"]
    require(isinstance(pins, list) and pins and all(
        isinstance(pin, dict) and set(pin) == {"path", "sha256"}
        and _text(pin["path"]) for pin in pins
    ), "H2_EXECUTABLE_PINS_REQUIRED")
    paths = [pin["path"] for pin in pins]
    require(len(paths) == len(set(paths)) and REQUIRED_FIXTURE_PIN_PATHS <= set(paths),
            "H2_FIXTURE_PIN_SET_INCOMPLETE")
    for pin in pins:
        require(sha256(pinned(legacy.ROOT, pin)).hexdigest() == pin["sha256"],
                "H2_FIXTURE_PIN_BYTES_CHANGED")
    require(isinstance(request["identity"], dict)
            and isinstance(request["identity"].get("universe"), dict)
            and all(_text(request["identity"].get(k)) for k in ("ticker", "cutoff"))
            and _text(request["identity"]["universe"].get("version")), "H2_IDENTITY_REQUIRED")
    universe, identity = legacy.identity(
        request["identity"]["ticker"], request["identity"]["cutoff"],
        request["identity"]["universe"]["version"])
    require(identity == request["identity"], "H2_ISSUER_OR_CUTOFF_MISMATCH")
    require(digest_json(subject) == request["subjectSha256"], "H2_SUBJECT_CHANGED")
    now = datetime.now(timezone.utc)
    request_hash = digest_json(request)
    approval = _approval(host, approval_id, request_hash, request, now)
    _checkpoint(host, approval_id, request_hash, checkpoint)
    operation = request["operation"]
    if operation in ("REGISTER_EXACT_RESEARCH_PREFLIGHT_PINS", "ATTEST_INDEPENDENT_ANALYTICAL_REVIEW"):
        disposition = _review(review, host, request, now)
        if operation == "REGISTER_EXACT_RESEARCH_PREFLIGHT_PINS":
            require(disposition == "ACCEPT", "H2_REVIEW_NOT_ACCEPTED")
    else:
        require(review is None and request["reviewSha256"] is None,
                "H2_UNEXPECTED_REVIEW")
    if operation == "PERSONAL_OPERATOR_DISCOVERY":
        require(subject == identity, "H2_DISCOVERY_IDENTITY_MISMATCH")
        native = legacy.native_references(identity, "research")
    elif operation == "REGISTER_EXACT_RESEARCH_PREFLIGHT_PINS":
        require(subject == legacy.sg01.candidate(identity), "H2_SG01_CANDIDATE_MISMATCH")
        native = {"subjectSha256": request["subjectSha256"]}
    elif operation == "AUTHORIZE_EXACT_ISOLATED_RESEARCH":
        require(isinstance(subject, dict) and set(subject) == {"intake", "binding"},
                "H2_WR01_SUBJECT_REQUIRED")
        binding = legacy.intake(universe, identity, subject["intake"])
        require(binding == subject["binding"]
                and binding["analyst"] == request["analyst"]
                and binding["freezeHash"] == request["evidenceSha256"], "H2_WR01_BINDING_CHANGED")
        native = {"bindingSha256": digest_json(binding)}
    else:
        native = {"reviewProvenance": "OWNER_ATTESTED", "reviewerSignatureVerified": False,
                  "disposition": disposition}
    require(_approval(host, approval_id, request_hash, request, datetime.now(timezone.utc)) == approval,
            "H2_APPROVAL_CHANGED")
    _checkpoint(host, approval_id, request_hash, checkpoint)
    return {
        "status": "ISOLATED_FIXTURE_ONLY",
        "operation": operation,
        "requestSha256": request_hash,
        "native": native,
        "hostAuthenticated": False,
        "reviewOriginAuthenticated": False,
        "executableIntegrityQualified": False,
        "replayProtectionQualified": False,
        "authorityGranted": False,
        "dispatchAuthorized": False,
        "productionAuthorized": False,
    }


def resolve(route, *, request=None, host=None, approval_id=None, subject=None,
            review=None, checkpoint=None, rsa_arguments=None):
    """Explicit route selection prevents downgrade after RSA failure."""
    if route == "RSA":
        require(isinstance(rsa_arguments, dict), "H2_RSA_ARGUMENTS_REQUIRED")
        return legacy.resolve(**rsa_arguments)
    require(route == "PERSONAL_ISOLATED" and rsa_arguments is None, "H2_EXPLICIT_ROUTE_REQUIRED")
    return resolve_personal(request, host=host, approval_id=approval_id, subject=subject,
                            review=review, checkpoint=checkpoint)
