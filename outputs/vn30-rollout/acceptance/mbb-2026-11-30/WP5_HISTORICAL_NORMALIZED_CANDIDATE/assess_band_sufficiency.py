"""Bounded economic assessment using retained WP5 models and native validation."""
from copy import deepcopy
from hashlib import sha256
import json
from pathlib import Path
import subprocess

here = Path(__file__).resolve().parent

def read(path):
    return json.loads(path.read_bytes())

def pin(path):
    return {"path":str(path.resolve().relative_to(Path.cwd())), "sha256":sha256(path.read_bytes()).hexdigest()}

def native(cmd, payload):
    return json.loads(subprocess.run(cmd,input=json.dumps(payload),text=True,check=True,capture_output=True).stdout)

prior_path = here/"MBB_NATIVE_GAP_RESOLUTION_RECEIPT.json"
prior = read(prior_path)
history = read(here/"REV2_QUALIFICATION_RECEIPT.json")
work = read(here/"CANDIDATE_RECEIPT.json")
packets = deepcopy(prior["inputs"])
price, shares, book = 18300, 10068749885, 157016.763
bvps = book * 10**9 / shares
entry = price/bvps
contracted = history["parameters"]["supportedHistoricalContractionPb"]
ret = history["ret"]["flatBook"]["rows"]
ending_book = ret[-1]["closing"]
annual_retention = ret[-1]["retained"]
matched_recap = history["capital"]["conditionalStress"]["incrementalFundingNeed"]
matched_shares = history["capital"]["newSharesSensitivity"]
scenario_basis = {
    "contraction":(ending_book,shares,contracted),
    "unchanged":(ending_book,shares,entry),
    "conditionalRecap":(ending_book+matched_recap-20000,shares+matched_shares,contracted),
}
returns = {}
for name,(final_book, final_shares, multiple) in scenario_basis.items():
    thresholds = {}
    for t in (.08,.12,.15,.18,.22):
        terminal = price*(1+t)**5
        required_book = terminal * final_shares / multiple / 10**9
        thresholds[str(t)] = {
            "terminalVnd":terminal,"requiredCommonBookBn":required_book,
            "annualIncrementalRetentionBn":(required_book-final_book)/5,
            "requiredExitPb":terminal/(final_book*10**9/final_shares),
        }
    returns[name] = {
        "value":multiple*final_book*10**9/final_shares,
        "irr":(multiple*final_book*10**9/final_shares/price)**.2-1,
        "thresholds":thresholds,
    }
# Holding each scenario's other inputs fixed, show point-in-time sensitivity
# to an unmodeled recurring funding cost or unmatched share-base change.
for exposure in (1000,3000):
    returns["contraction"][f"annualNetFundingDrag{exposure}BnIRR"] = (
        contracted*(ending_book-5*exposure)*10**9/shares/price)**.2-1
returns["contraction"]["onePercentUnmatchedShareIncreaseIRR"] = (
    contracted*ending_book*10**9/(1.01*shares)/price)**.2-1

p = prior["impliedROE"]
primary = {
    "marketPb":entry,"relativeValue":history["primary"]["relativePrice"],
    "impliedRoe":p,"justifiedValues":prior["justifiedValues"],
    "justifiedUpside":{k:v/price-1 for k,v in prior["justifiedValues"].items()},
    "retainedRim":prior["after"]["VAL-PRIMARY"]["routes"]["A"]["valueRange"],
    "earningsPowerPayoutBreakEven":{k:v["breakEvenPayout"] for k,v in work["cases"].items()},
    "earningsPowerMaximumMaintenanceBn":{k:v["maximumMaintenanceAtBreakEven"] for k,v in work["cases"].items()},
}
mos = {}
for loss,m in work["conservativeRI"].items():
    ke,g = .106775,.038
    closing = m["rows"][-1]["opening"]+m["rows"][-1]["retained"]
    v_per_roe = closing*10**9/shares/((ke-g)*(1+ke)**5)
    needed = m["terminalROE"]+(price-m["value"])/v_per_roe
    mos[loss] = {"diagnosticValue":m["value"],"diagnosticMos":1-price/m["value"],
                 "terminalRoe":m["terminalROE"],"terminalRoeAtBreakEvenAllElseEqual":needed}

context = {
    "VAL-PRIMARY":"Central 11.126% terminal ROE clears the market-implied 10.560%, but falls below the 11.307% implied by historical median P/B. Adverse 9.166% falls below its 11.871% market hurdle. These are conditional outputs; material sustainable profit, capital and payout divergence prevents even a neutral band.",
    "VAL-RET":"Historical contraction returns 7.689% with zero shareholder cash credit. Approximately VND 743bn annual incremental retention reaches 8% on the same exit basis. A 0.31pp margin to that threshold is not robust to the material unbounded earnings, funding and recap mechanisms.",
    "VAL-MOS":"Neither retained residual-income reference is candidate-qualified. The positive effect of adding modeled loss under the endogenous book/payout mechanics invalidates a monotonic adverse-only deduction. The remaining credit cohorts, recoveries and same-basis capital response could materially change value.",
}
for rubric, pkt in packets.items():
    model = pkt["assessment"]["packet"]["initial"]["models"][rubric]
    model["counterevidence"]["rationale"] += " " + context[rubric]

