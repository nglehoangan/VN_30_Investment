"""Verify the sealed candidate and exercise retained issuer packets in isolation."""
import copy
from hashlib import sha256
import json
from pathlib import Path
import subprocess
import sys
from zipfile import ZipFile

ROOT = Path.cwd()
sys.path.insert(0,str(ROOT))
from tools.maintenance.common import digest_json
OUT = ROOT / "outputs/vn30-rollout/acceptance/mbb-2026-11-30/WP5_HISTORICAL_NORMALIZED_CANDIDATE"
SUBJECT = "051360d1fd0966df146867bb9fd882a724151f1ba894e38827ac2cbd33a6bdda"
IDS = ("VAL-PRIMARY", "VAL-RET", "VAL-MOS")
V3 = "wp5-analyst-forecast-v3.0-bank-isolated"

def read(path):
    return json.loads(Path(path).read_bytes())

def byte_hash(path):
    return sha256(Path(path).read_bytes()).hexdigest()

def digest(value):
    return sha256(json.dumps(value, sort_keys=True, separators=(",",":")).encode()).hexdigest()

def pin(path):
    return {"path":str(Path(path).resolve().relative_to(ROOT)),"sha256":byte_hash(path)}

def verify_pins(pins):
    for item in pins:
        assert pin(ROOT/item["path"]) == item, item

def run(payload):
    return json.loads(subprocess.check_output(["node","tools/scoring/vn30_wr01_native.mjs"],
                                               input=json.dumps(payload),text=True))

def assemble_retained(proposal, result_sources):
    market = proposal["market"]
    refs = {ref for row in proposal["estimates"] for ref in row["refs"]}
    for row in proposal["models"].values():
        refs.update(row["crossCheck"]["refs"])
        refs.update(row["counterevidence"]["refs"])
    refs.update(proposal["returnBasis"]["refs"])
    assert refs <= result_sources.keys(), sorted(refs-result_sources.keys())
    for name in refs:
        source = result_sources[name]
        assert source["date"] <= proposal["cutoff"], name
        verify_pins([{"path":source["path"],"sha256":source["sha256"]}])
    baseline = {key:proposal[key] for key in ("ticker","cutoff","market","confidence")}
    baseline.update(sector="BANK",exchange=market["exchange"],assumptions=[],routes={"A":{},"B":{}},
                    modelFresh=True,financialChange=False,corporateAction=False)
    context = {"modulePath":"tools/scoring/isolated/wp5-v30/valuation-research-v20-campaign.ts",
               "entry":"evaluateAnalystValuation","sector":"BANK","proposalOnly":True,
               "refs":sorted(refs | {"price"}),"identity":{"ticker":proposal["ticker"],"cutoff":proposal["cutoff"]},
               "assessment":{"baseline":baseline,"marketRef":"price",
                             "packet":{"initial":proposal,"freeze":proposal["freeze"]}},
               "locators":{}}
    return context

def qualify_issuer(proposal, sources):
    initial = copy.deepcopy(proposal)
    for rubric in ("VAL-PRIMARY","VAL-MOS"):
        model = initial["models"][rubric]
        guidance = model.pop("proposal")
        params = {}
        for row in initial["estimates"]:
            if rubric not in row["rubrics"] or row["id"] not in model["dependencies"]:
                continue
            lo, hi = row["value"] if isinstance(row["value"],list) else [row["value"]]*2
            scenario_key = {"normalized_eps":"eps","growth":"growth","dilution":"dilution","exit_pe":"exitMultiple"}.get(row["id"])
            base = model.get("scenarios",{}).get("base",{})
            selected = base.get(scenario_key,(lo+hi)/2)
            assert lo <= selected <= hi
            params[row["id"]] = {"selected":selected,"conservative":lo,"adverse":hi,
                                "population":row["historicalAnchor"],"normalization":row["derivation"],
                                "rationale":row["rationale"],"confidence":"LOW","kind":"FORECAST",
                                "trigger":"Material issuer funding, recurring earnings or share event.",
                                "anchors":[{"ref":ref,"availableOn":sources[ref]["date"]} for ref in row["refs"]]}
        model["analystForecast"] = {"version":V3,"parameters":params,"decision":guidance["rationale"],
                                   "upside":guidance["higher"],"downside":guidance["lower"]}
        if rubric=="VAL-MOS":
            model["asymmetry"] = {"kind":"ABSOLUTE","riskBridge":model["counterevidence"]["rationale"],"contained":False}
    context = assemble_retained(initial,sources)
    results = {rubric:run(context | {"rubric":rubric}) for rubric in IDS}
    assert all(results[rubric]["status"]=="PROPOSED_ONLY" for rubric in IDS)
    return {"input":context,"datedReferenceIndex":sources,"native":results,
            "scope":"ACTUAL_ISSUER_RETAINED_ORDINARY_FORECASTS_NATIVE_V3_PRIMARY_MOS_AND_INHERITED_RET"}

