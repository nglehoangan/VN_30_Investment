from tools.maintenance import retained_context as c
from pathlib import Path
import json,subprocess,hashlib,time,fcntl
r=Path(__file__).parent
d=r.parent
lock=open(r/'queue.lock','a')
fcntl.flock(lock,fcntl.LOCK_EX|fcntl.LOCK_NB)
for row in json.loads((d/'QUEUE_RESULTS.json').read_bytes())['results']:
 k=row['ticker']
 out=r/(k+'.json')
 if out.exists():continue
 w=json.loads((d/'annual-research'/f'{k}.json').read_bytes())
 try:
  ctx,files,pins=c.sources(k,w['cutoff'],w['sector'],c.VERSION)
  doc=c.packet(ctx,files,pins,'annual','analyst')
  assert len(w['annual'])==23
  f=d/'disclosures'/f'{k}.reviewed.json'
  idx=json.loads(f.read_bytes()) if f.exists() else {}
  events=[e for e in idx.get('verifiedPostingEvents',[]) if e['kind']=='ANNUAL' and e['qualified'] and e['periodEnd']=='2025-12-31']
  for e in events:assert hashlib.sha256(Path(e['source']).read_bytes()).hexdigest()==e['sha256'] and e['sha256'] in w['periods']['2025']
  g=d/'disclosures'/f'{k}.growth.json'
  if g.exists():calc=json.loads(g.read_bytes())
  else:calc=json.loads(subprocess.check_output(['node','--import','tsx',str(r/'annual.mjs'),k],stderr=subprocess.DEVNULL))
  with out.open('x') as h:json.dump(dict(ticker=k,execution=ctx['executionId'],pins=pins,annualRef=str(d/'annual-research'/f'{k}.json'),events=events,calculation=calc,reused=g.exists(),authority=False,qualifiedScore=None,dependency='T1_SERIES_SCOPE_AND_VINTAGE' if events else 'AUDITED_PUBLICATION_LINK',incremental='INCOMPLETE_DISCLOSURE_INDEX'),h)
  print(k,len(events),len(calc['annual']),out.stat().st_size)
 except Exception as e:print(k,str(e)[:95],type(e).__name__)
