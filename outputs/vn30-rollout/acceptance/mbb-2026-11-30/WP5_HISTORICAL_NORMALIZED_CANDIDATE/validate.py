from pathlib import Path
from hashlib import sha256
import copy,json,subprocess
from historical_normalized import epv,flat_book,scope_status,retained_residual_income

here=Path(__file__).resolve().parent
root=here.parent
def read(path): return json.loads(path.read_bytes())
def native(input):
    return json.loads(subprocess.check_output(["node","tools/scoring/vn30_wr01_native.mjs"],input=json.dumps(input),text=True))
def expect_error(expected,call):
    try:
        call()
    except ValueError as exc:
        assert str(exc)==expected
    else:
        raise AssertionError(expected)

pilot=read(next(root.glob("MBB_WP5_ESTIMATION_PILOT/*WORKPAPERS.json")))
activation=read(Path("docs/fundamental-data-engine/wp5-historical-feasibility/2026-12-14/WP5_V22_ACTIVATION_VALIDATION.json"))
price=pilot["market"]["price"]
shares=pilot["market"]["shares"]
book=pilot["E01"]["septemberCommonBookTn"]*1000
central=pilot["E01"]["centralFY25NormalizedTn"]*1000
adverse=pilot["E01"]["adverseFY25NormalizedTn"]*1000
ke=pilot["E02"]["separateCountryRiskAtPublishedBeta"]
adverse_ke=pilot["E02"]["conservativeAdditive"]
retention=1-pilot["E03"]["FY25ParentCashPayoutProxy"]
cases={}
for name,earn,rate in (("central",central,ke),("adverse",adverse,adverse_ke)):
    required=price*shares*rate/10**9
    cases[name]=dict(rawEPV=epv(earn,shares,rate,0),historicalPayoutEPV=epv(earn,shares,rate,earn*retention),
                     requiredDistributableEarnings=required,breakEvenPayout=required/earn,
                     normalizedEPS=earn*10**9/shares,maximumMaintenanceAtBreakEven=earn-required)
base_flows=[(adverse*(1-retention),0,0,0,None)]*5
multiple_current=price/(book*10**9/shares)
returns={str(exit):flat_book(book,adverse,shares,price,exit,base_flows) for exit in [.85,1,1.10,multiple_current]}
returns["full_retention_no_rerating"]=flat_book(book,adverse,shares,price,multiple_current,[(0,0,0,0,None)]*5)
stored=pilot["integratedScenarios"]["conservative"]
values={str(loss):retained_residual_income(stored,book,pilot["E01"]["startingEarningAssetsProxyTn"]*1000,shares,stored["ke"],loss)
        for loss in [0,stored["timeZeroPermanentLossNoTaxBenefitTn"]*1000]}
assert abs(list(values.values())[-1]["value"]-stored["residualIncomeVnd"])<1e-7
checks=[
 ("invalid_ke", "HNV_EPV_INPUT_DOMAIN", lambda:epv(central,shares,0,0)),
 ("invalid_earnings","HNV_EPV_INPUT_DOMAIN",lambda:epv(0,shares,ke,0)),
 ("bad_share_basis","HNV_EPV_INPUT_DOMAIN",lambda:epv(central,-1,ke,0)),
 ("unsupported_distributions","HNV_EPV_INPUT_DOMAIN",lambda:epv(central,shares,ke,central+1)),
 ("inconsistent_retention","HNV_INCONSISTENT_RETENTION",lambda:flat_book(book,adverse,shares,price,1,[(adverse+1,0,0,0,None)]*5)),
 ("unmodeled_dilution","HNV_FINANCING_WITHOUT_DILUTION",lambda:flat_book(book,adverse,shares,price,1,[(0,0,1,0,None)]*5)),
 ("double_counted_impairment","HNV_DUPLICATE_OR_UNBOUND_LOSS",lambda:flat_book(book,adverse,shares,price,1,[(0,1,0,0,"same-cohort")]*5)),
]
for _,reason,call in checks: expect_error(reason,call)
assert flat_book(book,adverse,shares,price,.5,base_flows)["zeroCredit"]<0
status={
 "VAL-PRIMARY":scope_status(["HNV_SUSTAINABLE_MAINTENANCE_AND_DISTRIBUTABLE_EARNINGS_UNSUPPORTED"],price=price),
 "VAL-RET":scope_status(["HNV_BAND_CHANGING_DISTRIBUTION_AND_EXIT_BOUND_UNSUPPORTED",
                          "HNV_STRESS_CAPITAL_RESPONSE_AND_DILUTION_UNSUPPORTED"],price=price),
 "VAL-MOS":scope_status(["HNV_CONSERVATIVE_REFERENCE_UNSUPPORTED",
                          "VA20_MATERIAL_UNMODELED_CHANNELS_NOT_SHOWN_ADVERSE_ONLY"],price=price,
                         optimistic_value=values["0"]["value"],adverse_only=False)}
evaluations={}
for rubric,s in status.items():
    # Existing native runner/evaluator, registered scope unchanged. Attach only faithfully
    # reproduced scenario data and leave unqualified pro forma operands unpromoted.
    arg=copy.deepcopy(activation["mbb"][rubric]["input"])
    model=arg["assessment"]["packet"]["initial"]["models"][rubric]
    if rubric=="VAL-MOS": model["conservativeValue"]=values["0"]["value"]
    result=native(arg)
    assert not s["admissible"] and result["points"] is None
    evaluations[rubric]={"input":arg,"native":result,"candidateEligibility":s}
# Only mutate an expressly controlled copy. This verifies the native rejects a
# falsely qualified market and an unbound due-diligence forecast reference.
market_control=copy.deepcopy(evaluations["VAL-PRIMARY"]["input"])
market_control["assessment"]["baseline"]["market"]["verifiedShares"]=False
market_control["assessment"]["packet"]["initial"]["market"]["verifiedShares"]=False
assert "PRICE_OR_SHARE_BASIS_UNQUALIFIED" in native(market_control)["routes"]["A"]["gaps"]
ref_control=copy.deepcopy(evaluations["VAL-PRIMARY"]["input"])
ref_control["refs"]=[]
ref_control["refs"].append(ref_control["assessment"]["marketRef"])
assert "MODEL_CROSS_CHECK_UNRESOLVED" in native(ref_control)["routes"]["A"]["gaps"]
output=dict(status="BLOCKED_WITH_EXACT_DEPENDENCIES",bvps=book*10**9/shares, cases=cases,
            returns=returns, conservativeRI=values, actualNative=evaluations,
            controlledChecks=[x[0] for x in checks]+["negative_return","wrong_share_verification","ineligible_ref"],
            qualifiedNumeric=0, readOnly=True)
(here/"CANDIDATE_RECEIPT.json").write_text(json.dumps(output,indent=2)+"\n")
print(json.dumps(dict(bvps=output["bvps"],epv=cases,returns={k:x["zeroCredit"] for k,x in returns.items()},
                      ri={k:x["value"] for k,x in values.items()},native={k:x["native"]["points"] for k,x in evaluations.items()}),indent=2))
