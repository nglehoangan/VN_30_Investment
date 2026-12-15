"""Shared signed intake and FR-to-Company dispatch preparation.

Trust comes from an independently configured Owner public key and exact registry
hash. This module has no effective-score, materialization or publication write.
"""
import argparse
import json
import os
from pathlib import Path

from tools.maintenance.common import canonical_json, digest_json, require_ticker, sha256_file
from tools.scoring.delegated_approval import require, verify_signature
from tools.scoring.wp5_bank_host import ROOT, pin

TRUST_CONTRACT = "vn30-shared-host-trust-v1"
FR_PROOF = "vn30-fr-company-issuer-proof-v1"
REVIEW = "wp5-v30-independent-lineage-challenge-v1"


def file_with_hash(path, expected):
    path = Path(path)
    require(path.is_file() and sha256_file(path) == expected, "VN30_HOST_TRUST_PIN_MISMATCH")
    return path


def trust_registry(path, expected, owner_key, owner_key_hash):
    key = file_with_hash(owner_key, owner_key_hash)
    envelope = json.loads(file_with_hash(path, expected).read_bytes())
    require(set(envelope) == {"payload", "signature"}, "VN30_HOST_TRUST_ENVELOPE")
    payload = envelope["payload"]
    verify_signature(key, payload, envelope["signature"])
    require(payload.get("contract") == TRUST_CONTRACT and payload.get("active") is True,
            "VN30_HOST_TRUST_REGISTRY_SCOPE")
    return payload


def unique(rows, name, reason):
    matches = [row for row in rows if row.get("id") == name and row.get("active") is True]
    require(len(matches) == 1, reason)
    return matches[0]


def review_intake(registry, payload_path, signature_path):
    """Verify a detached authorized reviewer signature and preserve its exact lineage."""
    raw = Path(payload_path).read_bytes()
    body = json.loads(raw)
    require(raw == canonical_json(body).encode() and body.get("contract") == REVIEW,
            "VN30_REVIEW_CANONICAL_SUBJECT")
    reviewer = unique(registry["reviewers"],body["reviewer"],"VN30_INDEPENDENT_REVIEWER_UNREGISTERED")
    require(reviewer.get("role") == "INDEPENDENT_CIO" and body["reviewer"] != body["analyst"]
            and body["identity"]["sector"] in reviewer["sectors"],
            "VN30_INDEPENDENT_REVIEW_ROLE_SCOPE")
    subject = digest_json(body)
    require(subject in registry["reviewSubjects"], "VN30_REVIEW_SUBJECT_UNREGISTERED")
    from tools.scoring.vn30_rubric_registry import MATRIX

    rows = body["rows"]
    weights = {r["rubric"]:r["maximum"] for r in json.loads(MATRIX.read_bytes())["rubrics"]}
    require(set(rows)==set(weights) and all(r["weight"]==weights[key] for key,r in rows.items())
            and len(rows) == 23 and len({r["proposalHash"] if r["kind"] == "RETAINED_CAMPAIGN_V2"
                                   else r["nativeOutputHash"] for r in rows.values()}) == 23
            and all(type(r["points"]) is int and type(r["weight"]) is int
                    and 0 <= r["points"] <= r["weight"] for r in rows.values())
            and sum(r["weight"] for r in rows.values()) == body["proposedRatedWeight"] == 100
            and sum(r["points"] for r in rows.values()) == body["proposalPoints"]
            and body.get("reviewerDecisionToSign") == "ACCEPTED_WITH_LIMITATIONS",
            "VN30_REVIEW_PROPOSAL_LINEAGE")
    key,_ = pin(ROOT,reviewer["publicKey"])
    signature = Path(signature_path).read_bytes().hex()
    verify_signature(key,body,signature)
    return {"status":"INDEPENDENT_SIGNATURE_VERIFIED_PENDING_GOVERNED_ACCEPTANCE",
            "identity":body["identity"],"reviewer":reviewer["id"],"subjectSha256":subject,
            "signatureSha256":sha256_file(signature_path),"proposalCount":len(rows),
            "proposedPoints":body["proposalPoints"],"effectivePoints":None}


def fr_proof_payload(issuer, identity, receipt):
    return {"contract":FR_PROOF,"issuer":issuer,"identity":identity,"financialReporting":receipt}


