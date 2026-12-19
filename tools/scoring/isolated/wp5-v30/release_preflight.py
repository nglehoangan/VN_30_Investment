"""Prospective host binding for BANK WP5. This module has no activation or write API."""
from datetime import date
from hashlib import sha256
import json
from pathlib import Path

from tools.scoring.annual_reassessment import require_financial_execution
from tools.scoring.delegated_approval import require, verify_signature

ENGINE = "tools/scoring/isolated/wp5-v30/valuation-research-v20-campaign.ts"
RESEARCH_RUNNER = "tools/scoring/vn30_wr01_native.mjs"
BANK_VERSION = "wp5-analyst-forecast-v3.0-bank-isolated"
RELEASE_CONTRACT = "vn30-wp5-bank-prospective-release-v1"

def pinned(root, pin):
    require(isinstance(pin,dict) and set(pin)=={"path","sha256"}, "WP5_RELEASE_PIN_REQUIRED")
    root = root.resolve()
    path = (root/pin["path"]).resolve()
    require(path.is_relative_to(root) and path.is_file(), "WP5_RELEASE_PIN_PATH")
    data = path.read_bytes()
    require(sha256(data).hexdigest()==pin["sha256"], "WP5_RELEASE_PIN_MISMATCH")
    return path,data

def select_wp5(root, request, registration, history_pin, *, owner_public_key_pin):
    """Caller supplies pins from its trusted registries, never from an Analyst payload."""
    purpose = request["purpose"]
    if purpose == "HISTORICAL_REPLAY":
        path,_ = pinned(root,history_pin)
        return {"mode":"EXACT_HISTORICAL_REPLAY","module":str(path.relative_to(root.resolve()))}
    if request["sector"] != "BANK":
        return {"mode":"EXISTING_SECTOR_DISPATCH"}
    require(purpose == "PROSPECTIVE_RESEARCH", "WP5_BANK_PURPOSE_UNQUALIFIED")
    require(registration is not None, "WP5_BANK_V30_ACTIVATION_REQUIRED")
    _,raw = pinned(root,registration)
    entry = json.loads(raw)
    require(set(entry)=={"payload","signature"}, "WP5_OWNER_SIGNED_RELEASE_REQUIRED")
    payload = entry["payload"]
    require(payload.get("contract")==RELEASE_CONTRACT and payload.get("scope")=="BANK_PROSPECTIVE_RESEARCH"
            and payload.get("version")==BANK_VERSION and payload.get("noLegacyFallback") is True,
            "WP5_BANK_RELEASE_SCOPE")
    key,_ = pinned(root,owner_public_key_pin)
    verify_signature(key,payload,entry["signature"])
    require(date.fromisoformat(payload["effectiveOn"]) <= date.fromisoformat(request["cutoff"]),
            "WP5_BANK_RELEASE_NOT_EFFECTIVE")
    code = {item["path"]:item for item in payload["executables"]}
    require(len(code)==len(payload["executables"]) and {ENGINE,RESEARCH_RUNNER,
            "tools/scoring/isolated/wp5-v30/valuation-research-v11.ts",
            "tools/scoring/isolated/wp5-v30/valuation-research-v12.ts",
            "tools/scoring/isolated/wp5-v30/forecast-policy.ts",
            "src/domain/current-scoring/valuation-research.ts",
            "src/domain/scoring/methodology.ts"} <= code.keys(), "WP5_RELEASE_INCOMPLETE_EXECUTABLES")
    for item in [payload["methodology"],*code.values()]:
        pinned(root,item)
    return {"mode":"BANK_V30_ONLY","module":ENGINE,"runner":RESEARCH_RUNNER,"effectiveScoresAllowed":False}

def verify_trusted_fr(root, identity, receipt, envelope_pin, trusted_issuer):
    """Verify trusted host issuer signature before calling the existing FR verifier."""
    require(trusted_issuer is not None and trusted_issuer.get("profile")=="FR_COMPANY_ASSESSMENT",
            "FR_COMPANY_TRUSTED_ISSUER_REQUIRED")
    key,_ = pinned(root,trusted_issuer["publicKey"])
    _,data = pinned(root,envelope_pin)
    envelope = json.loads(data)
    require(set(envelope)=={"payload","signature"}, "FR_COMPANY_SIGNED_RECEIPT_REQUIRED")
    expected = {"contract":"vn30-fr-company-issuer-proof-v1","issuer":trusted_issuer["id"],
                "identity":identity,"financialReporting":receipt}
    require(envelope["payload"]==expected,"FR_COMPANY_ISSUER_PROOF_SCOPE")
    verify_signature(key,expected,envelope["signature"])
    pinned(root,receipt)
    return require_financial_execution(identity,receipt)
