"""Exercise the actual shared intake and dispatcher in the retained disposable WS2 harness."""
from hashlib import sha256
from pathlib import Path
import sys

ROOT = Path.cwd()
FIXTURE = ROOT/"outputs/vn30-rollout/acceptance/mbb-2026-11-30/WP5_HISTORICAL_NORMALIZED_CANDIDATE"
sys.path[:0] = [str(ROOT),str(FIXTURE),str(ROOT/"tools/scoring"),
                str(ROOT/"skills/vn30-rollout-orchestrator/scripts")]

def verify_shared_host(context):
    import json
    import os
    from types import SimpleNamespace
    import subprocess
    from unittest.mock import patch

    from tools.maintenance.common import canonical_json, digest_json
    from tools.scoring import vn30_shared_production as shared
    from tools.scoring.vn30_lifecycle import auto_context
    store = context["store"]
    entry = context["entry"]
    key = context["reviewer_key"]
    private = context["private"]
    statuses = context["statuses"]

    def sign(body):
        return subprocess.check_output(["/usr/bin/openssl","dgst","-sha256","-sign",str(private)],
                                       input=canonical_json(body).encode())

    def failure(code, thunk):
        try:
            thunk()
        except ValueError as error:
            assert str(error) == code, (code,str(error))
        else:
            raise AssertionError(code)

    check_body = {
        "contract":shared.REVIEW,"reviewer":"CONTROLLED-INDEPENDENT","analyst":"CONTROLLED-ANALYST",
        "identity":context["identity"],"reviewerDecisionToSign":"ACCEPTED_WITH_LIMITATIONS",
        "rows":{r:{"kind":"RETAINED_CAMPAIGN_V2","proposalHash":context["selected"][r],
                   "points":context["proposals"][context["selected"][r]]["receipt"]["output"]["points"],
                   "weight":record["maximum"]} for r,record in context["matrix"].items()},
        "proposedRatedWeight":100,"proposalPoints":38,
    }
    path=context["directory"]/"review-payload.json"
    path.write_text(canonical_json(check_body))
    sig=context["directory"]/"detached.sig"
    sig.write_bytes(sign(check_body))

    proxy=current_pin(Path(shared.__file__))
    enrolled=entry | {"profile":"FR_COMPANY_ASSESSMENT","dispatcher":proxy,"frIssuer":"CONTROLLED-FR"}
    trust={
        "contract":shared.TRUST_CONTRACT,"active":True,"dispatcher":proxy,
        "reviewers":[{"id":"CONTROLLED-INDEPENDENT","active":True,"role":"INDEPENDENT_CIO",
                      "sectors":["BANK"],"publicKey":key}],
        "reviewSubjects":[digest_json(check_body)],
        "frIssuers":[{"id":"CONTROLLED-FR","active":True,"profile":"FR_COMPANY_ASSESSMENT",
                       "sectors":["BANK"],"publicKey":key}],
        "companyRegistrations":[enrolled],
    }
    with context["fixture_registry"](context["registry_pin"]):
        proof=shared.prepare_fr_signing_payload(trust,"TST",context["zero_cutoff"],entry["database"])
        assert proof["financialReporting"] == entry["financialReporting"]
        enrolled["issuerProof"]=store("shared-fixture-fr-proof.json",{"payload":proof,"signature":sign(proof).hex()})
        envelope=store("shared-fixture-trust.json",{"payload":trust,"signature":sign(trust).hex()})
        loaded=shared.trust_registry(ROOT/envelope["path"],envelope["sha256"],ROOT/key["path"],key["sha256"])
        checked=shared.review_intake(loaded,path,sig)
        assert checked["proposalCount"]==23 and checked["proposedPoints"]==38 and checked["effectivePoints"] is None
        prepared=shared.prepare_company(loaded,"TST",context["zero_cutoff"],entry["database"])
        assert prepared["ratedWeight"]==100 and prepared["companyAssessmentScore"] is None
        assert any(row["effectivePoints"] == 0 for row in prepared["candidate"]["rubrics"])
        failure("COMPANY_DATABASE_SCOPE",lambda:shared.prepare_company(loaded,"TST",context["zero_cutoff"],ROOT/"data/vn30.sqlite"))
        failure("FR_COMPANY_TRUSTED_EXECUTION_RECEIPT_REQUIRED",lambda:shared.prepare_company(loaded,"ALT",context["zero_cutoff"],entry["database"]))
        failure("FR_COMPANY_TRUSTED_ISSUER_REQUIRED",lambda:shared.prepare_company(loaded|{"frIssuers":[]},"TST",context["zero_cutoff"],entry["database"]))
        failure("VN30_INDEPENDENT_REVIEWER_UNREGISTERED",lambda:shared.review_intake(loaded|{"reviewers":[]},path,sig))
        failure("VN30_REVIEW_SUBJECT_UNREGISTERED",lambda:shared.review_intake(loaded|{"reviewSubjects":[]},path,sig))
        sig.write_bytes(b"invalid")
        failure("INVALID_OWNER_PROVENANCE",lambda:shared.review_intake(loaded,path,sig))
        altered=loaded | {"companyRegistrations":[enrolled|{"issuerProof":store("bad-fr-proof.json",{"payload":proof,"signature":"00"})}]}
        failure("INVALID_OWNER_PROVENANCE",lambda:shared.prepare_company(altered,"TST",context["zero_cutoff"],entry["database"]))
        statuses["sharedProductionCandidate"]={"signedReviewer":checked["status"],
          "signedFrIssuer":"VERIFIED","generalizedCompanyPrepare":prepared["status"],
          "acceptedRatedWeight":prepared["ratedWeight"],"effectiveZeroRetained":True,
          "blocked":["wrong destination","unregistered ticker","missing issuer","unregistered reviewer",
                     "unregistered subject","invalid reviewer signature","invalid issuer signature"]}
    # The fixture key is used only to test trust-directory discovery. No grant
    # enrollment is inferred from successful discovery or an empty store.
    operator=context["directory"]/"operator-discovery"
    operator.mkdir(mode=0o700)
    (operator/"owner-public.pem").write_bytes((ROOT/key["path"]).read_bytes())
    report={}
    with patch.dict(os.environ,{"VN30_OPERATOR_STORE":str(operator),"VN30_DELEGATION_EXECUTOR":"controlled-executor"}):
        found,executor,_=auto_context(SimpleNamespace(isolated_operator_store=None,isolated_executor=None),report,None)
    assert found.directory==operator and executor=="controlled-executor"
    assert report["delegationResolution"]["status"]=="AWAITING_QUALIFIED_STAGE_SUBJECT"
    statuses["operatorDiscovery"]=report["delegationResolution"]["status"]


def current_pin(path):
    return {"path":str(path.relative_to(ROOT)),"sha256":sha256(path.read_bytes()).hexdigest()}


if __name__ == "__main__":
    # Reuse the retained isolated fixture, not its sealed on-disk receipt.
    harness=FIXTURE/"run_ws2.py"
    text=harness.read_text()
    checkpoint='    with fixture_registry(registry_pin):\n        payload=reviewed_card(entry,check_formal=False)'
    replacement='    verify_shared_host(locals())\n'+checkpoint
    sealed='(here/"WS2_CONTINUOUS_RECEIPT.json").write_text(json.dumps(statuses,ensure_ascii=False,indent=2)+"\\n")'
    assert text.count(checkpoint)==1 and text.count(sealed)==1
    text=text.replace(checkpoint,replacement).replace(sealed,'')
    exec(compile(text,str(harness),"exec"),{"__file__":str(harness),"verify_shared_host":verify_shared_host})
