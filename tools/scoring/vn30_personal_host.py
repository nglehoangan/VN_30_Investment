"""Explicit Personal Owner Mode entry point for existing WP5 and FR Prepare."""
import argparse
from datetime import datetime
import json
from pathlib import Path
from zoneinfo import ZoneInfo

from tools.scoring import vn30_personal_owner as owner, wp5_bank_host as wp5

ROOT=Path(__file__).resolve().parents[2]


def active(subject_path, approval_id):
    record=owner.load_approval(approval_id,subject_path,"ACTIVATE_PERSONAL_OWNER_MODE")
    subject=record["subject"]
    scope=subject["scope"]
    owner.require(scope["repository"]==str(ROOT) and scope["environment"]=="OWNER_LOCAL_MAC",
                  "PERSONAL_OWNER_REPOSITORY_SCOPE")
    for item in scope["executablePins"]:
        wp5.pin(ROOT,item)
    return record


def bank_binding(activation, request, executed_on):
    scope=activation["subject"]["scope"]
    effective=datetime.fromisoformat(activation["approvedAt"]).astimezone(ZoneInfo("Asia/Ho_Chi_Minh")).date()
    payload={"contract":wp5.CONTRACT,"version":wp5.METHOD,"scope":"BANK_RESEARCH_ONLY",
             "noLegacyFallback":True,"effectiveOn":effective.isoformat(),
             "retrospectiveScopes":scope["retrospectiveScopes"]}
    owner.require(request["purpose"]!="HISTORICAL_PIT","WP5_HOST_PIT_OR_PURPOSE_UNAUTHORIZED")
    if request["sector"]!="BANK":
        return {"mode":"EXISTING_SECTOR_DISPATCH"}
    owner.require("ACTIVATE_BANK_WP5_V30" in activation["operations"],"PERSONAL_OWNER_OPERATION_OUT_OF_SCOPE")
    chronology=wp5.authority(request,payload,executed_on)
    return {"mode":"BANK_V30_ONLY","module":wp5.MODULE,"runner":wp5.NATIVE,"chronology":chronology}


def verify_cio_attestation(subject_path, approval_id, proposal):
    """Verify provenance of an exact Owner attestation before research acceptance."""
    record=owner.load_approval(approval_id,subject_path,"ATTEST_CIO_REVIEW")
    scope=record["subject"]["scope"]
    owner.require(scope["disposition"]=="OWNER_ATTESTED_CIO_REVIEW"
                  and scope["reviewerRole"]=="INDEPENDENT_CIO"
                  and scope["reviewer"]!=scope["analyst"] and scope["reviewer"]==proposal["reviewer"]
                  and scope["identity"]==proposal["identity"],"PERSONAL_OWNER_CIO_ROLE_SCOPE")
    _,raw=wp5.pin(ROOT,scope["substantiveReview"])
    review=json.loads(raw)
    expected={key:proposal["rows"][key].get("proposalHash",proposal["rows"][key]["nativeOutputHash"])
              for key in scope["rubrics"]}
    owner.require(review["reviewer"]==scope["reviewer"] and review["identity"]==scope["identity"]
                  and review["proposalHashes"]==expected and review["scope"]==scope["rubrics"]
                  and bool(review["limitations"].strip()) and bool(review["substantiveContent"].strip())
                  and review["methodology"]==scope["methodology"]
                  and review["executables"]==scope["executables"],
                  "PERSONAL_OWNER_CIO_REVIEW_COVERAGE")
    reviewed=datetime.fromisoformat(review["reviewedAt"])
    owner.require(reviewed.tzinfo is not None and reviewed<=datetime.fromisoformat(record["approvedAt"]),
                  "PERSONAL_OWNER_CIO_CHRONOLOGY")
    return {"status":"OWNER_ATTESTED_CIO_REVIEW","rubrics":scope["rubrics"],
            "approvalId":approval_id,"cryptographicallyVerifiedIndependentSignature":False}


def prepare_company(subject_path, approval_id, *, identity, registration, receipt_approval_subject, receipt_approval_id):
    """An Owner-protected exact receipt record augments the existing FR verifier."""
    activation=active(subject_path,approval_id)
    owner.require("PREPARE_COMPANY_ASSESSMENT" in activation["operations"],"PERSONAL_OWNER_OPERATION_OUT_OF_SCOPE")
    scope=activation["subject"]["scope"]
    owner.require(str(Path(registration["database"]).resolve())==scope["destination"],
                  "COMPANY_DATABASE_SCOPE")
    record=owner.load_approval(receipt_approval_id,receipt_approval_subject,"ATTEST_LOCAL_FR_EXECUTION")
    receipt=record["subject"]["scope"]
    owner.require(receipt["receipt"]==registration["financialReporting"]
                  and receipt["identity"]==registration["financialResearchIdentity"]
                  and receipt["localHost"]==scope["localHost"],"PERSONAL_OWNER_LOCAL_FR_TRUST_SCOPE")
    # Approval binds the protected host's record, not an Analyst assertion.
    host_root=owner.STORE/"receipts"
    host_record=host_root/receipt["hostRecordName"]
    owner.require(host_record.parent==host_root,"PERSONAL_OWNER_LOCAL_FR_TRUST_SCOPE")
    owner.trusted_path(host_record,False)
    from hashlib import sha256
    raw=host_record.read_bytes()
    owner.require(sha256(raw).hexdigest()==receipt["hostRecordSha256"],"PERSONAL_OWNER_LOCAL_FR_HOST_BYTES")
    proof=json.loads(raw)
    owner.require(proof["localHost"]==scope["localHost"] and proof["identity"]==receipt["identity"]
                  and proof["financialReporting"]==receipt["receipt"]
                  and proof["methodology"]==receipt["methodology"]
                  and proof["nativeExecution"]==receipt["nativeExecution"],
                  "PERSONAL_OWNER_LOCAL_FR_TRUST_SCOPE")
    for item in proof["nativeExecution"]:
        wp5.pin(ROOT,item)
    execution=datetime.fromisoformat(proof["executedAt"])
    owner.require(execution.tzinfo is not None and execution<=datetime.fromisoformat(record["approvedAt"]),
                  "PERSONAL_OWNER_LOCAL_FR_CHRONOLOGY")
    from tools.scoring.vn30_company_assessment_prepare import prepare_financial_profile
    result=prepare_financial_profile(identity,registration)
    return {**result,"localReceiptApproval":receipt_approval_id,"publicationAuthorized":False}


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--subject",required=True)
    parser.add_argument("--approval-id",required=True)
    parser.add_argument("--request",required=True)
    args=parser.parse_args()
    try:
        request=json.loads(Path(args.request).read_bytes())
        result=bank_binding(active(args.subject,args.approval_id),request,
                            datetime.now(ZoneInfo("Asia/Ho_Chi_Minh")).date())
        print(json.dumps({"status":"PERSONAL_OWNER_MODE_ACTIVE",**result}))
        return 0
    except (OSError,ValueError,KeyError,TypeError) as error:
        print(json.dumps({"status":"BLOCKED","reason":str(error)}))
        return 1


if __name__=="__main__":
    raise SystemExit(main())
