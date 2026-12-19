"""Current-cutoff successor to the chronological FR Company Prepare input."""

from datetime import datetime, timezone
from hashlib import sha256
import json
from zoneinfo import ZoneInfo

from tools.maintenance.common import digest_json
from tools.scoring.delegated_approval import require
from tools.scoring.vn30_personal_stages import read_pin
from tools.scoring.wp5_bank_host import ROOT, pin

MODE = "CURRENT_SNAPSHOT_SCORING"
CONTRACT = "vn30-current-snapshot-receipt-v1"


def prepare(proposal, verified_review, preview):
    """Bind direct cutoff rows to verified native lineage before Owner approval."""
    bundle = read_pin(proposal["exactProposalSubject"])
    source = preview["companyAndPublicationPreview"]
    require(source["identity"] == bundle["identity"]
            and source["reviewSha256"] == verified_review["sha256"]
            and set(source["proposedRows"]) == set(bundle["rows"]),
            "SNAPSHOT_PREVIEW_LINEAGE")
    rows = {}
    for rubric, item in bundle["rows"].items():
        row = source["proposedRows"][rubric]
        require(row["proposalSha256"] == item.get("proposalHash", item["nativeOutputHash"])
                and row["points"] == item["points"] and row["weight"] == item["weight"]
                and row["disposition"] == "ACCEPT_WITH_LIMITATIONS", "SNAPSHOT_PROPOSAL_BINDING")
        rows[rubric] = {"basis": "DIRECT_CUTOFF", "reviewDisposition": row["disposition"],
                        "nativeLineage": item}
    return {
        "contract": "vn30-current-snapshot-candidate-v1", "mode": MODE,
        "identity": bundle["identity"], "reviewSha256": verified_review["sha256"],
        "proposalSubject": proposal["exactProposalSubject"],
        "companyPreviewHash": digest_json(source), "rows": rows,
        "historicalOpen": source["historicalOpen"],
        "juneConsolidatedCARCET1": source["juneConsolidatedCARCET1"],
        "qualifiedDisclosurePlan": preview["financialReporting"]["plan"],
        "destination": source["destination"], "state": "PROVISIONAL",
        "reviewAuthorized": False, "effectiveScore": None,
        "publicationAuthorized": False, "historicalPitEligible": False,
    }


def verify_receipt(receipt_pin, candidate, approval, trusted_host, *, at=None):
    """Verify an enrolled host's exact receipt before projecting effective rows."""
    from tools.scoring import vn30_personal_owner as owner

    scope = approval["subject"]["scope"]
    require("ATTEST_LOCAL_FR_EXECUTION" in approval["operations"]
            and scope["mode"] == MODE and scope["candidateSha256"] == digest_json(candidate)
            and scope["receipt"] == receipt_pin and scope["destination"] == candidate["destination"]
            and scope["localHost"] == trusted_host, "SNAPSHOT_RECEIPT_AUTHORITY")
    root = owner.STORE / "receipts"
    path = root / scope["hostRecordName"]
    require(path.parent == root, "SNAPSHOT_HOST_RECEIPT_PATH")
    owner.trusted_path(path, False)
    raw = path.read_bytes()
    require(sha256(raw).hexdigest() == scope["hostRecordSha256"], "SNAPSHOT_HOST_RECEIPT_DRIFT")
    proof = json.loads(raw)
    require(proof == {"contract": CONTRACT, "localHost": trusted_host, "receipt": receipt_pin,
                      "candidateSha256": digest_json(candidate)}, "SNAPSHOT_HOST_RECEIPT_SCOPE")
    _, raw = pin(ROOT, receipt_pin)
    receipt = json.loads(raw)
    require(receipt["contract"] == CONTRACT and receipt["mode"] == MODE
            and receipt["identity"] == candidate["identity"]
            and receipt["candidateSha256"] == digest_json(candidate)
            and receipt["reviewSha256"] == candidate["reviewSha256"]
            and receipt["historicalPitEligible"] is False
            and receipt["rankingEligible"] is False
            and receipt["signedIndependentReview"] is None
            and receipt["rows"] == candidate["rows"], "SNAPSHOT_RECEIPT_LINEAGE")
    accepted = datetime.fromisoformat(receipt["acceptedAt"])
    executed = datetime.fromisoformat(receipt["executedAt"])
    approved = datetime.fromisoformat(approval["approvedAt"])
    attested = datetime.fromisoformat(receipt["ownerAttestedAt"])
    require(all(value.utcoffset() is not None for value in (accepted, executed, approved, attested))
            and attested <= accepted <= executed <= approved <= (at or datetime.now(timezone.utc))
            and accepted.astimezone(ZoneInfo("Asia/Ho_Chi_Minh")).date().isoformat() >= candidate["identity"]["cutoff"],
            "SNAPSHOT_RECEIPT_CHRONOLOGY")
    return receipt


def prepare_company(candidate, receipt_pin, approval_subject, approval_id, activation):
    """Project only a receipt verified against the enrolled Personal Owner host."""
    from tools.scoring.vn30_personal_owner import load_approval

    approval = load_approval(approval_id, approval_subject, "ATTEST_LOCAL_FR_EXECUTION")
    scope = activation["subject"]["scope"]
    require(scope["destination"] == candidate["destination"]
            and "PREPARE_COMPANY_ASSESSMENT" in activation["operations"]
            and "ATTEST_CIO_REVIEW" in approval["operations"]
            and approval["subject"]["scope"]["activationSubjectSha256"] == activation["subjectSha256"],
            "SNAPSHOT_COMPANY_ACTIVATION_SCOPE")
    receipt = verify_receipt(receipt_pin, candidate, approval, scope["localHost"])
    return _company_candidate(candidate, receipt)


def _company_candidate(candidate, receipt):
    require(receipt["candidateSha256"] == digest_json(candidate)
            and receipt["rows"] == candidate["rows"], "SNAPSHOT_COMPANY_LINEAGE")
    rows = []
    for rubric, row in receipt["rows"].items():
        require(row["basis"] == "DIRECT_CUTOFF", "SNAPSHOT_INHERITED_PREDECESSOR_REQUIRED")
        native = row["nativeLineage"]
        points, weight = native["points"], native["weight"]
        require(type(points) is int and type(weight) is int and 0 <= points <= weight,
                "SNAPSHOT_COMPANY_POINTS")
        rows.append({"id": rubric, "weight": weight, "effectivePoints": points,
                     "disposition": row["reviewDisposition"], "effectiveLineage": row})
    card = {"identity": candidate["identity"], "rubrics": rows,
            "receiptHash": digest_json(receipt), "mode": MODE}
    return {"status": "CURRENT_SNAPSHOT_COMPANY_REVIEW_CANDIDATE",
            "candidate": card, "candidateHash": digest_json(card),
            "ratedWeight": sum(row["weight"] for row in rows),
            "companyAssessmentScore": None, "publicationAuthorized": False}
