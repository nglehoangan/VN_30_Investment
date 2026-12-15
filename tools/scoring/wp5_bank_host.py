"""Prospective BANK WP5 research binding. This host cannot publish or accept scores."""
from datetime import date, datetime
import json
from pathlib import Path
import subprocess
from zoneinfo import ZoneInfo

from tools.scoring.delegated_approval import require, verify_signature
from tools.maintenance.common import digest_json

ROOT = Path(__file__).resolve().parents[2]
MODULE = "tools/scoring/isolated/wp5-v30/valuation-research-v20-campaign.ts"
NATIVE = "tools/scoring/vn30_wr01_native.mjs"
CONTRACT = "vn30-wp5-bank-host-release-v2"
METHOD = "wp5-analyst-forecast-v3.0-bank-isolated"
SCOPE_KEYS = ("ticker","securityId","exchange","sector","cutoff","universe")
RUBRICS = {"VAL-PRIMARY","VAL-RET","VAL-MOS"}

def cutoff_day(value):
    parsed = date.fromisoformat(value)
    require(parsed.isoformat() == value,"WP5_HOST_ISO_DATE_REQUIRED")
    return parsed

def authority(request, payload, executed_on):
    """Execution date comes from the trusted host clock, never the request."""
    purpose = request["purpose"]
    require(purpose in {"PROSPECTIVE_RESEARCH","RETROSPECTIVE_RESEARCH"}, "WP5_HOST_PIT_OR_PURPOSE_UNAUTHORIZED")
    require(payload["contract"] == CONTRACT and payload["version"] == METHOD
            and payload["scope"] == "BANK_RESEARCH_ONLY" and payload["noLegacyFallback"] is True,
            "WP5_HOST_ACTIVATION_SCOPE")
    effective = cutoff_day(payload["effectiveOn"])
    info = cutoff_day(request["cutoff"])
    require(executed_on >= effective,"WP5_HOST_ACTIVATION_NOT_YET_EFFECTIVE")
    require(info <= executed_on,"WP5_HOST_FUTURE_INFORMATION_CUTOFF")
    if info < effective or purpose == "RETROSPECTIVE_RESEARCH":
        require(purpose == "RETROSPECTIVE_RESEARCH","WP5_HOST_RETROSPECTIVE_PURPOSE_REQUIRED")
        exact = {key:request[key] for key in SCOPE_KEYS}
        require(any(row == exact for row in payload["retrospectiveScopes"]),
                "WP5_HOST_EXACT_RETROSPECTIVE_AUTHORIZATION_REQUIRED")
    return {"informationCutoff":info.isoformat(),"methodologyEffectiveOn":effective.isoformat(),
            "executedOn":executed_on.isoformat(),"purpose":purpose,
            "historicalMethodologyAvailable":effective <= info,"historicalPitEligible":False}

def pin(root, item):
    from hashlib import sha256
    require(isinstance(item,dict) and set(item)=={"path","sha256"},"WP5_HOST_EXACT_PIN_REQUIRED")
    path = (root/item["path"]).resolve()
    require(path.is_relative_to(root) and path.is_file(),"WP5_HOST_PIN_PATH")
    data = path.read_bytes()
    require(sha256(data).hexdigest()==item["sha256"],"WP5_HOST_PIN_MISMATCH")
    return path,data