# Exercise the provisional selection on the actual economic inputs. No Analyst
# scoring proposal is issued. The numeric label below is only a counterfactual
# validator diagnostic, never an emitted disposition or receipt for intake.
ret_packet = packets["VAL-RET"]["assessment"]["packet"]["initial"]
challenge = deepcopy(ret_packet["boundedReturn"])
challenge["proposal"] = {
    "points":0,"band":"Below 8%","basisPrice":price,"basisShares":shares,
    "rationale":"Counterfactual native qualification probe only; selected raw sensitivity is below 8%.",
    "higher":"Unchanged multiple and additional qualifying retention can cross 8%.",
    "lower":"Canonical lower end already represented by zero.","strongerEvidence":False,
}
forecast_packet = deepcopy(packets["VAL-RET"])
forecast_initial = forecast_packet["assessment"]["packet"]["initial"]
forecast_initial["provisionalForecast"]["rows"]["VAL-RET"] = {"A":{
    "model":deepcopy(ret_packet["models"]["VAL-RET"]),"boundedReturn":challenge,
    "selection":{
      "reference":"historical_contraction","rationale":"Median and lower historical P/B, no favorable rerating.",
      "alternatives":"Unchanged multiple 10.285%; matched recap sensitivity 5.071%.",
      "counterevidence":"Historical retained cash ratio does not guarantee regulatory retention.",
      "uncertainty":"Potential earnings and funding drag, retained capital and net dilution.",
      "fullQualificationGap":"Funded per-share book growth and dilution not affirmatively qualified.",
      "refs":["PILOT","Q3","REV2_HISTORICAL_BANK_EVIDENCE"],
      "plausibleBands":["Below 8%","8% to below 12%"],"confidence":"LOW",
    },
    "applicability":{"expiresOn":"2027-03-01","forecastThrough":"2031-11-30",
                     "annualCutoff":"2027-03-31","triggers":["Updated regulatory capital and retained earnings bridge."]},
}}
raw = native(["node",str(here/"native_gap_probe.mjs")],{"packets":packets})
runner = ["node","tools/scoring/vn30_wr01_native.mjs"]
campaign = {rubric:native(runner,pkt) for rubric,pkt in packets.items()}
forecast = native(runner,forecast_packet)
assert all(item["points"] is None for item in campaign.values())
assert forecast["points"] is None and forecast["provisionalForecast"]["status"] == "OPEN"
assert forecast["provisionalForecast"]["points"] is None
assert "A:BOUNDED_DEPENDENCY_UNQUALIFIED:growth" in forecast["provisionalForecast"]["gaps"]
for path in raw["VAL-RET"]["bounded"]["boundedReturn"]["paths"]:
    assert abs(path["irr"]-prior["nativeBoundedIRRs"][path["id"]]) < 1e-12

catalog_path = Path("docs/fundamental-data-engine/vn30-research-consolidation/system-consolidation-v1.0/VN30_UNIFIED_RESOLUTION_PLAN_CATALOG.json")
catalog = read(catalog_path)
catalog_mismatches = {}
for rubric,row in catalog["rubrics"].items():
    for entry in row["sourceModules"] + row["lifecycleModules"]:
        actual = pin(Path(entry["path"]))["sha256"]
        if actual != entry["sha256"]:
            key = entry["path"] + "@" + entry["sha256"]
            mismatch = catalog_mismatches.setdefault(key,{"pin":entry,"actual":actual,"rubrics":[]})
            if rubric not in mismatch["rubrics"]:
                mismatch["rubrics"].append(rubric)
out = {
    "scope":"MBB 2026-11-30 isolated retrospective band sufficiency",
    "retainedBasis":[pin(prior_path),pin(here/"REV2_QUALIFICATION_RECEIPT.json"),pin(here/"CANDIDATE_RECEIPT.json")],
    "primary":primary,"return":returns,"mos":mos,
    "economicDispositions":{rubric:{"status":"OPEN","reason":reason,"band":None,"points":None} for rubric,reason in context.items()},
    "actualNative":{"inputs":packets,"v11AndV12":raw,"campaign":campaign},
    "provisionalChallenge":{"scope":"COUNTERFACTUAL_NATIVE_TEST_NOT_ANALYST_PROPOSAL","input":forecast_packet,"result":forecast},
    "catalogInvestigation":{"pin":pin(catalog_path),"prospectiveExecutionEnabled":catalog["prospectiveExecutionEnabled"],
                            "mismatches":list(catalog_mismatches.values())},
    "coverage":{"nativeProposals":20,"proposedPoints":34,"ratedWeight":80,"openWeight":20,"genuineNrWeight":0,
                "newNativeProposals":0,"fullResearchScore":None},
}
(here/"MBB_SCORE_BAND_SUFFICIENCY_RECEIPT.json").write_text(json.dumps(out,indent=2,allow_nan=False)+"\n")
print(json.dumps({"8pct":{k:v["thresholds"]["0.08"] for k,v in returns.items()},
                  "mos":mos,"provisional":forecast["provisionalForecast"],
                  "catalog":list(catalog_mismatches.values())},indent=2))
