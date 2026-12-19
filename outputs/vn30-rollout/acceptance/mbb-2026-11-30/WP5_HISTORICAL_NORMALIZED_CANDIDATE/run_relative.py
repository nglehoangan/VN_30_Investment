from pathlib import Path
from datetime import date
from hashlib import sha256
import json
from historical_parameter_policy import Anchor,select_history,select_peer,default_parameters,downside_exit,fund_capital_maintenance,funded_loan_plan,residual_impairment,dominance,relative_reference,select_normalized_earnings,retention_after_capital,return_point_in_band

here=Path(__file__).resolve().parent
base=here.parent
p=next(base.glob("executions/MBB/exec-a1cb*/MBB_RESEARCH_CAFEF_RAW_CLOSE_2022_2026.json"))
a=json.loads(p.read_bytes())
close={x["date"]:x for x in a["prices"]}
snapshots=[
    ("FY22","2023-03-17","2023-03-17",75949.094,None,17482.735,4533986133,False),
    ("FY23","2024-03-22","2024-03-22",92738.049,None,20676.788,5214084052,False),
    ("FY24","2025-03-30","2025-03-31",112148.701,None,22633.757,6102272659,False),
    ("FY25","2026-03-10","2026-03-10",136136.030,25692.554,26778.939,8054999909,True),
]
rows=[Anchor(k,date.fromisoformat(published),date.fromisoformat(observed),book,norm,reported,shares,
             close[observed]["raw"]["GiaDongCua"]*1000,close[observed]["responseSha256"],qualified)
      for k,published,observed,book,norm,reported,shares,qualified in snapshots]
cutoff=date(2026,11,30)
pb=select_history(rows,cutoff,"pb")
pe=select_history(rows,cutoff,"normalized_pe")
peer=select_peer([],cutoff,"pb",{"bank":"MBB"})
default=default_parameters(22762.391,157016.763,[.2947],pb,peer)
assert pb["selected"] is None and pe["selected"] is None and default["retention"] is None and default["exitPb"] is None
fixture_rows=[Anchor(f"FY{y}",date(y+1,3,20),date(y+1,3,21),100,10,12,10**9,price,"FIXTURE",True,True)
              for y,price in [(2022,100),(2023,120),(2024,140)]]
assert select_history(fixture_rows,cutoff,"pb")["selected"]==1.2
assert select_history(fixture_rows,cutoff,"normalized_pe")["selected"]==12
issuer={"bank":"TST","market":"FIXTURE","model":"COMMERCIAL","roe":.17,"npl":.02,"car":.11}
comp=[{"bank":name,"market":"FIXTURE","scope":"CONSOLIDATED_COMMON","model":"COMMERCIAL","entitlement":True,
       "source":"FIXTURE","observed":date(2026,11,1),"available":date(2026,11,2),
       "roe":.18,"npl":.018,"car":.115,"pb":m} for name,m in (("AAA",1.1),("BBB",1.2),("CCC",1.3))]
assert select_peer(comp,cutoff,"pb",issuer)["selected"]==1.2
assert select_peer(comp[:2]+[comp[2]|{"car":.20}],cutoff,"pb",issuer)["selected"] is None
assert downside_exit(1.2,1.15,1)==1
assert fund_capital_maintenance(100,1000,.1,4,.1,1)["incrementalFundingNeed"]==7
assert funded_loan_plan(100,115,10,5,2,10,10,10**9)["closingLoansBn"]==113
assert residual_impairment([dict(id="A",qualified=True,loss=10,recovery=1,booked=3,recurring=2)])==4
assert residual_impairment([dict(id="A",qualified=False,loss=10,recovery=1,booked=3,recurring=2)]) is None
assert dominance(90,[80,60],True,True,100)
assert not dominance(90,[80,95],True,True,100)
assert select_normalized_earnings(None,None,10,True)["value"] is None
assert select_normalized_earnings(12,14,16,True)["value"]==12
assert retention_after_capital(10,.6,7)=={"retained":7,"distributable":3,"remainingShortfall":0}
assert return_point_in_band(.10,{"min":2,"max":3},.10,True,.09)==3
assert return_point_in_band(.10,{"min":2,"max":3},.099,True,.09)==2
assert return_point_in_band(.18,{"min":7,"max":7},.17,True,.149) is None
assert return_point_in_band(.18,{"min":7,"max":7},.17,True,.15)==6
issuer_book=157016.763
shares=10068749885
bv=issuer_book*10**9/shares
eps=25692.554*10**9/shares
out={"history":[vars(x)|x.multiples() for x in rows],
     "source":str(p),"sourceHash":sha256(p.read_bytes()).hexdigest(),
     "historySelection":{"pb":pb,"normalizedPe":pe},"peerSelection":peer,
     "broker96": {"publicDate":"2026-11-09","observationDate":"2026-11-06","page":8,
                  "industryMedianPB":None,"issuerSpotPB":1.2,"issuerFiveYearAveragePB":1.4,
                  "issuerFiveYearAveragePE":6.6,"peerMedianPE":7.3,
                  "issuerROE":.229,"peerMedianROE":.189,
                  "qualification":"REFERENCE_ONLY; no independent comparable bank-level screens"},
     "illustrativeNonQualifiedRanges":{"ownBrokerPB":1.4*bv,"ownBrokerPE":6.6*eps,"peerMedianPE":7.3*eps},
     "defaults":default,"reference":relative_reference(issuer_book,25692.554,shares,pb,pe,peer,peer),"primary":"OPEN_NO_ELIGIBLE_COMPARABLE_SET"}
(here/"WS1_RELATIVE_RESULTS.json").write_text(json.dumps(out,default=str,indent=2)+"\n")
print(out["historySelection"],out["illustrativeNonQualifiedRanges"])
