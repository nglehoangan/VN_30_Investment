from pathlib import Path
import hashlib,json,subprocess
from tools.scoring.annual_reassessment import financial_reporting_plan
o=Path(__file__).parent
d=Path('docs/maintenance/vcb-20261130/root-production')
base=Path('data/manual-download/BID/resume-20261230')
raw=json.loads((d/'disclosures/BID.reviewed.json').read_bytes())
receipts=[json.loads(s) for f in ('acquisition','leads') for s in (o/(f+'.jsonl')).read_text().splitlines()]
for r in receipts:
 p=base/(r['sha256']+'.pdf')
 assert r['status']=='200' and hashlib.sha256(p.read_bytes()).hexdigest()==r['sha256']
events=raw['verifiedPostingEvents']
for e in events: assert hashlib.sha256(Path(e['source']).read_bytes()).hexdigest()==e['sha256']
for r,end,date,day in zip(receipts[-2:],['03-31','09-30'],['04-24','10-30'],['04-25','10-31']):
 h=r['sha256']
 events.append(dict(id='BID-'+h,kind='QUARTERLY',periodEnd='2026-'+end,source=str(base/(h+'.pdf')),sha256=h,scope='CONSOLIDATED',publishedOn='2026-'+date,availableBy='2026-'+day,publicationPage=2,statementPage=7,qualified=True,audited=False,precision='DATE_ONLY',dependencies=events[1]['dependencies'],receipt=r))
events.sort(key=lambda a:a['availableBy'])
index=dict(ticker='BID',sector='BANK',cutoff='2026-11-30',events=events,complete=False)
plan=financial_reporting_plan(raw['subject'],index)
pairs={'parent':[[21504918,18085912],[25140037,21504918],[29904264,25212049]],'EPS':[[3314,2699],[3204,2739],[3774,3214]]}
js="""import {pairedGrowth} from './src/domain/current-scoring/gq-research.ts';console.log(JSON.stringify(Object.fromEntries(Object.entries(JSON.parse(process.argv[1])).map(([k,v])=>[k,pairedGrowth(v)]))))"""
growth=json.loads(subprocess.check_output(['node','--import','tsx','--input-type=module','-e',js,json.dumps(pairs)]))
pbt={k:dict(current=a,prior=b,yoy=a/b-1) for k,a,b in [('Q1',8571616,7413125),('Q2',10332918,8625500),('H1initial',18904534,16038625),('H1reviewed',18904589,16038625),('Q3',10578865,7593776),('9M',29483454,23632401)]}
assert pbt['H1reviewed']['current']+pbt['Q3']['current']==pbt['9M']['current']
out=dict(scope='Retrospective research only. DATE_ONLY +1 calendar day for comparison only. No admission or PIT.',index=index,plan=plan,receipts=receipts,pages='FY22/23 p11 FY24/25 p12. Each pair uses the later filing comparative. PBT millions VND interim p7 except reviewed H1 p11.',pairs=pairs,growth=growth,pbt=pbt,capital='FY25 p6 consolidated CAR 9.18%, tier 1 6.45%. Publication unbound. Exclude from T1.',accepted=False)
(o/'bridge.json').write_text(json.dumps(out,indent=2))
print(plan['blocker'],growth,{k:round(a['yoy']*100,2) for k,a in pbt.items()})
