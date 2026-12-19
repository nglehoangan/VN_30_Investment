"""Exact signed snapshot acceptance and reproducible user-space receipts."""

from pathlib import Path

from tools.maintenance.common import digest_json
from tools.scoring import vn30_current_snapshot as snapshot
from tools.scoring import vn30_personal_owner_user as owner
from tools.scoring.delegated_approval import require
from tools.scoring.wp5_bank_host import ROOT, pin

PROFILE = "vn30-user-current-snapshot-successor-v1"
RECEIPT = "vn30-user-current-snapshot-receipt-v1"
REQUIRED_OPERATIONS = frozenset({
    "ATTEST_CIO_REVIEW", "ACCEPT_CURRENT_SNAPSHOT", "ISSUE_CURRENT_SNAPSHOT_RECEIPT", "ADMIT_EFFECTIVE_SCORE",
})


def authorize(registration, subject_path, approval_id, candidate, *, store=owner.STORE):
    """The host must supply the registration from its trusted configuration."""
    require(registration["profile"] == PROFILE
            and registration["candidateSha256"] == digest_json(candidate)
            and registration["destination"] == candidate["destination"]
            and registration["identity"] == candidate["identity"], "SNAPSHOT_SUCCESSOR_REGISTRATION")
    registration_path, _ = pin(ROOT, registration["successorExecutable"])
    require(registration_path == Path(__file__).resolve(), "SNAPSHOT_SUCCESSOR_EXECUTABLE")
    approval = owner.load_approval(store, approval_id, subject_path, "ISSUE_CURRENT_SNAPSHOT_RECEIPT",
                                   registration["credentialPublicKeySha256"])
    subject = approval["subject"]
    expected_scope = {
        "profile": PROFILE, "identity": candidate["identity"],
        "candidateSha256": digest_json(candidate), "reviewSha256": candidate["reviewSha256"],
        "destination": candidate["destination"], "reviewAttestation": "OWNER_ATTESTED_CIO_REVIEW",
        "credentialPublicKeySha256": registration["credentialPublicKeySha256"],
    }
    if "releaseRegistrationSha256" in registration:
        expected_scope["releaseRegistrationSha256"] = registration["releaseRegistrationSha256"]
    require(REQUIRED_OPERATIONS <= set(subject["operations"])
            and registration["successorExecutable"] in subject["executablePins"]
            and subject["scope"] == expected_scope, "SNAPSHOT_SUCCESSOR_AUTHORITY_SCOPE")
    cutoff = candidate["identity"]["cutoff"]
    from zoneinfo import ZoneInfo

    accepted = owner.instant(approval["approvedAt"]).astimezone(ZoneInfo("Asia/Ho_Chi_Minh"))
    require(cutoff <= accepted.date().isoformat(), "SNAPSHOT_SUCCESSOR_ACCEPTANCE_PRECEDES_CUTOFF")
    require(candidate["contract"] == "vn30-current-snapshot-candidate-v1"
            and candidate["mode"] == snapshot.MODE and candidate["state"] == "PROVISIONAL"
            and candidate["historicalPitEligible"] is False, "SNAPSHOT_SUCCESSOR_CANDIDATE_SCOPE")
    return approval


def receipt_body(approval, candidate):
    return {
        "contract": RECEIPT, "source": "EXACT_SIGNED_USER_OWNER_ACCEPTANCE",
        "identity": candidate["identity"], "candidateSha256": digest_json(candidate),
        "reviewSha256": candidate["reviewSha256"], "rows": candidate["rows"],
        "destination": candidate["destination"], "approvalId": approval["approvalId"],
        "approvalSubjectSha256": approval["subjectSha256"], "acceptedAt": approval["approvedAt"],
        "reviewAttestation": "OWNER_ATTESTED_CIO_REVIEW", "signedIndependentReview": None,
        "historicalPitEligible": False, "rankingEligible": False,
    }


def run(registration, subject_path, approval_id, candidate, *, store=owner.STORE):
    """Issue or verify an exact receipt, then prepare the existing Company review shape."""
    approval = authorize(registration, subject_path, approval_id, candidate, store=store)
    owner.check_private(store, directory=True)
    root = store / "snapshot-receipts"
    root.mkdir(mode=0o700, exist_ok=True)
    owner.check_private(root, directory=True)
    receipt = receipt_body(approval, candidate)
    company = snapshot._company_candidate(candidate, receipt)
    path = root / f"{approval_id}.json"
    raw = owner.canonical(receipt)
    try:
        owner.save(path, raw)
    except FileExistsError:
        pass
    owner.check_private(path)
    require(path.read_bytes() == raw, "SNAPSHOT_SUCCESSOR_RECEIPT_DRIFT")
    # Never treat a user-written receipt as an independent trust root.
    authorize(registration, subject_path, approval_id, candidate, store=store)
    return {"receipt": receipt, "receiptSha256": owner.digest(raw),
            "companyPrepare": company, "publicationAuthorized": False}
