"""One-ticker candidate binding to the existing native runner and FR coordinator."""
from copy import deepcopy
from datetime import date
from hashlib import sha256
import json
from pathlib import Path
from statistics import median
import subprocess
import sys


root = Path.cwd()
sys.path.insert(0,str(root))
from tools.scoring.annual_reassessment import execute_financial_reporting, financial_reporting_plan

here = Path(sys.argv[1]).resolve() if len(sys.argv) == 2 else Path.cwd() / "outputs/vn30-rollout/acceptance/mbb-2026-11-30/WP5_HISTORICAL_NORMALIZED_CANDIDATE"
sys.path.insert(0,str(here))
from historical_normalized import flat_book
from historical_parameter_policy import Anchor, select_history
base = here.parent
version = "wp5-analyst-forecast-v3.0-bank-isolated"
rubrics = ("VAL-PRIMARY","VAL-RET","VAL-MOS")
def read(path):
    return json.loads(path.read_bytes())

def pin(path):
    return {"path":str(path.relative_to(root)),"sha256":sha256(path.read_bytes()).hexdigest()}

def frozen(value):
    return sha256(json.dumps(value,sort_keys=True,separators=(",",":")).encode()).hexdigest()

annual_path = base/"MBB_FR_INPUT_ACCEPTANCE_CLOSURE/MBB_FY2025_WP5_CALCULATIONS.json"
q1_path = base.parent/"mbb-2026-04-30/MBB_WP5_APRIL_CALCULATIONS.json"
quotes_path = next(base.glob("executions/MBB/exec-a1cb*/MBB_RESEARCH_CAFEF_RAW_CLOSE_2022_2026.json"))
economic_path = base/"MBB_WP5_ECONOMIC_INPUT_EXTRACT.md"
revision_path = here/"REV2_QUALIFICATION_RECEIPT.json"
before_path = here/"MBB_SCORE_BAND_SUFFICIENCY_RECEIPT.json"
annual, q1, revision, before = [read(path) for path in (annual_path,q1_path,revision_path,before_path)]
quotes = {row["date"]:row for row in read(quotes_path)["prices"]}
market_marks = [
    ("FY25","ANNUAL","2025-12-31","2026-03-10"),
    ("AGM","MATERIAL_EVENT","2026-04-18","2026-04-20"),
    ("Q1","QUARTERLY","2026-03-31","2026-04-28"),
    ("CASH","MATERIAL_EVENT","2026-07-17","2026-07-17"),
    ("H1","INTERIM","2026-06-30","2026-08-06"),
    ("STOCK_RIGHTS_EX","MATERIAL_EVENT","2026-08-12","2026-08-12"),
    ("STOCK_REGISTERED","MATERIAL_EVENT","2026-09-08","2026-09-08"),
    ("RIGHTS_REGISTERED","MATERIAL_EVENT","2026-10-20","2026-10-20"),
    ("Q3","QUARTERLY","2026-09-30","2026-10-30"),
    ("PLACEMENT_NOTICE","MATERIAL_EVENT","2026-11-10","2026-11-12"),
    ("SCIC_CONTRACT","MATERIAL_EVENT","2026-11-25","2026-11-25"),
    ("PLACEMENT_POST_CUTOFF","MATERIAL_EVENT","2026-12-07","2026-12-08"),
]
source_paths = {
    "FY25":annual_path,"Q1":q1_path,"HISTORICAL":revision_path,"PRICE":quotes_path,
    "H1":economic_path,"Q3":economic_path,"EVENT":economic_path,"NOV_RISK":economic_path,
}
identity = {"ticker":"MBB","sector":"BANK","exchange":"HOSE",
            "securityId":"ff699c86-8eaf-4178-af14-0b38fd5b1255","referenceDate":"2026-11-30"}
index = {"ticker":"MBB","sector":"BANK","cutoff":identity["referenceDate"],"events":[
    {"id":key,"kind":kind,"periodEnd":period,"publishedOn":at,"qualified":True,
     "source":pin(source_paths.get(key,economic_path)),
     "dependencies":["earnings","shares","corporate_actions","price","distributions","scenario"]}
    for key,kind,period,at in market_marks]}
