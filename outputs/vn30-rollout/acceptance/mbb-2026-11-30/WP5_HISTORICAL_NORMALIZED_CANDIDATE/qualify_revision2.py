"""Read-only retrospective qualification and non-registered boundary validation."""
from copy import deepcopy
from datetime import date
from decimal import Decimal
from hashlib import sha256
from pathlib import Path
import json
import subprocess

from historical_normalized import flat_book, mos_band, primary_band
from historical_parameter_policy import Anchor, default_parameters, downside_exit, dominance
from historical_parameter_policy import fund_capital_maintenance, return_point_in_band, select_history

here = Path(__file__).resolve().parent
def read(path):
    return json.loads(Path(path).read_bytes())

def digest(path):
    return sha256(Path(path).read_bytes()).hexdigest()

subject = "23d75d3e61300a221f61faa80e3a4e30a2175342c3e0efa14a0d15685f831fba"
assert digest(here / "OWNER_AMENDMENT_CANDIDATE.md") == subject
previous = read(here / "WS1_RELATIVE_RESULTS.json")
notes_path = Path("data/manual-extracted-pdf/notes/MBB.json")
docs = read(notes_path)["documents"]
sources = {
    "FY22": (14, [1, 10, 11, 12, 62, 83], "VSD Sep 2022 registration precedes quote; next change August 2023."),
    "FY23": (8, [1, 10, 11, 12, 65, 96], "March 14 completion precedes quote; April 8 VSDC registration follows quote. Hold pending effective participating equity and net common proceeds bridge."),
    "FY24": (9, [1, 10, 11, 12, 70, 76, 101], "January 2025 795,948,607 pro-rata stock dividend registered January 24; zero equity addition from internal transfer."),
    "FY25": (11, [1, 10, 11, 12, 71, 102], "September 2025 1,952,727,250 stock dividend registered before year end; no intervening registration through March quote."),
}
links = {
    "registration": "https://vsdc.vn/vi/s-detail/1908",
    "fy24_bridge": "https://vsdc.vn/vi/ad1/178912",
    "placement_completion": "https://staticfile.hsx.vn/Uploads/News/2035fb56f82c44e7b1ac7077a849036f/20250422_20250421%20-%20MBB%20-%20CBTT%20Bao%20cao%20thuong%20nien%202024%20up.pdf#page=54",
    "placement_proceeds": "https://vnba.org.vn/vi/mb-tang-von-dieu-le-them-730-ty-dong-13591.htm",
    "fy23_dividend": "https://vsdc.vn/vi/ad/171013",
    "fy24_dividend": "https://vsdc.vn/vi/ad1/185869",
    "fy25_dividend": "https://vsdc.vn/vi/ad1/197651",
}
cutoff = date(2026, 11, 30)
history = []
dataset = []
for raw in previous["history"]:
    period = raw["period"]
    index, pages, bridge = sources[period]
    source = docs[index]
    assert period[-2:] + "_Kiemtoan_Hopnhat" in source["pdfPaths"][0]
    args = {name: raw[name] for name in Anchor.__dataclass_fields__}
    for field in ("available", "observed"):
        args[field] = date.fromisoformat(args[field])
    args["entitlement_qualified"] = period != "FY23"
    row = Anchor(**args)
    history.append(row)
    dataset.append({**raw, **row.multiples(), "entitlement_qualified": row.entitlement_qualified,
                    "report": {"notesIndex": index, "pages": pages, "sourceHash": source["sourceHash"]},
                    "bridge": bridge})
pb = select_history(history, cutoff, "pb")
pe = select_history(history, cutoff, "normalized_pe")
assert pb["eligiblePeriods"] == ["FY22", "FY24", "FY25"] and pe["selected"] is None

payout_rows = []
for period, count, dps, profit in [
    ("FY22", 4533986133, 500, 17482.735),
    ("FY23", 5287084052, 500, 20676.788),
    ("FY24", 6102272659, 300, 22633.757),
    ("FY25", 8054999909, 1000, 26778.939),
]:
    cash = count * dps / 10**9
    payout_rows.append(dict(fiscalYear=period, eligibleShares=count, cashPerShare=dps,
                            commonCashBn=cash, groupParentEarningsBn=profit, payout=cash/profit))