def registered_dispatch(registry, ticker, cutoff, destination):
    ticker = require_ticker(ticker)
    rows = [item for item in registry["companyRegistrations"]
            if item["identity"]["ticker"] == ticker and item["identity"]["cutoff"] == cutoff]
    require(len(rows)==1,"FR_COMPANY_TRUSTED_EXECUTION_RECEIPT_REQUIRED")
    entry=rows[0]
    require(Path(entry["database"]).is_absolute() and Path(destination).resolve()==Path(entry["database"]).resolve(),
            "COMPANY_DATABASE_SCOPE")
    identity=entry["identity"]
    require(entry["profile"]=="FR_COMPANY_ASSESSMENT" and identity["purpose"]=="COMPANY_ASSESSMENT_ONLY",
            "VN30_COMPANY_REGISTERED_PROFILE_SCOPE")
    require(entry["dispatcher"]==registry["dispatcher"],"VN30_COMPANY_DISPATCHER_PIN_SCOPE")
    pin(ROOT,entry["dispatcher"])
    issuer=unique(registry["frIssuers"],entry["frIssuer"],"FR_COMPANY_TRUSTED_ISSUER_REQUIRED")
    require(issuer.get("profile")=="FR_COMPANY_ASSESSMENT" and identity["sector"] in issuer["sectors"],
            "FR_COMPANY_TRUSTED_ISSUER_SCOPE")
    return entry, issuer


def prepare_fr_signing_payload(registry, ticker, cutoff, destination):
    """An issuer can sign only after actual FR predecessor and coverage checks."""
    entry,issuer=registered_dispatch(registry,ticker,cutoff,destination)
    from tools.scoring.vn30_company_assessment_prepare import prepare_financial_profile

    candidate=prepare_financial_profile(entry["identity"],entry)
    require(candidate["ratedWeight"]==100,"FR_COMPANY_FULL_ACCEPTED_COVERAGE_REQUIRED_FOR_ISSUANCE")
    return fr_proof_payload(issuer["id"],entry["financialResearchIdentity"],entry["financialReporting"])


def prepare_company(registry, ticker, cutoff, destination):
    """Dispatch any enrolled sector to existing FR Prepare and predecessor verification."""
    entry,issuer=registered_dispatch(registry,ticker,cutoff,destination)
    key,_=pin(ROOT,issuer["publicKey"])
    _,raw=pin(ROOT,entry["issuerProof"])
    envelope=json.loads(raw)
    expected=fr_proof_payload(issuer["id"],entry["financialResearchIdentity"],entry["financialReporting"])
    require(set(envelope)=={"payload","signature"} and envelope["payload"]==expected,"FR_COMPANY_ISSUER_PROOF_SCOPE")
    verify_signature(key,expected,envelope["signature"])
    # Keep the same Prepare and effective predecessor gate as the installed host.
    from tools.scoring.vn30_company_assessment_prepare import prepare_financial_profile
    result=prepare_financial_profile(entry["identity"],entry)
    return {**result,"authorizedDestination":entry["database"],"publicationAuthorized":False}


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    actions=parser.add_subparsers(dest="action",required=True)
    review=actions.add_parser("review-intake")
    review.add_argument("--payload",required=True)
    review.add_argument("--signature",required=True)
    for action in ("company-prepare","fr-signing-payload"):
        prep=actions.add_parser(action)
        prep.add_argument("--ticker",required=True)
        prep.add_argument("--cutoff",required=True)
        prep.add_argument("--database",required=True)
    args=parser.parse_args()
    try:
        fields=("VN30_SHARED_TRUST_REGISTRY","VN30_SHARED_TRUST_SHA256","VN30_OWNER_PUBLIC_KEY","VN30_OWNER_PUBLIC_KEY_SHA256")
        require(all(os.getenv(field) for field in fields),"VN30_SHARED_TRUST_NOT_CONFIGURED")
        registry=trust_registry(*(os.environ[field] for field in fields))
        if args.action=="review-intake":
            result=review_intake(registry,args.payload,args.signature)
        elif args.action=="fr-signing-payload":
            print(canonical_json(prepare_fr_signing_payload(registry,args.ticker,args.cutoff,args.database)),end="")
            return 0
        else:
            result=prepare_company(registry,args.ticker,args.cutoff,args.database)
        print(json.dumps(result,ensure_ascii=False,indent=2))
        return 0
    except (ValueError,KeyError,OSError,TypeError) as error:
        print(json.dumps({"status":"BLOCKED","reason":str(error)}))
        return 1


if __name__=="__main__":
    raise SystemExit(main())