plan = financial_reporting_plan(identity,index)
anchors = []
for row in revision["history"]:
    data = {k:row[k] for k in Anchor.__dataclass_fields__}
    data.update(available=date.fromisoformat(data["available"]),observed=date.fromisoformat(data["observed"]))
    anchors.append(Anchor(**data))

def historical(at):
    return select_history(anchors,date.fromisoformat(at),"pb")

def parameter(value, conservative, adverse, ref, available, population, formula, rationale, trigger, kind="FORECAST"):
    return dict(selected=value,conservative=conservative,adverse=adverse,population=population,
                normalization=formula,rationale=rationale,confidence="LOW" if kind == "CONDITIONAL" else "MEDIUM",
                trigger=trigger,kind=kind,anchors=[dict(ref=ref,availableOn=available)])

def forecast(parameters, decision, downside, upside):
    return dict(version=version,parameters=parameters,decision=decision,downside=downside,upside=upside)

def build(at):
    raw = quotes[at]
    price = raw["raw"]["GiaDongCua"]*1000
    book, shares = annual["bookVndTn"]*1000,annual["shares"]
    earnings = median([v for k,v in annual["normalizedEarningsVndTn"].items() if k in {"lower","upper"}])*1000
    origin, published = "FY25","2026-03-10"
    entitlement = True
    if at >= "2026-04-28":
        book,earnings = q1["common_book"]*1000,earnings+(7.515513-6.567740)*1000
        origin,published = "Q1","2026-04-28"
    if at >= "2026-07-17":
        # Q1 opening balance predates the paid parent cash distribution.
        book -= 8054.999909
    if at >= "2026-08-06":
        # H1 closes June 30. July cash is isolated as a post-balance-sheet
        # clean-surplus bridge, with the unadjusted book kept as sensitivity.
        book = 149336.983-8054.999909
        earnings = median([24912.720,26778.939]) + 15744.575 - 12445.345
        origin,published = "H1","2026-08-06"
    if "2026-08-12" <= at < "2026-09-08":
        entitlement = False
    if "2026-09-08" <= at < "2026-10-20":
        shares = 9263249895
        # Rights are simultaneously ex. A registered stock-only denominator
        # with an unmatched detachable right is not comparable yet.
        entitlement = False
    if at >= "2026-10-20":
        shares = 10068749885
        book += 8054.408400
    if at >= "2026-10-30":
        book = 157016.763
        earnings = 25692.554 if at < "2026-11-09" else median([22762.391,25692.554])
        origin,published = "Q3","2026-10-30"

    pb = historical(at)
    entry = price/(book*10**9/shares)
    relative = pb["selected"] is not None and at >= "2026-08-06"
    payout = median([r["payout"] for r in revision["payout"][:(4 if at >= "2026-07-17" else 3)]])
    current_multiple = min(entry,pb["selected"] if pb["selected"] is not None else (
        annual["paths"]["representative"]["exitPB"] if at < "2026-04-28" else q1["analytical_cases"]["central"]["exit_pb"]))
    known_previous = [r.multiples()["pb"] for r in anchors if r.entitlement_qualified and str(r.observed)<at]
    lower = min(known_previous)
    # One reusable historical funding stress: no incremental asset-growth
    # requirement in the flat case; stressed net cash realization separately.
    lower_multiple = min(lower,current_multiple)
    credit_drag = 2106.006 if at >= "2026-10-30" else (annual["normalizedEarningsVndTn"]["upper"]-annual["normalizedEarningsVndTn"]["lower"])*1000
    issuance = 0
    issue_price = 0
    if "2026-04-20" <= at < "2026-08-12":
        # Lapse case uses actual announced rights terms and role. Pro-rata
        # stock dividends conserve entitlement and are not a loss.
        issuance,issue_price = 805499990,10000
    if at >= "2026-11-12":
        issuance,issue_price = 200000000,15090
    paths = {}
    for scenario, case_earnings, multiple, n, issue in [
        ("selected",earnings,current_multiple,0,0),
        ("unchanged",earnings,entry,0,0),
        ("contraction",earnings-credit_drag,lower_multiple,issuance,issue_price)]:
        proceeds = n*issue/10**9
        schedule = [(case_earnings*payout,0,proceeds if i == 0 else 0,issue,None) for i in range(5)]
        calculated = flat_book(book,case_earnings,shares,price,multiple,schedule)
        years = []
        old_shares = shares
        for row in calculated["rows"]:
            years.append(dict(growth=row["closing"]/row["opening"]-1,dilution=row["newShares"]/old_shares))
            old_shares = row["shares"]
        paths[scenario] = {"flat":calculated,"native":{"id":scenario,"years":years,
              "multipleFactor":multiple/entry,"equivalentDps":[0]*5,"terminalFactor":1,
              "role":{"selected":"INTERIOR","unchanged":"UPPER","contraction":"LOWER"}[scenario]}}
    # The expected path includes published rights conditional dilution before
    # completion; aggregate proceeds and total share increase are applied once.
    if "2026-04-20" <= at < "2026-08-12":
        proceeds = issuance*issue_price/10**9
        funded = flat_book(book,earnings,shares,price,current_multiple,
                           [(earnings*payout,0,proceeds if i == 0 else 0,issue_price,None) for i in range(5)])
        paths["selected"]["flat"] = funded
        paths["selected"]["native"]["years"] = [
            dict(growth=row["closing"]/row["opening"]-1,dilution=row["newShares"]/shares)
            for row in funded["rows"]]
    report_refs = ["FY25",origin,"PRICE"]
    if relative:
        report_refs.append("HISTORICAL")
    if at >= "2026-04-20":
        report_refs.append("EVENT")
    if at >= "2026-11-09":
        report_refs.append("NOV_RISK")
    report_refs = list(dict.fromkeys(report_refs))
    operative_ref = origin
    ref_date = published
    core = {
        "cash_basis":parameter(book*10**9/shares,book*10**9/shares,book*10**9/shares,origin,published,
            "Consolidated parent common book and ordinary entitlement","VND/share", "Book less paid cash or plus completed proceeds when applicable.", "Restatement or entitlement change","ESTIMATE"),
        "discount_rate":parameter(annual["ke"] if origin=="FY25" else .1305,.14,.145,
            "FY25","2026-03-10","Retained sovereign/ERP and original analyst estimation","Nominal common equity rate",
            "Original date-specific RI workpapers provide the central and illustrative stress rates.","Market risk repricing","ESTIMATE"),
        "terminal_growth":parameter(.045,.04,.035,"FY25","2026-03-10","FY2025 retained scenario assumptions","Nominal growth below cost of equity",
            "Retain long-run fade from original model.","Persistent structural growth change"),
    }
    if relative:
        core["historical_pb"] = parameter(pb["selected"],pb["min"],pb["min"],"HISTORICAL",
            max(str(row.observed) for row in anchors if row.entitlement_qualified and str(row.observed)<at),
            "Three date- and entitlement-aligned own-history observations","Median of the prior distinct fiscal-year P/B anchors",
            "Common-book basis with conservative lower observed multiple.","Capital structure or credit regime invalidation","ESTIMATE")
    core["normalized_earnings"] = parameter(earnings,earnings-credit_drag,earnings-credit_drag,origin,published,
        "Audited parent earnings and date-eligible interim changes","FY range midpoint plus latest eligible Q1/H1 comparable change; Q3 credit-adjusted FY normalization",
        "Flat earnings capitalizes no incremental growth franchise.","Recurring spread or credit-cost drift")
    low_value = annual["paths"]["conservative_funded"]["valueVnd"]
    range_values = [annual["paths"][k]["valueVnd"] for k in ("conservative_funded","representative","supportive")]
    if origin == "Q1":
        range_values = [q1["analytical_cases"][k]["intrinsic"] for k in ("conservative_funded","central","supportive")]
        low_value = range_values[0]
    if relative:
        range_values = [book*10**9/shares*pb[k] for k in ("min","selected","max")]
        low_value = range_values[0]
    return dict(at=at, price=price,shares=shares,book=book,earnings=earnings,payout=payout,
        origin=origin,published=published,entryPb=entry,historical=pb,relative=relative,entitlement=entitlement,
        paths=paths,params=core,refs=report_refs,range=range_values,lowValue=low_value,
        cashBridgeBn=8054.999909 if "2026-07-17" <= at < "2026-10-30" else 0,
        placementSensitivity=dict(shares=issuance,price=issue_price),quoteHash=raw["responseSha256"])

