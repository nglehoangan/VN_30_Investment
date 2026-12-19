"""Host-level signature, scope and chronology regression on disposable keys."""
import json
from datetime import date
from hashlib import sha256
from pathlib import Path
import subprocess
import sys
from tempfile import TemporaryDirectory

ROOT = Path.cwd()
sys.path.insert(0,str(ROOT))
from tools.maintenance.common import canonical_json
from tools.scoring.wp5_bank_host import CONTRACT, METHOD, MODULE, NATIVE, binding, prepare_company_from_trusted_fr

def failure(code, thunk):
    try:
        thunk()
    except ValueError as error:
        assert str(error)==code, (code,str(error))
    else:
        raise AssertionError(code)

with TemporaryDirectory(prefix="wp5-host-test-") as folder:
    root = Path(folder)
    key = root/"fixture-private.pem"
    subprocess.run(["/usr/bin/openssl","genpkey","-algorithm","RSA","-pkeyopt","rsa_keygen_bits:2048","-out",str(key)],
                   check=True,capture_output=True)
    def put(name,data):
        target = root/name
        target.parent.mkdir(parents=True,exist_ok=True)
        target.write_bytes(data)
        return {"path":name,"sha256":sha256(data).hexdigest()}
    def artifact(path):
        return put(path,(ROOT/path).read_bytes())
    pub = put("fixture-public.pem",subprocess.check_output(["/usr/bin/openssl","pkey","-in",str(key),"-pubout"]))
    package = {"contract":"vn30-wp5-bank-release-qualification-package-v1",
        "prospectiveRouting":{"sector":"BANK"},"methodology":artifact("docs/03 SCORING/WP5_ANALYST_FORECAST_METHODOLOGY_v3.0.md"),
        "releasePins":[artifact(MODULE),artifact(NATIVE)]}
    package_pin = put("package.json",canonical_json(package).encode())
    identity = {"ticker":"TST","securityId":"FIXTURE","exchange":"HOSE","sector":"BANK","cutoff":"2026-11-30",
                "universe":{"version":"FIXTURE"}}
    payload = {"contract":CONTRACT,"scope":"BANK_RESEARCH_ONLY","version":METHOD,"noLegacyFallback":True,
               "approvedPackage":package_pin,"effectiveOn":"2026-12-14","retrospectiveScopes":[identity],
               "successorExecutables":[artifact("tools/scoring/wp5_bank_host.py")]}
    def signed(body,name):
        message = canonical_json(body).encode()
        signature = subprocess.check_output(["/usr/bin/openssl","dgst","-sha256","-sign",str(key)],input=message).hex()
        return put(name,canonical_json({"payload":body,"signature":signature}).encode())
    release = signed(payload,"release.json")
    historical=put("fixture-past-module.ts",b"retained historical byte fixture")
    retrospective = identity | {"purpose":"RETROSPECTIVE_RESEARCH"}
    def select(req=retrospective, signed_pin=release, day="2026-12-15"):
        return binding(root,req,signed_pin,pub,historical_pin=historical,clock=lambda:date.fromisoformat(day))
    selected = select()
    assert selected["mode"]=="BANK_V30_ONLY" and selected["module"]==MODULE
    assert selected["chronology"]=={"purpose":"RETROSPECTIVE_RESEARCH",
        "informationCutoff":"2026-11-30","methodologyEffectiveOn":"2026-12-14",
        "executedOn":"2026-12-15","historicalMethodologyAvailable":False,"historicalPitEligible":False}
    assert select(identity|{"purpose":"PROSPECTIVE_RESEARCH","cutoff":"2026-12-14"})["mode"]=="BANK_V30_ONLY"
    assert select(identity|{"purpose":"HISTORICAL_REPLAY"})["module"]==historical["path"]
    assert select(identity|{"purpose":"PROSPECTIVE_RESEARCH","sector":"TECHNOLOGY"})["mode"]=="EXISTING_SECTOR_DISPATCH"
    failure("WP5_HOST_PIT_OR_PURPOSE_UNAUTHORIZED",lambda:select(retrospective|{"purpose":"HISTORICAL_PIT"}))
    failure("WP5_HOST_RETROSPECTIVE_PURPOSE_REQUIRED",lambda:select(retrospective|{"purpose":"PROSPECTIVE_RESEARCH"}))
    failure("WP5_HOST_EXACT_RETROSPECTIVE_AUTHORIZATION_REQUIRED",lambda:select(retrospective|{"securityId":"WRONG"}))
    failure("WP5_HOST_ACTIVATION_NOT_YET_EFFECTIVE",lambda:select(day="2026-12-13"))
    failure("WP5_HOST_FUTURE_INFORMATION_CUTOFF",lambda:select(retrospective|{"cutoff":"2026-12-16"}))
    failure("WP5_HOST_SIGNED_ACTIVATION_AND_OWNER_TRUST_REQUIRED",lambda:select(signed_pin=None))
    fallback = signed(payload|{"noLegacyFallback":False},"fallback.json")
    failure("WP5_HOST_ACTIVATION_SCOPE",lambda:select(signed_pin=fallback))
    bad=put("bad.json",canonical_json({"payload":payload,"signature":"00"}).encode())
    failure("INVALID_OWNER_PROVENANCE",lambda:select(signed_pin=bad))
    (root/MODULE).write_bytes(b"drift")
    failure("WP5_HOST_PIN_MISMATCH",select)
    failure("FR_COMPANY_TRUSTED_ISSUER_REQUIRED",lambda:prepare_company_from_trusted_fr(
        identity,None,issuer=None,issuer_proof_pin=None))
    failure("FR_COMPANY_TRUSTED_EXECUTION_RECEIPT_REQUIRED",lambda:prepare_company_from_trusted_fr(
        identity,None,issuer={"profile":"FR_COMPANY_ASSESSMENT"},issuer_proof_pin=None))
print("16 host chronology and authority checks passed.")
