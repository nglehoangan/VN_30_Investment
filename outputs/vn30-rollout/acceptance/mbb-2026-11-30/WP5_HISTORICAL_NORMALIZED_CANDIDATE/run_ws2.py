"""End-to-end approved-boundary rehearsal with expressly disposable authority."""
from pathlib import Path
from contextlib import closing
from tempfile import TemporaryDirectory
import json,subprocess,sqlite3,sys,os
from ws2_isolated_host import (ROOT,PROFILE,PURPOSE,fixture_registry,reviewed_card,storage_qualification,
                               require_financial_execution,FinancialNativeAdapter,file_digest,digest,canonical,release,worker)
from tools.scoring import vn30_campaign_review as campaign
from tools.scoring.annual_reassessment import financial_reporting_plan,execute_financial_reporting
from tools.maintenance.common import canonical_json

here=Path(__file__).resolve().parent
base=here.parent
zero_cutoff="2026-11-30"
identity={"ticker":"TST","cutoff":zero_cutoff,"sector":"BANK",
          "securityId":"00000000-0000-4000-8000-000000000021",
          "methodology":"HNV_CONTROLLED_FIXTURE_ONLY","universe":{"version":"ISOLATED_FIXTURE"}}
fixture_notes="Disposable host only; no production authorization or issuer assessment."
native_receipts=json.loads((here/"WS2_NATIVE_RECEIPTS.json").read_bytes())
prior=json.loads((base/"MBB_NOVEMBER_FINAL_CONSOLIDATION/CONSOLIDATED_ASSESSMENT.json").read_bytes())["rows"]
matrix={r["rubric"]:r for r in worker.read(worker.DIRECTORY/"VN30_23_RUBRIC_ASSESSMENT_MATRIX.json")["rubrics"]}
assert len(matrix)==23
statuses={}
with TemporaryDirectory(dir=here,prefix=".ws2-fixture-") as tmp:
    directory=Path(tmp)
    def store(name,obj):
        p=directory/name
        p.write_text(obj if isinstance(obj,str) else json.dumps(obj,ensure_ascii=False,sort_keys=True)+"\n")
        return release.ca.source_pin(p)
    def expected_failure(name,fn,code):
        try: fn()
        except ValueError as exc:
            assert str(exc)==code,(name,str(exc))
            statuses[name]=str(exc)
        else: raise AssertionError(name)
    private=directory/"fixture-private.pem"
    public=directory/"fixture-public.pem"
    subprocess.run(["openssl","genrsa","-out",str(private),"2048"],capture_output=True,check=True)
    subprocess.run(["openssl","rsa","-in",str(private),"-pubout","-out",str(public)],capture_output=True,check=True)
    reviewer_key=release.ca.source_pin(public)
    grant=dict(identity=identity,contract=worker.CAMPAIGN,status="OWNER_AUTHORIZED",
               analyst="Isolated Fixture Analyst",reviewer="Isolated Fixture Independent Reviewer")
    grant_pin=store("grant.json",grant)
    selected={}
    proposal_pins={}
    proposals={}
    for rubric in matrix:
        if rubric in native_receipts:
            output=native_receipts[rubric]["native"]
            assert output["points"] in (0,4)
            assert native_receipts[rubric]["input"]["identity"]["ticker"]==identity["ticker"]
            origin={"controlledNative":"WS2_NATIVE_RECEIPTS.json","digest":digest(output),"inputHash":digest(native_receipts[rubric]["input"])}
        else:
            row=prior[rubric]
            origin={"retainedFixtureSeed":row["proposalHash"],"status":"COPIED_AS_SYNTHETIC_CONTROL_ONLY"}
            output={"rubricId":rubric,"points":row["points"],"band":row["band"],"route":row["route"]}
        proposal={"contract":"vn30-wr01-native-proposal-v2","identity":identity,"authorization":grant_pin,
                  "status":"PROPOSED_ONLY","rubric":rubric,"retained":{},"evidence":{"fixture":origin},
                  "receipt":{"status":"NATIVE_PROPOSED_NUMERIC","output":output,"outputHash":digest(output)}}
        sha=digest(proposal)
        selected[rubric]=sha
        proposal_pins[rubric]=store("proposal-"+sha+".json",proposal)
        proposals[sha]=proposal
    body={"contract":"vn30-wr01-campaign-review-v2","authorization":grant_pin["sha256"],"identity":identity,
          "author":grant["reviewer"],"rows":{r:dict(proposalHash=h,disposition=campaign.ACCEPTED,blockers=[],
           checks={key:{"statement":fixture_notes,"refs":["fixture"]} for key in worker.CHECKS}) for r,h in selected.items()}}
    signature=subprocess.run(["openssl","dgst","-sha256","-sign",str(private)],
        input=canonical_json(body).encode(),capture_output=True,check=True).stdout.hex()
    envelope={"payload":body,"sha256":digest(body),"signature":signature}
    expected_failure("invalidSignature",lambda:campaign.verify_review(envelope|{"signature":"00"},reviewer_key,grant_pin,grant,proposals),"INVALID_OWNER_PROVENANCE")
    review_pin=store("signed-research-review.json",envelope)
    verified=campaign.verify_review(envelope,reviewer_key,grant_pin,grant,proposals)
    assessment=campaign.consolidate(grant_pin,grant,matrix,proposals,selected,verified["rows"])
    assert assessment["fullResearchScore"]==38 and assessment["acceptedWeight"]==100
    accepted_path=store("complete-research-acceptance.json",assessment)
    acceptance_pins=[]
    bindings={}
    for rubric,proposal_pin in proposal_pins.items():
        acceptance_pins.append(store(f"accepted-{rubric}.json",{
            "status":"ACCEPTED_RESEARCH_ONLY","acceptedOn":zero_cutoff,"expiresOn":"2027-05-01",
            "identity":{k:identity[k] for k in ("ticker","sector","securityId")},
            "rubric":rubric,"proposal":proposal_pin,"review":review_pin,"signedProposals":list(proposal_pins.values())}))
        bindings[rubric]=[dict(acceptance=acceptance_pins[-1],proposal=proposal_pin,review=review_pin,signedProposals=list(proposal_pins.values()))]
    registry_pin=store("disposable-authorized-registry.json",{"grants":[grant_pin],
        "reviewerKeys":{grant_pin["sha256"]:reviewer_key},"financialPredecessorAcceptances":acceptance_pins})
    index={"ticker":"TST","sector":"BANK","cutoff":zero_cutoff,"events":[
        {"id":"FIXTURE-ANNUAL","kind":"ANNUAL","periodEnd":"2026-09-30","publishedOn":zero_cutoff,
         "qualified":True,"source":"disposable fixture","dependencies":["earnings","price"]}]}
    index_pin=store("disclosure-index.json",index)
    bundle_pin=store("native-bundle.json",{"identity":identity,"contract":"vn30-fr-native-inputs-v1",
        "indexHash":digest(index),"analyst":grant["analyst"],"inputs":{},"acceptedPredecessors":bindings,"disclosureIndex":index_pin})
    request={**identity,"referenceDate":zero_cutoff}
    plan=financial_reporting_plan(request,index)
    with fixture_registry(registry_pin):
        adapter=FinancialNativeAdapter({"request":request},bundle_pin)
        trace=execute_financial_reporting(request,plan,prior=adapter.prior,assess=adapter.assess,
                 verified=adapter.verified,applicable=adapter.applicable,checkpoint=lambda *_:None)
    trace["nativeBundle"]=bundle_pin
    assert trace["coverage"]["CONFIRMED_CURRENT"]=={"count":23,"weight":100,"points":38}, (trace["coverage"], adapter.history_errors)
    record={"contract":"vn30-fr-native-execution-v1","identity":identity,"index":index_pin,"trace":trace}
    receipt_pin=store("trusted-fixture-fr-execution.json",record)
    assert require_financial_execution(identity,receipt_pin)==trace
    expected_failure("missingReceipt",lambda:require_financial_execution(identity,None),"FR_EXECUTION_RECEIPT_REQUIRED")
    expected_failure("wrongIdentity",lambda:require_financial_execution(identity|{"ticker":"BAD"},receipt_pin),"FR_EXECUTION_RECEIPT_SCOPE")
    wrong=json.loads(json.dumps(record))
    wrong["trace"]["checkpoints"][0]["predecessor"]="incorrect"
    wrong_pin=store("wrong-lineage.json",wrong)
    expected_failure("wrongLineage",lambda:require_financial_execution(identity,wrong_pin),"FR_EXECUTION_RECEIPT_LINEAGE")
    later_index={**index,"cutoff":"2027-06-01","events":[*index["events"]]}
    later_request={**request,"referenceDate":"2027-06-01"}
    later_plan=financial_reporting_plan(later_request,later_index)
    with fixture_registry(registry_pin):
        expired=execute_financial_reporting(later_request,later_plan,prior=adapter.prior,assess=adapter.assess,
                   verified=adapter.verified,applicable=adapter.applicable,checkpoint=lambda *_:None)
    assert expired["coverage"]["INHERITED"]["count"]==0
    assert all(row["historicalApplicability"][0]["reason"]=="EXPIRED_OR_UNVERIFIED" for row in expired["rows"])
    statuses["historicalExpiry"]=expired["coverage"]
    statuses["coverage"]=trace["coverage"]
    db=directory/"trial.sqlite"
    with closing(release.open_db(ROOT/"data/vn30.sqlite")) as src, closing(sqlite3.connect(db)) as target:
        src.backup(target)
    company_identity=identity|{"purpose":PURPOSE,"universeVersion":"ISOLATED_FIXTURE"}
    policy=store("test-host-boundary.txt",fixture_notes)
    entry={"profile":PROFILE,"database":str(db),"scratch":str(directory),"identity":company_identity,
           "financialResearchIdentity":identity,"financialReporting":receipt_pin,
           "fixtureRegistry":registry_pin,"researchReview":review_pin,"receiptPolicy":policy}
    with fixture_registry(registry_pin):
        payload=reviewed_card(entry,check_formal=False)
    payload_hash=digest(payload)
    at=release.now().isoformat()
    review={"scope":PROFILE,"candidateHash":payload["candidateHash"],"financialReporting":receipt_pin,
            "researchReview":review_pin,"approvedBy":"Isolated Fixture Formal Reviewer"}
    formal_sig=subprocess.run(["openssl","dgst","-sha256","-sign",str(private)],
        input=canonical_json(review).encode(),capture_output=True,check=True).stdout.hex()
    entry["formalReviewerKey"]=reviewer_key
    entry["formalReview"]=store("formal-review.json",{"payload":review,"sha256":digest(review),"signature":formal_sig})
    def owner(name,contract,statement,**fields):
        return store(name+".json",{"contract":contract,"ownerAuthority":"PROJECT_OWNER","statement":statement,
            "recordedAt":at,"ownerSource":store(name+".txt",fixture_notes+"\n"+statement),**fields})
    entry["executableAuthority"]=owner("materialize-authority","company-assessment-executable-owner-v1",
       f"Approve isolated FR Company materialization {payload_hash} and review {digest(review)}",payloadHash=payload_hash)
    with storage_qualification(entry):
        card=release.qualify(entry)
        assert card["companyAssessmentScore"]==38
        material=release.materialize(entry,db)
        assert release.materialize(entry,db)==material
        expected_failure("unauthorizedPublication",lambda:release.publish(entry,db),"COMPANY_EXACT_PUBLICATION_APPROVAL_REQUIRED")
        pub_subject=release.release_subject(card)
        entry["publicationAuthority"]=owner("publish-authority","company-assessment-publication-owner-v1",
            f"Approve company assessment READ and PUBLISH {digest(pub_subject)} for {PURPOSE}",
            subject=pub_subject,permissions=["READ","PUBLISH"],database=str(db))
        published=release.publish(entry,db)
        assert release.publish(entry,db)==published
        result=release.published(entry,db)
        assert result["publicationHash"]==published["publicationHash"]
    config=Path(store("trusted-test-host-config.json",entry)["path"])
    overlay=directory/"app-host"
    shimdir=overlay/"tools/scoring"
    shimdir.mkdir(parents=True)
    shim=shimdir/"vn30_company_assessment_release.py"
    shim.write_text(
       "import argparse,json,sys\n"
       f"sys.path.insert(0,{str(here)!r})\n"
       "from ws2_isolated_host import fixture_read\n"
       "p=argparse.ArgumentParser(); p.add_argument('--mode',choices=['read'],required=True)\n"
       "p.add_argument('--ticker',required=True); p.add_argument('--database',required=True)\n"
       "a=p.parse_args()\n"
       f"print(json.dumps(fixture_read({str(ROOT/config)!r},a.ticker,a.database)))\n")
    completed=subprocess.run(["node",str(here/"ws2_application_readback.mjs"),str(overlay),str(ROOT/config)],
                             cwd=ROOT,text=True,capture_output=True,check=True)
    app=json.loads(completed.stdout)
    assert app["body"]==result
    sqlite=release.open_db(db)
    try:
        assert sqlite.execute("SELECT count(*) FROM current_score_artifact WHERE id=?",(card["id"],)).fetchone()==(1,)
        assert sqlite.execute("SELECT count(*) FROM analytical_artifact WHERE id=?",(card["id"],)).fetchone()==(1,)
    finally:
        sqlite.close()
    statuses.update({"prepareSubject":payload,"trustedReceiptHash":receipt_pin["sha256"],
       "completeResearchAcceptanceHash":accepted_path["sha256"],"researchScore":assessment["fullResearchScore"],"formalReviewSignatureVerified":True,
       "materialized":material,"publication":published,"applicationReadback":{"status":app["status"],"equalToSqlite":True,
       "coverage":app["body"]["card"]["coverage"],"points":app["body"]["card"]["companyAssessmentScore"]},
       "zeroRows":[r["id"] for r in card["rubrics"] if r["effectivePoints"]==0],"duplicateExecution":"IDEMPOTENT",
       "scope":"ISOLATED_FIXTURE_HOST; unchanged real app route and existing transport; candidate qualifier injected in isolated host only"})
(here/"WS2_CONTINUOUS_RECEIPT.json").write_text(json.dumps(statuses,ensure_ascii=False,indent=2)+"\n")
print(json.dumps(statuses,ensure_ascii=False,indent=2))