def make_packet(rubric, snapshot):
    at = snapshot["at"]
    old = before["actualNative"]["inputs"][rubric]
    payload = deepcopy(old)
    payload.update(modulePath="tools/scoring/isolated/wp5-v30/valuation-research-v20-campaign.ts",
                   refs=snapshot["refs"],locators={ref:pin(source_paths[ref])["path"] for ref in snapshot["refs"]},
                   identity={**old["identity"],"cutoff":at},marketRef="PRICE")
    v = payload["assessment"]
    v["marketRef"] = "PRICE"
    b = v["baseline"]
    b.update(cutoff=at,routes={"A":{},"B":{}},assumptions=[])
    market = b["market"]
    market.update(date=at,price=snapshot["price"],shares=snapshot["shares"],
                  verifiedShares=snapshot["entitlement"],shareBasis="MBB chronological ordinary entitlement "+at)
    packet = v["packet"]
    initial = packet["initial"]
    model = initial["models"][rubric]
    freeze = frozen({"at":at,"origin":snapshot["origin"],"refs":payload["locators"],"quote":snapshot["quoteHash"]})
    terminal = str(date.fromisoformat(at).replace(year=int(at[:4])+5))
    packet["freeze"] = freeze
    initial.update(cutoff=at,market=deepcopy(market),freeze=freeze,terminal=terminal,models={rubric:model},estimates=[])
    initial.pop("provisionalForecast",None)
    model.update(cutoff=at,crossCheck={"rubric":rubric,"model":model["id"],"status":"RESOLVED",
       "refs":snapshot["refs"],"reason":"Compare book-market basis with dated RI where available and historical adverse comparability; model estimates may diverge."},
       counterevidence={"disposition":"BOUNDED_LIMITATION","refs":snapshot["refs"],
         "rationale":"Lower historical multiple, higher credit costs and potential financing differ from the selected path."})
    model.pop("proposal",None)
    model.pop("impairmentAssessment",None)
    core = snapshot["params"]
    ref = snapshot["origin"]
    available = snapshot["published"]
    def assumption(key, value, documentary):
        template = deepcopy(old["assessment"]["baseline"]["assumptions"][0])
        template.update(id=key,value=value,cutoff=at,models=[model["id"]],rubrics=[rubric],refs=[documentary],
            classification="DERIVED",qualification="FACTUAL",unit="VND/share",period=available,
            rationale=core[key]["rationale"],derivation=core[key]["normalization"])
        if key == "historical_pb":
            template["unit"] = "multiple"
        return template
    def estimate(key):
        row = assumption(key,core[key]["selected"],"FY25")
        row.pop("qualification")
        row.update(classification="ANALYST_ESTIMATE",unit="fraction",historicalAnchor="Original March audited baseline RI",
                   alternatives="Existing lower growth and higher cost-of-equity cases",externalAnchor=None)
        return row
    b["assumptions"].append(assumption("cash_basis",core["cash_basis"]["selected"],ref))
    if rubric != "VAL-RET":
        relative = snapshot["relative"]
        model["method"] = "HISTORICAL_NORMALIZED_PB" if relative else "RESIDUAL_INCOME"
        model["dependencies"] = ["cash_basis","historical_pb"] if relative else ["cash_basis","discount_rate","terminal_growth"]
        if relative:
            chosen = snapshot["historical"]["selected"] if rubric=="VAL-PRIMARY" else snapshot["historical"]["min"]
            b["assumptions"].append(assumption("historical_pb",chosen,"HISTORICAL"))
            core = {**core,"historical_pb":{**core["historical_pb"],"selected":chosen}}
            model["relativeReference"] = {"type":"OWN","anchors":[
                {"id":row.period,"available":str(row.available),"observed":str(row.observed),
                 "multiple":row.multiples()["pb"],"basisVerified":row.entitlement_qualified,"ref":"HISTORICAL"}
                for row in anchors if row.period in snapshot["historical"]["eligiblePeriods"]]}
        else:
            initial["estimates"] = [estimate("discount_rate"),estimate("terminal_growth")]
        model["analystForecast"] = forecast({k:core[k] for k in model["dependencies"]},
            "Use the dated representative RI or eligible own-history median against the raw close.",
            "The adverse credit and contraction paths constrain confidence; relative value represents historical context.",
            "Higher value needs sustained funded productivity, not a higher assumed multiple.")
        model["valueRange"] = snapshot["range"]
        if rubric=="VAL-MOS":
            if not relative:
                model["conservativeValue"] = snapshot["lowValue"]
            model["asymmetry"] = {"kind":"RELATIVE" if relative else "ABSOLUTE","contained":False,
                "riskBridge":"Use the observed contraction or retained conservative funded operating path. Existing booked loss stays in opening book. Lower recurring profitability, funding drag and conditional financing are tested once in the path.",
                "relativeAdverseEvidence":"Retained historical lower P/B plus independently dated credit and capital stress."}
    else:
        model["dependencies"] = ["cash_basis"]
        model["method"] = "RESIDUAL_INCOME"
        initial["returnBasis"].update(shareBasis=market["shareBasis"],refs=[ref,"PRICE"])
        bounded = initial["boundedReturn"]
        selected = snapshot["paths"]["selected"]["native"]
        paths = [row["native"] for row in snapshot["paths"].values()]
        g = [y["growth"] for path in paths for y in path["years"]]
        dil = [y["dilution"] for path in paths for y in path["years"]]
        dependencies = {
            "foundation":(core["cash_basis"]["selected"],[core["cash_basis"]["selected"]]*2),
            "cash_basis":(core["cash_basis"]["selected"],[core["cash_basis"]["selected"]]*2),
            "growth":(selected["years"][0]["growth"],[min(g),max(g)]),
            "entitlement":(1,[1,1]),
            "dilution":(selected["years"][0]["dilution"],[min(dil),max(dil)]),
            "distribution":(snapshot["payout"],[0,0]),
            "relative_multiple":(selected["multipleFactor"],[min(p["multipleFactor"] for p in paths),1]),
            "terminal_stub":(1,[1,1]),
            "funding_downside":(snapshot["earnings"],[0,snapshot["earnings"]]),
        }
        params = {}
        rows = {}
        descriptions = {
            "growth":"Flat normalized earnings rolled through common book after cash distributions for five years.",
            "dilution":"Match dated conditional new shares with issue proceeds. Stock dividends are neutral on equivalent-entitlement basis.",
            "distribution":"Matched FY common cash payout funds the book reduction; investor cash credit is zero.",
            "relative_multiple":"Selected dated exit or historical median capped at entry. Historical contraction anchors downside.",
            "terminal_stub":"Exact five-year horizon without an extra terminal adjustment.",
            "funding_downside":"Selected case capitalizes no earnings growth and retains most annual earnings. Historical earnings haircut plus dated issuance scenario tests funding pressure.",
        }
        for k,(val,bounds) in dependencies.items():
            reason=descriptions.get(k,"Retained common book and aligned ordinary share entitlement.")
            anchor="EVENT" if k=="dilution" and "EVENT" in snapshot["refs"] else ref
            anchor_date="2026-04-20" if anchor=="EVENT" else available
            params[k]=parameter(val,bounds[0],bounds[1],anchor,anchor_date,
                "Retained normalized FY and dated interim/event evidence","Clean surplus or stated scenario control",reason,
                "Capital, credit migration, deposit repricing or share entitlement invalidation",
                "CONDITIONAL" if k in {"dilution","funding_downside"} else "FORECAST")
            rows[k]={"status":"QUALIFIED","refs":[anchor],"rationale":reason,"material":True,"bounds":bounds}
        evidence={"status":"QUALIFIED","refs":snapshot["refs"],"rationale":"Historical and corporate-action anchored forecast. Alternative paths can cross bands."}
        bounded.update(issuer="MBB",cutoff=at,informationCutoff=at,model=model["id"],terminal=terminal,
          price=market["price"],marketPrice=market["price"],shares=market["shares"],shareBasis=market["shareBasis"],
          paths=paths,dependencies=rows,proposal=None,scoringBasis="CONSERVATIVE_CASE",
          conservativeCase={**evidence,"scenarioId":"selected","independentlySupported":True},
          uncertainty={**evidence,"complete":False,"boundaryLogic":"Use the selected no-rerating-or-lower path.",
               "coherence":"Earnings and cash flow conserve book; conditional proceeds and shares enter together.","excluded":[]},
          counter={**evidence,"materialContradiction":False},
          analystForecast=forecast(params,"Select flat earnings and historically anchored no-favorable-rerating exit before observing points.",
               "Consider historical contraction, lower earnings and dated conditional financing.",
               "Higher return requires realization of funded earnings or favorable exit evidence."))
    return payload

