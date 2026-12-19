"""Bridge mock economic inputs into the existing native runner. No authority or persisted scores."""
import copy,json,subprocess
from pathlib import Path
from historical_normalized import epv,flat_book,primary_band,mos_band,decision_sufficiency
here=Path(__file__).resolve().parent
candidate=json.loads((here/"CANDIDATE_RECEIPT.json").read_bytes())
initial_fixture=candidate["actualNative"]["VAL-RET"]["input"]
price=100
shares=10**9
ke=.10
book=100
refs=["CONTROLLED_FIXTURE_ONLY"]
reason="Controlled domain example with fixed inputs, used to validate contract mechanics only."
cutoff="2026-11-30"
market=dict(initial_fixture["assessment"]["baseline"]["market"],ticker="TST",price=price,shares=shares,shareBasis="FIXTURE")
def operand(key,value,model,rubric):
    return dict(id=key, value=value, unit="VND/share" if key=="normalized_eps" else "multiple",
                period=cutoff, cutoff=cutoff, classification="DERIVED", qualification="FACTUAL",
                refs=refs, rationale=reason, derivation=reason, materiality=reason, downside=reason,
                counterevidence=reason, sensitivity=reason, scope="CONTROLLED", commonDependency=key,
                limitations=reason, fresh=True, models=[model], rubrics=[rubric])
def proposal(points,label):
    return dict(points=points,band=label,basisPrice=price,basisShares=shares,rationale=reason,
                higher=reason,lower=reason,strongerEvidence=False)
def result(input):
    return json.loads(subprocess.check_output(["node","tools/scoring/vn30_wr01_native.mjs"],
                                              input=json.dumps(input),text=True))
assert [primary_band(v,100) for v in [69,70,80,90,97,103,115]]==[
    "Clearly overvalued","Very expensive","Expensive","Slightly expensive","Fair","Moderately attractive","Attractive"]
assert mos_band(100,100,True)=="Poor asymmetry"
assert mos_band(150,100,False)=="Balanced/fair"
assert decision_sufficiency({"base":"Below 8%","other":"8% to below 12%"},"base")["disagreements"]==["other"]
receipts={}
for rubric,points,label in [("VAL-PRIMARY",4,"Fair"),("VAL-RET",0,"Below 8%"),("VAL-MOS",0,"Poor asymmetry")]:
    arg=copy.deepcopy(initial_fixture)
    arg.update(rubric=rubric,refs=refs,identity={"ticker":"TST","cutoff":cutoff})
    a=arg["assessment"]
    a["marketRef"]=refs[0]
    baseline=a["baseline"]
    baseline.update(ticker="TST",market=market,routes={"A":{},"B":{}},assumptions=[])
    prod=a["packet"]["initial"]
    prod.update(ticker="TST",market=market,estimates=[],provisionalForecast=None)
    prod.pop("provisionalForecast")
    prod["returnBasis"]=dict(shareBasis="FIXTURE",proRataNeutral=True,noDoubleDilution=True,
                            terminalExtension=reason,cashTiming=reason,refs=refs)
    id="HNV-CONTROLLED-"+rubric
    model=dict(id=id,method="NORMALIZED_EARNINGS",rubric=rubric,route="A",cutoff=cutoff,dependencies=[],qualifiedScope=True,
               crossCheck=dict(rubric=rubric,model=id,status="RESOLVED",refs=refs,reason=reason),
               counterevidence=dict(disposition="BOUNDED_LIMITATION",refs=refs,rationale=reason),
               maximumSupported=False,impairmentReviewed=True)
    prod["models"]={rubric:model}
    if rubric!="VAL-RET":
        earn=10 if points==4 else 7
        expected_value=epv(earn,shares,ke,0)
        label=primary_band(expected_value,price) if rubric=="VAL-PRIMARY" else mos_band(expected_value,price,False)
        baseline["assumptions"]=[operand("normalized_eps",earn,id,rubric),operand("fair_pe",1/ke,id,rubric)]
        model.update(dependencies=["normalized_eps","fair_pe"],proposal=proposal(points,label))
        if rubric=="VAL-MOS":
            model["impairmentAssessment"]=dict(treatment="REFLECTED_IN_MODEL",refs=refs,lossBridge=reason)
    else:
        evidence=dict(status="QUALIFIED",refs=refs,rationale=reason)
        start=flat_book(book,6,shares,price,1,[(2,0,0,0,None)]*5)
        annual=[dict(growth=x["retained"]/x["opening"],dilution=0) for x in start["rows"]]
        b=prod["boundedReturn"]
        b.update(issuer="TST",model=id,marketPrice=price,shares=shares,shareBasis="FIXTURE",
                 dependencies={k:dict(**evidence,material=True,bounds=[0,1]) for k in
                               ["foundation","growth","entitlement","dilution","distribution","relative_multiple","terminal_stub","funding_downside"]},
                 uncertainty=dict(**evidence,complete=False,coherence=reason,boundaryLogic=reason,excluded=[]),
                 investorEntitlement=dict(comparableBasis=True,noDoubleDilution=True,rationale=reason),
                 counter=dict(**evidence,materialContradiction=False),
                 conservativeCase=dict(**evidence,scenarioId="selected",independentlySupported=True),
                 proposal=proposal(points,label),scoringBasis="CONSERVATIVE_CASE")
        b["paths"]=[dict(id=name,years=annual,multipleFactor=factor,terminalFactor=1,equivalentDps=[0]*5,role=role)
                   for name,factor,role in [("downside",.8,"LOWER"),("selected",1,"INTERIOR"),("illustration",2,"UPPER")]]
        expected_value=start["exitPrice"]
    out=result(arg)
    assert out["points"]==points,(rubric,out)
    assert out["route"]=="A"
    if rubric=="VAL-RET":
        actual=out["routes"]["A"]["boundedReturn"]
        assert abs(actual["qualifiedBase"]-start["zeroCredit"])<1e-12
        assert actual["alternativeRangeGaps"]
    receipts[rubric]=dict(native=out,input=arg,historicalNormalizedValueOrExit=expected_value,kind="CONTROLLED_FIXTURE_ONLY")
(here/"WS2_NATIVE_RECEIPTS.json").write_text(json.dumps(receipts,indent=2)+"\n")
print({k:v["native"]["points"] for k,v in receipts.items()})
