"""Execute the retained validators on evidence-preserving isolated MBB packets."""
from copy import deepcopy
from hashlib import sha256
import json
from pathlib import Path
import subprocess

from historical_normalized import flat_book
from proposal_reporting import proposal_display

here = Path(__file__).resolve().parent

def read(path):
    return json.loads(path.read_bytes())

def run(cmd, payload):
    result = subprocess.run(cmd,input=json.dumps(payload),text=True,check=True,capture_output=True)
    return json.loads(result.stdout)

def campaign(packets):
    return {rubric:run(["node","tools/scoring/vn30_wr01_native.mjs"],packet) for rubric,packet in packets.items()}

old_receipt = read(here/"CANDIDATE_RECEIPT.json")["actualNative"]
history = read(here/"REV2_QUALIFICATION_RECEIPT.json")
original = {rubric:item["input"] for rubric,item in old_receipt.items()}
before_direct = run(["node",str(here/"native_gap_probe.mjs")],{"packets":original})
# Revision 2's execution above already ran the exact same campaign packets.
before = history["nativeResults"]
assert all(before[rubric] == item["native"] for rubric,item in old_receipt.items())
packets = deepcopy(original)
p = history["parameters"]
book, shares, price = p["currentCommonBookBn"], 10068749885, 18300
assert all(packet["assessment"]["baseline"]["market"]["price"] == price
           and packet["assessment"]["baseline"]["market"]["shares"] == shares for packet in packets.values())
bvps = book * 10**9 / shares
entry, median = price/bvps, history["selection"]["pb"]["selected"]
g, ke = .042, .0962
adverse_g, adverse_ke, adverse_roe = .038, .106775, .091662251174608
terminal_roe = .11126003695348541
def implied(multiple, discount, growth):
    return growth + multiple * (discount-growth)
def justified(roe, discount, growth):
    return (roe-growth)/(discount-growth)
required = {
    "central": {"market":implied(entry,ke,g),"historicalRelative":implied(median,ke,g)},
    "adverse": {"market":implied(entry,adverse_ke,adverse_g),"historicalRelative":implied(median,adverse_ke,adverse_g)},
}
justified_values = {
    "central":justified(terminal_roe,ke,g)*bvps,
    "adverse":justified(adverse_roe,adverse_ke,adverse_g)*bvps,
}
source_name = "REV2_HISTORICAL_BANK_EVIDENCE"
source = here/"REV2_QUALIFICATION_RECEIPT.json"
source_hash = sha256(source.read_bytes()).hexdigest()
for rubric,packet in packets.items():
    packet["refs"].append(source_name)
    packet["locators"][source_name] = str(source.relative_to(Path.cwd()))
    initial = packet["assessment"]["packet"]["initial"]
    model = initial["models"][rubric]
    model["counterevidence"]["refs"].append(source_name)

primary = packets["VAL-PRIMARY"]["assessment"]["packet"]["initial"]["models"]["VAL-PRIMARY"]
primary["crossCheck"] = {**primary["crossCheck"],"refs":["PILOT","Q3",source_name],
  "status":"MATERIAL_CONTRADICTION",
  "reason":"Central retained terminal ROE can support entry but falls below the ROE implied by historical relative value. Adverse terminal ROE falls below both requirements. "
           "Higher historical ROE establishes plausibility but cannot support sustainable funded profitability or the median relative value."}
# Keep the retained absolute scenarios for audit. No intrinsic-value claim is
# inferred from an unregistered historical multiple.
primary["counterevidence"]["rationale"] += " Reverse valuation reconciles the price but does not establish sustainable terminal ROE."

initial = packets["VAL-RET"]["assessment"]["packet"]["initial"]
bounded = initial["boundedReturn"]
deps = bounded["dependencies"]
deps["foundation"].update(status="QUALIFIED",refs=["Q3","PRICE",source_name],
    rationale="Verified opening common book per share on the retrospective entitlement basis; funding and growth separately tested.")
contraction = p["supportedHistoricalContractionPb"]/entry
deps["relative_multiple"].update(status="QUALIFIED",bounds=[contraction,1],refs=[source_name,"PRICE"],
    rationale="Eligible historical contraction versus entry P/B and unchanged multiple. Other multiples remain sensitivities.")