runner = ["node","tools/scoring/vn30_wr01_native.mjs"]
def execute(payload):
    return json.loads(subprocess.check_output(runner,input=json.dumps(payload),text=True))

by_date = {}
def assess(rubric, entry, assessment, previous, candidates):
    if rubric not in rubrics:
        return {"status":"OUTSIDE_WP5_SCOPE","points":None}
    at=entry["date"]
    bucket=by_date.setdefault(at,{"snapshot":build(at),"rows":{}})
    payload=make_packet(rubric,bucket["snapshot"])
    native=execute(payload)
    row={"assessmentId":assessment,"input":payload,"native":native,"outputHash":frozen(native)}
    bucket["rows"][rubric]=row
    return {"status":"PROPOSED_ONLY","points":None,"proposedPoints":native["points"],
            "band":native["band"],"nativeHash":row["outputHash"],"cutoff":at}
trace = execute_financial_reporting(identity,plan,prior=lambda *_:[],assess=assess,verified=lambda *_:False,
        applicable=lambda *_:"REVIEW_REQUIRED",checkpoint=lambda *_:None)
assert [row["date"] for row in trace["checkpoints"]] == list(by_date)
assert all(row["effective"] is None for row in trace["rows"])
native_cutoffs = {at:{rubric:row["native"]["points"] for rubric,row in val["rows"].items()} for at,val in by_date.items()}