book, shares, price, earnings = 157016.763, 10068749885, 18300, 22762.391
bvps = book * 10**9 / shares
entry_pb = price / bvps
exit_pb = downside_exit(pb["selected"], entry_pb, pb["min"])
params = default_parameters(earnings, book, [r["payout"] for r in payout_rows], pb)
relative_value = pb["selected"] * bvps
schedule = [(earnings * (1 - params["retention"]), 0, 0, 0, None)] * 5
flat = flat_book(book, earnings, shares, price, exit_pb, schedule)
no_rerating = flat_book(book, earnings, shares, price, entry_pb, schedule)
capital = 157901.461
rwa = 1432712.699
# 8% is a dated floor screen. 10% growth and VND20tn loss are sensitivities only.
capital_screen = fund_capital_maintenance(capital, rwa, .08, 0, 0, 0)
stress_screen = fund_capital_maintenance(capital, rwa, .10, 0, .10, 20000)
assert capital_screen["incrementalFundingNeed"] == 0
recap = stress_screen["incrementalFundingNeed"]
recap_shares = recap * 10**9 / 15090
assert not dominance(11198, [11686], True, True, price)

# Exact candidate boundary mapping, solely for calibration. Repair the floating-point
# cushion edge using cross multiplication with the original decimal operands.
def precise_mos(value, price, contained):
    value, price = Decimal(str(value)), Decimal(str(price))
    if value <= 0 or price <= 0 or not value.is_finite() or not price.is_finite():
        raise ValueError("HNV_INVALID_MARKET_OR_VALUE")
    if price >= value:
        return 0
    if price > Decimal(".90") * value:
        return 1
    return 3 if contained and price <= Decimal(".75") * value else 2

checks = []
def check(name, actual, expected):
    assert actual == expected, (name, actual, expected)
    checks.append(dict(check=name, actual=actual))

labels = ["Clearly overvalued", "Very expensive", "Expensive", "Slightly expensive",
          "Fair", "Moderately attractive", "Attractive"]
for i, edge in enumerate([70, 80, 90, 97, 103, 115]):
    for delta, label in [(-.00001, labels[i]), (0, labels[i+1]), (.00001, labels[i+1])]:
        check(f"PRIMARY {edge} {delta}", primary_band(edge+delta, 100), label)

ret_edges = [.08,.12,.15,.18,.22]
def test_return(irr, supported=None, stronger=False, nr=.15):
    idx = sum(irr >= limit for limit in ret_edges)
    lo, hi = [(0,1),(2,3),(4,5),(6,6),(7,7),(8,8)][idx]
    return return_point_in_band(irr, {"min":lo,"max":hi}, supported, stronger, nr)

for edge, below, at in zip(ret_edges, [0,2,4,6,6], [2,4,6,6,6]):
    for delta, points in [(-.000001, below), (0, at), (.000001, at)]:
        check(f"RET {edge} {delta}", test_return(edge+delta), points)
for edge, upper in [(.04,1),(.10,3),(.135,5)]:
    check(f"RET intermediate {edge}", test_return(edge, edge, True), upper)
    check(f"RET alternate lower support {edge}", test_return(edge, edge-.000001, True), upper-1)
    check(f"RET weaker evidence {edge}", test_return(edge, edge, False), upper-1)
check("qualified negative RET zero", test_return(-.02), 0)
check("RET high with weak no-rerating", test_return(.22, nr=.149), None)
for edge, points in [(100,(1,0,0)),(90,(2,2,1)),(75,(3,3,2))]:
    for delta, expected in zip([-.00001,0,.00001],points):
        check(f"MOS {edge} {delta}", precise_mos(100,edge+delta,True), expected)
check("MOS ceiling without containment", precise_mos(100,75,False), 2)
check("MOS old floating-edge defect reproduced", mos_band(100,90,True), "Thin/meaningful downside")
check("unqualified normalized historical rows", pe["eligiblePeriods"], [])
check("cross-band alternate does not replace selected result", test_return(.083,.065,False), 2)
check("adverse counterexample vetoes dominance", dominance(11198,[11686],True,True,price), False)

# Qualify all current native routes independently. Keep new economic inputs out
# of active evaluator packet slots whose applicable method or qualification differs.
prior = read(here / "CANDIDATE_RECEIPT.json")
def native(packet):
    return json.loads(subprocess.check_output(
        ["node","tools/scoring/vn30_wr01_native.mjs"],input=json.dumps(packet),text=True))

