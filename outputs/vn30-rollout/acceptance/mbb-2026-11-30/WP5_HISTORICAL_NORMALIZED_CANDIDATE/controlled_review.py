"""Consume actual controlled native outputs with the existing review and FR services."""
from pathlib import Path
from tempfile import TemporaryDirectory
import json,subprocess,sys
root=Path.cwd()
sys.path[:0]=[str(root),str(root/"skills/vn30-rollout-orchestrator/scripts")]
from tools.maintenance.common import atomic_json, canonical_json, digest_json, sha256_file
from tools.scoring import vn30_campaign_review as campaign
from tools.scoring import vn30_research_worker as worker
from tools.scoring.annual_reassessment import execute_financial_reporting,require_financial_execution
here=Path(__file__).resolve().parent
data=json.loads((here/"CONTROLLED_NATIVE.json").read_bytes())
matrix={r["rubric"]:r for r in worker.read(worker.DIRECTORY/"VN30_23_RUBRIC_ASSESSMENT_MATRIX.json")["rubrics"]}
identity={"ticker":"TEST","sector":"BANK","cutoff":"2026-11-30"}
pin={"path":"CONTROLLED_ONLY","sha256":digest_json(identity)}
grant={"identity":identity,"analyst":"Test Analyst","reviewer":"Test Reviewer"}
statuses={}
with TemporaryDirectory(dir=here) as scratch:
    scratch=Path(scratch)
    private=scratch/"review-fixture-private.pem"
    public=scratch/"review-fixture-public.pem"
    subprocess.run(["openssl","genrsa","-out",str(private),"2048"],capture_output=True,check=True)
    subprocess.run(["openssl","rsa","-in",str(private),"-pubout","-out",str(public)],capture_output=True,check=True)
    key={"path":str(public.relative_to(root)),"sha256":sha256_file(public)}
    selected={}
    for rubric,row in data.items():
        out=row["native"]
        proposal={"contract":"vn30-wr01-native-proposal-v2","authorization":pin,"identity":identity,
                  "status":"PROPOSED_ONLY","rubric":rubric,"evidence":{"fixture":{}},"retained":{},
                  "receipt":{"status":"NATIVE_PROPOSED_NUMERIC","output":out,"outputHash":digest_json(out)}}
        selected[rubric]=digest_json(proposal)
        atomic_json(scratch/("proposal-"+selected[rubric]+".json"),proposal)
    inventory=campaign.proposal_inventory(scratch,pin,grant,matrix)
    body={"contract":"vn30-wr01-campaign-review-v2","authorization":pin["sha256"],"identity":identity,
          "author":grant["reviewer"],"rows":{
           r:dict(proposalHash=h,disposition=campaign.ACCEPTED,
                  checks={k:{"statement":"Controlled example only.","refs":["fixture"]} for k in worker.CHECKS},
                  blockers=[]) for r,h in selected.items()}}
    sig=subprocess.run(["openssl","dgst","-sha256","-sign",str(private)],input=canonical_json(body).encode(),
                       capture_output=True,check=True).stdout.hex()
    env={"payload":body,"sha256":digest_json(body),"signature":sig}
    try:
        campaign.verify_review(env | {"signature":"00"},key,pin,grant,inventory)
    except ValueError as exc:
        statuses["invalidSignatureRejected"]=str(exc)
    else:
        raise AssertionError("invalid signature accepted")
    review=campaign.verify_review(env,key,pin,grant,inventory)
    accepted=campaign.consolidate(pin,grant,matrix,inventory,selected,review["rows"])
    assert accepted["acceptedPoints"]==4 and accepted["acceptedWeight"]==20 and accepted["fullResearchScore"] is None
    statuses["isolatedSignedReview"]={k:accepted[k] for k in ("status","acceptedPoints","acceptedWeight","fullResearchScore","publicationAuthorized")}
    selected_rows=[dict(id=h,ticker="TEST",sector="BANK",rubric=r,cutoff=identity["cutoff"],acceptedOn=identity["cutoff"],
                       expiresOn="2027-05-01",status="CONFIRMED_CURRENT",points=inventory[h]["receipt"]["output"]["points"],
                       methodology="CONTROLLED_HNV_FIXTURE",evidence=h,review=digest_json(body))
                   for r,h in selected.items()]
    plan={"blocker":None,"baseline":"2026-03-10","checkpoints":[{"date":day,"kind":"BASELINE" if i==0 else "DISCLOSURE",
                                         "events":[],"rubrics":list(matrix) if i==0 else list(selected)}
                                      for i,day in enumerate(["2026-03-10","2026-04-30","2026-11-30"])]}
    result=execute_financial_reporting(identity | {"referenceDate":identity["cutoff"]},plan,prior=lambda *_:(),
         assess=lambda r,c,*_:next((row for row in selected_rows if row["rubric"]==r and row["cutoff"]==c["date"]),None),
         verified=lambda row,r,at: review["rows"].get(r,{}).get("proposalHash")==row["evidence"] and row["review"]==digest_json(body),
         applicable=lambda *_:"APPLICABLE",checkpoint=lambda *_:None)
    statuses["isolatedFR"]=[{"rubric":row["rubric"],"points":row["effective"]["original"]["points"]}
                            for row in result["rows"] if row["effective"]]
    assert {x["rubric"]:x["points"] for x in statuses["isolatedFR"]}=={"VAL-PRIMARY":4,"VAL-RET":0,"VAL-MOS":0}
    try:
        require_financial_execution(identity,None)
    except ValueError as exc:
        statuses["absentTrustedReceiptRejected"]=str(exc)
(here/"CONTROLLED_REVIEW_FR.json").write_text(json.dumps(statuses,indent=2)+"\n")
print(statuses)