final=by_date["2026-11-30"]["rows"]
controls={}
for name,rubric,change in [
    ("late_anchor","VAL-PRIMARY",lambda p: p["assessment"]["packet"]["initial"]["models"]["VAL-PRIMARY"]["analystForecast"]["parameters"]["cash_basis"]["anchors"][0].update(availableOn="2026-12-08")),
    ("unqualified_comparable","VAL-PRIMARY",lambda p: p["assessment"]["packet"]["initial"]["models"]["VAL-PRIMARY"]["relativeReference"]["anchors"][0].update(basisVerified=False)),
    ("wrong_multiple","VAL-PRIMARY",lambda p: p["assessment"]["baseline"]["assumptions"][-1].update(value=2)),
    ("material_contradiction","VAL-PRIMARY",lambda p: p["assessment"]["packet"]["initial"]["models"]["VAL-PRIMARY"]["crossCheck"].update(status="MATERIAL_CONTRADICTION")),
    ("zero_is_proposal","VAL-MOS",lambda p: None),
    ("unsupported_funding","VAL-RET",lambda p: p["assessment"]["packet"]["initial"]["boundedReturn"]["analystForecast"]["parameters"]["funding_downside"].update(rationale="")),
    ("no_review","VAL-PRIMARY",lambda p: p.update(proposalOnly=False)),
]:
    payload=deepcopy(final[rubric]["input"])
    change(payload)
    controls[name]=execute(payload)
assert controls["zero_is_proposal"]["points"]==0 and controls["zero_is_proposal"]["status"]=="PROPOSED_ONLY"
assert all(controls[k]["points"] is None for k in ("late_anchor","unqualified_comparable","wrong_multiple","material_contradiction","unsupported_funding","no_review"))
result=dict(version=version,identity=identity,approvedScope="ISOLATED_CANDIDATE_ONLY",before=pin(before_path),
  sourceVersions={ref:pin(path) for ref,path in source_paths.items()},trace=trace,checkpoints=by_date,controls=controls,
  nativePoints=native_cutoffs,productionAuthorized=False,independentAcceptance=False)
(here/"MBB_WP5_V30_EXECUTION.json").write_text(json.dumps(result,indent=2,allow_nan=False)+"\n")
print(json.dumps(native_cutoffs,indent=2))