def binding(root, request, release_pin, owner_key_pin, *, historical_pin=None, clock=None):
    """Host configuration holds the exact release and key pins, not Analyst input."""
    root = root.resolve()
    purpose = request["purpose"]
    if purpose == "HISTORICAL_REPLAY":
        file,_ = pin(root,historical_pin)
        return {"mode":"EXACT_HISTORICAL_REPLAY","module":str(file.relative_to(root))}
    require(purpose != "HISTORICAL_PIT","WP5_HOST_PIT_OR_PURPOSE_UNAUTHORIZED")
    if request["sector"] != "BANK":
        return {"mode":"EXISTING_SECTOR_DISPATCH"}
    require(release_pin is not None and owner_key_pin is not None,"WP5_HOST_SIGNED_ACTIVATION_AND_OWNER_TRUST_REQUIRED")
    _,body = pin(root,release_pin)
    release = json.loads(body)
    require(set(release)=={"payload","signature"},"WP5_HOST_SIGNED_ACTIVATION_REQUIRED")
    key,_ = pin(root,owner_key_pin)
    payload = release["payload"]
    verify_signature(key,payload,release["signature"])
    actual = clock() if clock is not None else datetime.now(ZoneInfo("Asia/Ho_Chi_Minh")).date()
    chronology = authority(request,payload,actual)
    _,registry_bytes = pin(root,payload["approvedPackage"])
    package = json.loads(registry_bytes)
    require(package["contract"]=="vn30-wp5-bank-release-qualification-package-v1"
            and package["prospectiveRouting"]["sector"]=="BANK",
            "WP5_HOST_APPROVED_PACKAGE_SCOPE")
    for item in [package["methodology"],*package["releasePins"],*payload["successorExecutables"]]:
        pin(root,item)
    require({MODULE,NATIVE} <= {row["path"] for row in package["releasePins"]}
            and any(item["path"]=="tools/scoring/wp5_bank_host.py" for item in payload["successorExecutables"]),
            "WP5_HOST_NATIVE_AND_CALLER_BINDING")
    return {"mode":"BANK_V30_ONLY","module":MODULE,"runner":NATIVE,"chronology":chronology}

def dispatch_native(request, packet, frozen_sources, *, release_pin, owner_key_pin):
    """Call the existing native executable on an authority-qualified BANK proposal."""
    bound = binding(ROOT,request,release_pin,owner_key_pin)
    require(bound["mode"]=="BANK_V30_ONLY","WP5_HOST_BANK_SCOPE_REQUIRED")
    require(packet["rubric"] in RUBRICS and packet["entry"]=="evaluateAnalystValuation"
            and packet["sector"]=="BANK" and all(packet["identity"].get(key)==request[key]
            for key in ("ticker","cutoff","securityId")),
            "WP5_HOST_PACKET_IDENTITY")
    refs = packet["refs"]
    require(len(refs)==len(set(refs)) and set(refs)==set(frozen_sources),"WP5_HOST_EVIDENCE_FREEZE_SCOPE")
    for ref,source in frozen_sources.items():
        require(source["ticker"] in (request["ticker"],"MARKET_CONTEXT")
                and cutoff_day(source["availableOn"]) <= cutoff_day(request["cutoff"]),
                "WP5_HOST_CUTOFF_EVIDENCE_REQUIRED")
        pin(ROOT,source["pin"])
    payload = {**packet,"modulePath":bound["module"],"proposalOnly":True}
    output = json.loads(subprocess.check_output(["node",bound["runner"]],
                                                input=json.dumps(payload),text=True,cwd=ROOT))
    require(output["status"]=="PROPOSED_ONLY" and output["rubricId"]==packet["rubric"],
            "WP5_HOST_NATIVE_PROPOSAL_REQUIRED")
    return {"native":output,"nativeHash":digest_json(output),"chronology":bound["chronology"],
            "status":"PROPOSED_ONLY","effectivePoints":None}


def prepare_company_from_trusted_fr(identity, registration, *, issuer, issuer_proof_pin):
    """Generalized BANK Prepare adapter. Formal release uses its separate authority."""
    require(identity.get("sector")=="BANK","WP5_HOST_COMPANY_BANK_REQUIRED")
    require(issuer is not None and issuer.get("profile")=="FR_COMPANY_ASSESSMENT",
            "FR_COMPANY_TRUSTED_ISSUER_REQUIRED")
    require(registration is not None and registration.get("profile")=="FR_COMPANY_ASSESSMENT",
            "FR_COMPANY_TRUSTED_EXECUTION_RECEIPT_REQUIRED")
    key,_ = pin(ROOT,issuer["publicKey"])
    _,proof = pin(ROOT,issuer_proof_pin)
    envelope = json.loads(proof)
    require(set(envelope)=={"payload","signature"},"FR_COMPANY_SIGNED_RECEIPT_REQUIRED")
    expected = {"contract":"vn30-fr-company-issuer-proof-v1","issuer":issuer["id"],
                "identity":registration["financialResearchIdentity"],
                "financialReporting":registration["financialReporting"]}
    require(envelope["payload"]==expected,"FR_COMPANY_ISSUER_PROOF_SCOPE")
    verify_signature(key,expected,envelope["signature"])
    from vn30_company_assessment_prepare import prepare_financial_profile

    return prepare_financial_profile(identity,registration)