deps["terminal_stub"].update(status="QUALIFIED",bounds=[1,1],refs=["PILOT",source_name],
    rationale="Exactly five years; no terminal stub adjustment. Loss and financing are booked inside their annual paths.")
flat = history["ret"]["flatBook"]
flat_years = [{"growth":row["closing"]/row["opening"]-1,"dilution":0} for row in flat["rows"]]
capital = history["capital"]
# Conditional matched proceeds/shares. Use total-book growth first, then divide
# by new shares once in the native relative-return calculation.
recap = capital["conditionalStress"]["incrementalFundingNeed"]
new_share_ratio = capital["newSharesSensitivity"]/shares
loss = 20000
stress_years = deepcopy(flat_years)
opening = book
for i,row in enumerate(stress_years):
    ending = opening + flat["rows"][i]["retained"] + (recap-loss if i == 0 else 0)
    row.update(growth=ending/opening-1,dilution=new_share_ratio if i == 0 else 0)
    opening = ending
bounded["paths"] = [
    dict(id=name,role=role,years=years,multipleFactor=factor,equivalentDps=[0]*5,terminalFactor=1)
    for name,role,years,factor in [
        ("conditional_recap","LOWER",stress_years,contraction),
        ("historical_contraction","INTERIOR",flat_years,contraction),
        ("unchanged_multiple","UPPER",flat_years,1),
    ]
]
deps["growth"].update(bounds=[min(y["growth"] for r in bounded["paths"] for y in r["years"]),
                               max(y["growth"] for r in bounded["paths"] for y in r["years"])],
    rationale="Conditional flat earnings and audited payout calibration imply these total-book growth rates. Regulatory recognition and funding remain unqualified.",
    refs=["PILOT","Q3",source_name])
deps["dilution"].update(bounds=[0,new_share_ratio],refs=["PILOT","Q3",source_name],
    rationale="Matched equity proceeds and new shares on a dated regulatory stress sensitivity. The price is not a qualified future issuance term.")
deps["distribution"].update(refs=[source_name,"Q3"],
    rationale="Zero investor dividend credit. Cash on the matched historical parent payout basis is deducted from common book.")
bounded["conservativeCase"].update(scenarioId="historical_contraction",refs=[source_name,"PILOT"],
    rationale="Historical contraction and cash payout are qualified; funded earnings, regulatory retention and zero recap are still conditional.")
initial["returnBasis"]["terminalExtension"] = "Exact five-year horizon; historical contraction and no rerating computed separately."
mos = packets["VAL-MOS"]["assessment"]["packet"]["initial"]["models"]["VAL-MOS"]
mos["impairmentAssessment"] = {"treatment":"MATERIAL_UNMODELED","refs":["PILOT","Q3","TARGETED",source_name],
    "lossBridge":"Opening common equity already includes recognized impairment. September allowance 18,181.887bn against NPL 21,474.326bn; the difference is not incremental loss. "
                 "FY25 provision 13,743.504bn and recovery 4,141.692bn are accounting flows; normalized earnings already embed recurring credit cost. "
                 "Dated adverse credit sensitivity and matched recap do not identify unrecognized disjoint cohort loss or net collectible recoveries."}
mos["impairmentReviewed"] = False
mos.pop("conservativeValue",None)

