"""Build retrospective discovery inputs, never self-qualify an OCR extraction."""
import hashlib,json,re,sys
from pathlib import Path
from tools.scoring.annual_reassessment import financial_reporting_plan
def sha(b):return hashlib.sha256(b).hexdigest()
def load(p):return json.loads(Path(p).read_bytes())
def pin(p):return dict(path=str(p),sha256=sha(Path(p).read_bytes()))
out=Path(__file__).parent.relative_to(Path.cwd())
base=out.parent
q=load(base/'QUEUE_RESULTS.json')
m=Path('data/manual-download/manifest.json')
receipts=load(m)['requests']
def prepare(j):
 k=j['ticker'];w=base/'annual-research'/(k+'.json');r=load(w)
 assert r['ticker']==k and r['execution']==j['executionId'] and r['receiptCount']==len(j['receipts'])
 assert sha(Path(j['capitalFile']).read_bytes())==Path(j['capitalFile']).stem
 p=Path('data/manual-extracted-pdf/notes')/(k+'.json')
 notes=load(p);assert notes['ticker']==k
 events=[];leads=[]
 for ix,z in enumerate(notes['documents']):
  i=z.get('identity') or {};h=z['sourceHash']
  # A missing source identity leaves only a discovery lead, never an accepted revision.
  name=Path((z.get('pdfPaths') or [''])[0]).name
  stem=re.fullmatch(re.escape(k)+r'_Baocaotaichinh_(2025_Kiemtoan|6T_2026_Soatxet|Q[123]_2026)(?:_Hopnhat)?[.]pdf',name)
  if not i and stem:
   label=stem.group(1)
   end={'2025_Kiemtoan':'2025-12-31','6T_2026_Soatxet':'2026-06-30','Q1_2026':'2026-03-31','Q2_2026':'2026-06-30','Q3_2026':'2026-09-30'}[label]
  elif i.get('documentType')!='FINANCIAL_STATEMENTS' or i.get('fiscalYear') not in [2025,2026]:continue
  else:end=i['reportingPeriod']['end']
  if not end or end<'2025-12-31' or end>q['cutoff']:continue
  if i:assert i['ticker']==k and h==i['SHA256']
  hits=[dict(pointer='/requests/'+str(a),url=v['url'],receivedAt=v.get('retrievedAt'),status=v['status']) for a,v in enumerate(receipts) if v['ticker']==k and v.get('sha256')==h]
  kind='QUARTERLY' if stem and stem.group(1).startswith('Q') else 'ANNUAL' if end.endswith('12-31') else 'INTERIM' if end.endswith('06-30') else 'QUARTERLY'
  e=dict(id=k+'-'+h,kind=kind,periodEnd=end,source=str(p)+'#/documents/'+str(ix),sha256=h,identity=i or None,periodBasis='IDENTITY' if i else 'FILENAME_HINT_ONLY',receipts=hits,paths=z.get('pdfPaths'),publishedOn=None,signedOn=None,availableBy=None,qualified=False,dependencies=[])
  events.append(e)
  e['postingLeads']=[]
  for page in z['pages'][:4]:
   flat=' '.join(page['text'].split())
   for match in re.finditer(r'(?:thông tin này|thông tin trên).{0,80}?(?:trang|website).{0,75}?(\d{1,2} *[./] *\d{1,2} *[./] *2026)',flat,re.I):
    e['postingLeads'].append(dict(page=page['page'],statement=match.group(0)))
  for pg in z['pages'][:6]:
   text=' '.join((pg.get('text') or '').split())
   for a in re.finditer('trang (?:thông tin|điện tử)|website|published on|đã được công bố|được đăng tải',text,re.I):
    leads.append(dict(hash=h,page=pg['page'],snippet=text[max(a.start()-45,0):a.end()+110]))
 idx=dict(ticker=k,sector=r['sector'],cutoff=q['cutoff'],complete=False,events=sorted(events,key=lambda a:(a['periodEnd'],a['id'])))
 plan=financial_reporting_plan(dict(ticker=k,sector=r['sector'],referenceDate=q['cutoff']),idx)
 record=dict(index=idx,plan=plan,notes=pin(p),manifest=pin(m),research=pin(w),unreviewedLeads=leads)
 (out/(k+'.json')).write_text(json.dumps(record,ensure_ascii=False,indent=2)+'\n')
 print(k,len(events),len(leads),flush=True)
if __name__=='__main__':
 for j in sorted(q['results'],key=lambda j:j['ticker'] not in ('BID','HPG')):prepare(j)
