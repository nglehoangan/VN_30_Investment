"""Isolated arithmetic. WP2 funding sensitivity and WP5 residual income equations.
All monetary aggregates in million VND. Model estimates are not reported financials.
"""
import json
from pathlib import Path
D=Path(__file__).resolve().parent
m=json.loads((D/'MARKET.json').read_bytes())
P=m['priceVND']
shares=int(m['result']['shares'])
book=253761146-92442
bv=book*1e6/shares
loans,deposits=1816093286,1781703044
avg=(book+224587750-71521)/2
# PBT after removing all, incremental only, or none of other net income.
roe=[(33032144-x*.8)*4/3/avg for x in [5918858,5918858-2747576,0]]
# H1 reported consolidated regulatory amounts, Q3 scaling sensitivity only
cap,rwa=252649555,2158120481
gap=526277763-135578909
stress=[]
for name,credit,premium,r in [('repeat 9M provision increase',9179836-2337533,.0046,.042),
 ('5% loss on Q3 corporate proxy',.05*.53*loans,.04,.153)]:
 funding=gap*premium*90/365
 loss=credit+funding
 stress.append(dict(case=name,credit=credit,funding=funding,loss=loss,H1CAR=(cap-loss)/(rwa*(1+r)),
 Q3CARproxy=(.1165*rwa-loss)/(rwa*(1+r)),shareOf9MPBT=loss/40440054))
# BANK scenario order: loan & deposit growth, normalized NIM, noninterest/NII,
# CIR, credit charge per avg loan, Ke, terminal growth and terminal ROE
params={'bear':[.04,.04,.026,.19,.35,.012,.17,.03,.10],
 'base':[.085,.085,.029,.22,.33,.007,.14,.045,.15],
 'bull':[.12,.12,.031,.25,.32,.004,.125,.055,.175]}
def case(v):
 growth,deposit,nim,fees,cir,cc,ke,g,troe=v
 l,d,b=loans,deposits,book
 # Earning assets implied by 9M annualized NII/NIM, period-average loan share.
 ratio=((1673525675+loans)/2)/(57178799*4/3/.03)
 w=rwa
 c=w*.1165
 years=[]
 for n in range(1,6):
  def at(x):
   a=l*(1+growth*x/2)
   e=(a/ratio*nim*(1+fees)*(1-cir)-a*cc)*.8*(33032144/33054175)
   return e,w*(1+growth*x)
  x=1
  if c+.5*at(x)[0]<.105*at(x)[1]:
   lo,hi=0,1
   for _ in range(60):
    mid=(lo+hi)/2
    if c+.5*at(mid)[0]>=.105*at(mid)[1]:lo=mid
    else:hi=mid
   x=lo
  e,w=at(x)
  cash=max(0,min(e*3760054/35177663,e-max(0,(.105*w-c)/.5)))
  c+=.5*(e-cash)
  l*=1+growth*x
  d*=1+deposit
  assert c/w>=.105-1e-12
  years.append(dict(year=n,scale=x,loans=l,deposits=d,rwa=w,capital=c,car=c/w,open=b,earnings=e,roe=e/b,eps=e*1e6/shares,distribution=cash,residualPS=(e-ke*b)*1e6/shares))
  b+=e-cash
 pb=(troe-g)/(ke-g)
 end=b*1e6/shares
 value=bv+sum(y['residualPS']/(1+ke)**y['year'] for y in years)+end*(pb-1)/(1+ke)**5
 assert abs(value-(sum(y['distribution']*1e6/shares/(1+ke)**y['year'] for y in years)+end*pb/(1+ke)**5))<1e-5
 eps=years[0]['eps']
 proj=dict(eps=eps,growth=(years[-1]['eps']/eps)**.2-1,dilution=0,payout=0,exitMultiple=end*pb/years[-1]['eps'])
 return dict(inputs=v,years=years,projection=proj,exitPB=pb,flatPBcheck=bv*pb,value=value,mos=1-P/value,irr=(end*pb/P)**.2-1)
cases={k:case(v) for k,v in params.items()}
base=cases['base']['projection']
def irr(eps,growth,dilution,payout,exitMultiple):
 assert payout==0
 return (eps*exitMultiple/P)**.2*(1+growth)/(1+dilution)-1
sens={k:[irr(**(base|{k:cases[i]['projection'][k]})) for i in ('bear','bull')] for k in base}
out=dict(price=P,shares=shares,bvps=bv,entryPB=P/bv,roe=roe,stress=stress,cases=cases,oneVariable=sens,noReratingIRR=base['growth'],
 baseKeSweep={str(k):case(params['base'][:6]+[k]+params['base'][7:])['value'] for k in [.125,.13,.14,.15,.17]})
with (D/'CALCULATIONS.json').open('x') as f:json.dump(out,f,indent=2)
for k,v in cases.items():print(k,v['value'],v['irr'],v['mos'],v['flatPBcheck'],v['years'][-1]['roe'],[round(y['scale'],2) for y in v['years']])
print(roe,stress,sens,base,out['baseKeSweep'])