native_results = {rubric: native(row["input"]) for rubric,row in prior["actualNative"].items()}
assert all(receipt["points"] is None for receipt in native_results.values())
historical_packet = deepcopy(prior["actualNative"]["VAL-PRIMARY"]["input"])
historical_packet["assessment"]["packet"]["initial"]["models"]["VAL-PRIMARY"]["method"] = "HISTORICAL_RELATIVE_PB"
historical_native = native(historical_packet)
assert "SECTOR_OR_MODEL_SCOPE_UNQUALIFIED" in historical_native["routes"]["A"]["gaps"]

comparisons = [
    ("ACB", 19600,16102, .0829,6596, [2,2,0],
     "docs/fundamental-data-engine/acb-wp5-wp6-wp7/2026-11-30/ACB_WP5_VALUATION_RESULT.json"),
    ("TCB", 20350,20658,.0670,5260,[4,0,0],
     "docs/fundamental-data-engine/tcb-unified-bank-valuation/2026-12-04/TCB_UNIFIED_BANK_VALUATION_RESULT.json"),
]
case_results = []
for issuer, close, central, irr, conservative, old_points, path in comparisons:
    label = primary_band(central,close)
    points = [labels.index(label),test_return(irr),precise_mos(conservative,close,False)]
    assert points == old_points
    case_results.append(dict(issuer=issuer, source=path, sha256=digest(path),
                             ratio=central/close, irr=irr, mos=1-close/conservative,
                             trial=points, scope="Retained qualified ordinary route; not HNV fallback validation"))

payload = {
    "amendmentSha256": subject, "ticker":"MBB", "cutoff":str(cutoff),
    "scope":"RETROSPECTIVE_CANDIDATE_RESEARCH", "notesSha256":digest(notes_path), "officialSources":links,
    "history":dataset,"selection":{"pb":pb,"normalizedPe":pe,"peerFallbackInvoked":False},
    "fy23Diagnostic":{"additionalShares":73000000,"grossProceedsBn":1165.007,
                      "proFormaPbGross":25050*5287084052/(92738.049+1165.007)/10**9},
    "payout":payout_rows,
    "parameters":params | {"currentBVPS":bvps,"entryPb":entry_pb,"supportedHistoricalContractionPb":exit_pb,
                            "flatEarningsStatus":"ASSUMPTION_CONDITIONAL_EARNINGS",
                            "payoutBasis":"Entitlement-year common parent cash / consolidated parent PAT"},
    "primary":{"relativePrice":relative_value,"trialLabel":primary_band(relative_value,price),
               "candidate":"OPEN_ABSOLUTE_CROSS_CHECK_CONFLICT_AND_NATIVE_BINDING"},
    "ret":{"flatBook":flat,"noRerating":no_rerating,
           "candidate":"OPEN_FUNDING_CAPITAL_RETENTION_AND_DILUTION_AFFIRMATION"},
    "capital":{"historicalCapitalBn":capital,"historicalRwaBn":rwa,"floorHeadroomBn":capital-.08*rwa,
               "datedFloorOnly":capital_screen,"conditionalStress":stress_screen,
               "subscriptionVndSensitivity":15090,"newSharesSensitivity":recap_shares,
               "dilutionSensitivity":recap_shares/(shares+recap_shares)},
    "mos":{"candidate":"OPEN_CONSERVATIVE_INTRINSIC_VALUE_AND_NON_MONOTONIC_CAPITAL_RESPONSE",
           "matchedRetainedPath":{k:v["value"] for k,v in prior["conservativeRI"].items()}},
    "calibration":{"checks":checks,"retainedCases":case_results,"confirmedHnvOutcomes":0},
    "nativeResults":native_results,"historicalPbUnregisteredNative":historical_native,
}
(here / "REV2_QUALIFICATION_RECEIPT.json").write_text(json.dumps(payload,indent=2)+"\n")
print(json.dumps({k:payload[k] for k in ("selection","parameters","primary","capital","mos")},indent=2))
print("checks:",len(checks), "RET:",flat["zeroCredit"],no_rerating["zeroCredit"])