def main():
    path = OUT/"MBB_WP5_V30_CANDIDATE_REGISTRATION.json"
    assert byte_hash(path) == SUBJECT
    manifest = read(path)
    pins = [manifest[key] for key in ("methodology","existingRunner","financialCoordinator","execution")]+manifest["code"]
    verify_pins(pins)
    execution = read(manifest["execution"]["path"])
    verify_pins(list(execution["sourceVersions"].values()) + [execution["before"]])
    authorization = Path("/Users/nglehoangan/.codex/attachments/b825917c-747b-4e5f-ad41-9760883d4c18/Pasted text.txt")
    assert byte_hash(authorization)==manifest["retainedAuthorization"]["sha256"]
    checkpoints = execution["checkpoints"]
    for checkpoint in checkpoints.values():
        for row in checkpoint["rows"].values():
            assert row["outputHash"] == digest(row["native"])
    final = checkpoints["2026-11-30"]["rows"]
    assert {r:row["outputHash"] for r,row in final.items()}==manifest["reviewSubject"]["proposals"]
    legacy = OUT.parent/"scorecard-96fb4e48a431fd017e1b7cdcbdbde130eb1ee67987014f252cc7293530f8c53e.json"
    card = read(legacy)
    original = {k:v for k,v in card["rows"].items() if v["points"] is not None}
    assert len(original) == 20 and sum(x["points"] for x in original.values())==34
    assert sum(x["weight"] for x in original.values())==80
    retained_index = read(OUT.parent/"MBB_NOVEMBER_FINAL_CONSOLIDATION/CONSOLIDATED_ASSESSMENT.json")
    archive = OUT.parent/"MBB_NOVEMBER_FINAL_CONSOLIDATION/MBB_FINAL_CONSOLIDATED_CIO_REVIEW.zip"
    with ZipFile(archive) as records:
        checksums = json.loads(records.read("MANIFEST_SHA256.json"))
        for name, expected in checksums.items():
            assert sha256(records.read(name)).hexdigest() == expected, name
        for name,row in original.items():
            lineage = retained_index["rows"][name]
            assert row["proposalHash"] == lineage["proposalHash"]
            p = json.loads(records.read("campaign-v2/native/proposal-"+row["proposalHash"]+".json"))
            assert digest_json(p) == row["proposalHash"]
            assert p["receipt"]["output"]["points"] == row["points"]
            for evidence in lineage["evidenceSnapshotPins"].values():
                assert sha256(records.read("campaign-v2/native/"+evidence["file"])).hexdigest() == evidence["sha256"]
    assert [final[r]["native"]["points"] for r in IDS]==[5,2,0]
    opens = {}
    for day in ("2026-08-12","2026-09-08"):
        opens[day] = {r:row["native"]["routes"]["A"]["gaps"] for r,row in checkpoints[day]["rows"].items()}
        assert all("PRICE_OR_SHARE_BASIS_UNQUALIFIED" in gaps for gaps in opens[day].values())
    review = {"contract":"wp5-cio-substantive-disposition-v1","subject":pin(path),"ticker":"MBB","cutoff":"2026-11-30",
              "disposition":"ACCEPT_WITH_LIMITATIONS","source":"CIO substantive disposition supplied in Owner directive",
              "signedIndependentReview":None,"cryptographicReviewerVerification":"PENDING",
              "effectiveCoverageAuthorized":False,"nativeProposalPoints":{r:final[r]["native"]["points"] for r in IDS},
              "proposalHashes":manifest["reviewSubject"]["proposals"],"wp5Points":7,"combinedProposals":23,"combinedPoints":41,
              "retainedScorecard":pin(legacy),"retainedArchive":pin(archive),"retainedEvidenceIndex":pin(OUT.parent/"MBB_NOVEMBER_FINAL_CONSOLIDATION/CONSOLIDATED_ASSESSMENT.json"),
              "historicalOpen":opens,"juneConsolidatedCARCET1":"DEFERRED"}
    (OUT/"MBB_WP5_V30_CIO_SUBSTANTIVE_REVIEW.json").write_text(json.dumps(review,indent=2)+"\n")
    tcb = Path("docs/fundamental-data-engine/tcb-unified-bank-valuation/2026-12-04/TCB_UNIFIED_BANK_VALUATION_RESULT.json")
    tcb_data = read(tcb)
    acb_dir = Path("docs/fundamental-data-engine/acb-wp5-wp6-wp7/2026-11-30")
    acb = acb_dir/"ACB_WP5_VALUATION_ORDINARY_PROPOSAL_CURRENT.json"
    acb_result = acb_dir/"ACB_WP5_VALUATION_RESULT.json"
    sources_path = acb_dir/"ACB_SHARED_FREEZE_CURRENT.json"
    evidence = read(sources_path)
    acb_sources = {ref:row | {"date":row["publicBy"]} for ref,row in evidence["sources"].items()}
    acb_sources = {row["id"]:row for row in acb_sources} if isinstance(acb_sources,list) else acb_sources
    validation = {
        "ACB":qualify_issuer(read(acb),acb_sources),
        "TCB":qualify_issuer(tcb_data["packet"]["initial"],tcb_data["sources"]),
    }
    for ticker,p in [("ACB",acb_result),("TCB",tcb)]:
        validation[ticker]["source"]=pin(p)
    control = read(OUT/"WS2_NATIVE_RECEIPTS.json")["VAL-PRIMARY"]["input"]
    control["modulePath"]="tools/scoring/isolated/wp5-v30/valuation-research-v20-campaign.ts"
    pe = run(control)
    assert pe["points"] is not None and pe["routes"]["A"]["method"] == "NORMALIZED_EARNINGS"
    validation["controlledNormalizedPe"]={"input":control,"native":pe}
    (OUT/"WP5_V30_FINAL_BANK_VALIDATION.json").write_text(json.dumps(validation,indent=2,allow_nan=False)+"\n")
    print(json.dumps({ticker:{r:v["points"] for r,v in validation[ticker]["native"].items()} for ticker in ("ACB","TCB")}))

if __name__ == "__main__":
    main()
