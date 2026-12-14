"""Disposable signature and dispatch checks. No issuer or reviewer enrollment."""
from hashlib import sha256
import json
from pathlib import Path
import subprocess
import sys
from tempfile import TemporaryDirectory

ROOT = Path.cwd()
sys.path.insert(0,str(ROOT))
from tools.maintenance.common import canonical_json
from release_preflight import BANK_VERSION, ENGINE, RELEASE_CONTRACT, select_wp5, verify_trusted_fr

def write(root, name, text):
    path = root/name
    path.parent.mkdir(parents=True,exist_ok=True)
    path.write_bytes(text)
    return {"path":name,"sha256":sha256(text).hexdigest()}

def rejected(expected, call):
    try:
        call()
    except ValueError as error:
        assert str(error)==expected, (expected,str(error))
    else:
        raise AssertionError(expected)

def sign(key,payload):
    return subprocess.check_output(["/usr/bin/openssl","dgst","-sha256","-sign",str(key)],
                                   input=canonical_json(payload).encode()).hex()

with TemporaryDirectory(prefix="wp5-v30-controlled-host-") as work:
    root = Path(work)
    private = root/"disposable.pem"
    subprocess.run(["/usr/bin/openssl","genpkey","-algorithm","RSA","-pkeyopt","rsa_keygen_bits:2048","-out",str(private)],
                   check=True,capture_output=True)
    key = write(root,"fixture-public.pem",subprocess.check_output(["/usr/bin/openssl","pkey","-in",str(private),"-pubout"]))
    old = write(root,"fixture-history.ts",b"historical replay marker")
    paths = (ENGINE,"tools/scoring/vn30_wr01_native.mjs",
             "tools/scoring/isolated/wp5-v30/valuation-research-v11.ts",
             "tools/scoring/isolated/wp5-v30/valuation-research-v12.ts",
             "tools/scoring/isolated/wp5-v30/forecast-policy.ts",
             "src/domain/current-scoring/valuation-research.ts","src/domain/scoring/methodology.ts")
    release = {"contract":RELEASE_CONTRACT,"scope":"BANK_PROSPECTIVE_RESEARCH","version":BANK_VERSION,
               "noLegacyFallback":True,"effectiveOn":"2027-01-01",
               "methodology":write(root,"methodology.md",b"controlled"),
               "executables":[write(root,p,(ROOT/p).read_bytes()) for p in paths]}
    envelope = {"payload":release,"signature":sign(private,release)}
    registered = write(root,"fixture-release.json",canonical_json(envelope).encode())
    request = {"sector":"BANK","purpose":"PROSPECTIVE_RESEARCH","cutoff":"2027-01-01"}
    select = lambda req=request,reg=registered:select_wp5(root,req,reg,old,owner_public_key_pin=key)
    assert select()["mode"]=="BANK_V30_ONLY"
    assert not select()["effectiveScoresAllowed"]
    assert select(request | {"purpose":"HISTORICAL_REPLAY"})["module"]==old["path"]
    assert select(request | {"sector":"TECHNOLOGY"})["mode"]=="EXISTING_SECTOR_DISPATCH"
    rejected("WP5_BANK_V30_ACTIVATION_REQUIRED",lambda:select(reg=None))
    rejected("WP5_BANK_RELEASE_NOT_EFFECTIVE",lambda:select(request | {"cutoff":"2026-12-31"}))
    invalid = write(root,"invalid.json",canonical_json(envelope | {"signature":"00"}).encode())
    rejected("INVALID_OWNER_PROVENANCE",lambda:select(reg=invalid))
    (root/ENGINE).write_text("tampered selector")
    rejected("WP5_RELEASE_PIN_MISMATCH",select)
    no_fallback = release | {"noLegacyFallback":False}
    bad_scope=write(root,"legacy-fallback.json",canonical_json({"payload":no_fallback,
                    "signature":sign(private,no_fallback)}).encode())
    rejected("WP5_BANK_RELEASE_SCOPE",lambda:select(reg=bad_scope))
    issuer={"id":"DISPOSABLE-FIXTURE","profile":"FR_COMPANY_ASSESSMENT","publicKey":key}
    identity={"ticker":"TST","cutoff":"2026-11-30"}
    receipt={"path":"missing-fr.json","sha256":"ab"*32}
    claim={"contract":"vn30-fr-company-issuer-proof-v1","issuer":issuer["id"],
           "identity":identity,"financialReporting":receipt}
    signed=write(root,"proof.json",canonical_json({"payload":claim,"signature":sign(private,claim)}).encode())
    rejected("FR_COMPANY_TRUSTED_ISSUER_REQUIRED",lambda:verify_trusted_fr(root,identity,receipt,signed,None))
    rejected("FR_COMPANY_ISSUER_PROOF_SCOPE",lambda:verify_trusted_fr(root,identity|{"ticker":"ALT"},receipt,signed,issuer))
    rejected("WP5_RELEASE_PIN_PATH",lambda:verify_trusted_fr(root,identity,receipt,signed,issuer))
print("12 disposable authority and routing checks passed.")
