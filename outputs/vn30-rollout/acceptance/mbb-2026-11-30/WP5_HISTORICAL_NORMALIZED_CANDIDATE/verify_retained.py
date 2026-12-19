"""Restore the actual FR plan from the retained disclosure index without altering its sealed trace."""
from pathlib import Path
from hashlib import sha256
import json,sys
root=Path.cwd()
sys.path[:0]=[str(root),str(root/"skills/vn30-rollout-orchestrator/scripts")]
from tools.scoring.annual_reassessment import financial_reporting_plan
here=Path(__file__).resolve().parent
base=here.parent
def read(file): return json.loads(file.read_bytes())
bundle=read(base/"MBB_FR_INPUT_ACCEPTANCE_CLOSURE/NATIVE_BUNDLE.json")
index_path=Path(bundle["disclosureIndex"]["path"])
assert sha256(index_path.read_bytes()).hexdigest()==bundle["disclosureIndex"]["sha256"]
index=read(index_path)
trace=read(base/"MBB_FR_INPUT_ACCEPTANCE_CLOSURE/TRACE.json")
assert all(c["predecessor"]==(trace["checkpoints"][i-1]["assessmentId"] if i else None)
           for i,c in enumerate(trace["checkpoints"]))
extract=base/"MBB_WP5_ECONOMIC_INPUT_EXTRACT.md"
assert extract.is_file()
march=read(base/"MBB_FR_INPUT_ACCEPTANCE_CLOSURE/MBB_FY2025_WP5_CALCULATIONS.json")
april=read(base.parent/"mbb-2026-04-30/MBB_WP5_APRIL_CAFEF_REQUALIFICATION.json")
fresh=read(here/"CANDIDATE_RECEIPT.json")
trials={}
for cutoff,market in [
    ("2026-03-10",march["market"]),
    ("2026-04-30",april["market"]),
    ("2026-11-30",fresh["actualNative"]["VAL-RET"]["input"]["assessment"]["baseline"]["market"])]:
    subject={"ticker":"MBB","sector":"BANK","referenceDate":cutoff}
    plan=financial_reporting_plan(subject,index | {"cutoff":cutoff})
    assert plan["baseline"]["publishedOn"]=="2026-03-10"
    assert plan["checkpoints"][-1]["date"]==cutoff
    assert all("VAL-"+n in plan["checkpoints"][-1].get("marketRefresh",[]) for n in ("PRIMARY","RET","MOS"))
    trials[cutoff]={"baseline":plan["baseline"],"orderedDates":[x["date"] for x in plan["checkpoints"]],
                    "market":market,"excluded":plan["excluded"],"marketRefresh":plan["checkpoints"][-1]["marketRefresh"]}
assert all(row["effective"] is None for row in trace["rows"] if row["rubric"].startswith("VAL-"))
(here/"MBB_FR_READBACK.json").write_text(json.dumps({"scope":"Disclosures replanned; retained historical valuation workpapers and chronology verified; native November replay is separate",
    "cases":trials,"retainedCoverage":trace["coverage"],"extractSHA256":sha256(extract.read_bytes()).hexdigest()},indent=2)+"\n")
print({k:v["orderedDates"] for k,v in trials.items()})