control = deepcopy(read(here/"WS2_NATIVE_RECEIPTS.json")["VAL-RET"]["input"])
after_direct = run(["node",str(here/"native_gap_probe.mjs")],{"packets":packets,"control":control})
after = campaign(packets)
assert all(after[rubric]["points"] is None for rubric in packets)
forecast = after_direct["control"]["forecast"]
control_initial = control["assessment"]["packet"]["initial"]
control_initial["provisionalForecast"] = {
    "amendment":"7111a3b50c07907aca026019854fa4168b2826d0c40fc17fd189ba13666ac589",
    "rows":{"VAL-RET":{"A":after_direct["control"]["candidate"]}},
}
control_initial.pop("boundedReturn")
forecast_native = campaign({"VAL-RET":control})["VAL-RET"]
assert forecast_native["points"] is None and forecast_native["provisionalForecast"] == forecast
display = proposal_display(forecast_native,8)
assert display["status"] == "FORECAST_PROPOSED_ONLY" and display["points"] == 0 and display["effectivePoints"] is None
assert proposal_display({"status":"PROPOSED_ONLY","points":0,"band":"Below 8%"},8)["points"] == 0
assert proposal_display({**forecast_native,"provisionalForecast":{**forecast,"status":"PROVISIONAL"}},8)["points"] is None
assert proposal_display({**forecast_native,"provisionalForecast":{**forecast,"points":False}},8)["points"] is None
assert proposal_display({**forecast_native,"provisionalForecast":{**forecast,"candidateHash":"garbage"}},8)["points"] is None

path_irrs = {r["id"]:r["irr"] for r in after_direct["VAL-RET"]["bounded"]["boundedReturn"]["paths"]}
assert abs(path_irrs["historical_contraction"]-flat["zeroCredit"]) < 1e-12
assert abs(path_irrs["unchanged_multiple"]-history["ret"]["noRerating"]["zeroCredit"]) < 1e-12
assert abs((opening*10**9/(shares+capital["newSharesSensitivity"])*p["supportedHistoricalContractionPb"]/price)**.2-1 -
           path_irrs["conditional_recap"]) < 1e-12
reg_control = deepcopy(packets["VAL-PRIMARY"])
reg_control["assessment"]["packet"]["initial"]["models"]["VAL-PRIMARY"]["method"] = "HISTORICAL_RELATIVE_PB"
invalid = deepcopy(packets["VAL-PRIMARY"])
for market in (invalid["assessment"]["baseline"]["market"],invalid["assessment"]["packet"]["initial"]["market"]):
    market.update(price=0,verifiedShares=False)
controls = [campaign({"VAL-PRIMARY":control_packet})["VAL-PRIMARY"] for control_packet in (reg_control,invalid)]
assert "SECTOR_OR_MODEL_SCOPE_UNQUALIFIED" in controls[0]["routes"]["A"]["gaps"]
assert "PRICE_OR_SHARE_BASIS_UNQUALIFIED" in controls[1]["routes"]["A"]["gaps"]
duplicate_dilution = deepcopy(packets["VAL-RET"])
duplicate_dilution["assessment"]["packet"]["initial"]["boundedReturn"]["investorEntitlement"]["noDoubleDilution"] = False
duplicate_result = run(["node",str(here/"native_gap_probe.mjs")],{"packets":{"VAL-RET":duplicate_dilution}})
assert "INVESTOR_ENTITLEMENT_OR_DILUTION_UNALIGNED" in duplicate_result["VAL-RET"]["bounded"]["boundedReturn"]["gaps"]
try:
    flat_book(book,1000,shares,price,entry,[(0,100,0,0,"same-cohort")]*5)
except ValueError as exc:
    assert str(exc) == "HNV_DUPLICATE_OR_UNBOUND_LOSS"
else:
    raise AssertionError("Repeated opening impairment was accepted")
out = {"inputs":packets,"before":before,"after":after,"beforeV11V12":before_direct,"afterV11V12":after_direct,
       "evidence":{source_name:source_hash},"impliedROE":required,"justifiedValues":justified_values,
       "nativeBoundedIRRs":path_irrs,"reportingControl":{"native":forecast_native,"display":display},
       "registrationAndMarketControls":controls, "doubleDilutionControl":duplicate_result,
       "MBBProposalCoverage":{"proposals":20,"points":34,"ratedWeight":80,"openWeight":20,"newNativePoints":0}}
(here/"MBB_NATIVE_GAP_RESOLUTION_RECEIPT.json").write_text(json.dumps(out,indent=2)+"\n")
print(json.dumps({"implied":required,"justified":justified_values,"RET":path_irrs,"forecastDisplay":display,
      "before": {k:v["routes"]["A"]["gaps"] for k,v in before.items()},
      "after": {k:v["routes"]["A"]["gaps"] for k,v in after.items()}},indent=2))
