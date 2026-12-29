import json,hashlib,runpy
from decimal import Decimal
from pathlib import Path
root=Path(__file__).parent.parent.relative_to(Path.cwd())
def sha(b):return hashlib.sha256(b).hexdigest()
pins={}
def read(p):
 b=Path(p).read_bytes();pins[str(p)]=sha(b);return b
def load(p):return json.loads(read(p))
v=load(root/'VCB_BANK_VERSION_APPROVED.json')
assert list(pins.values())[0]=='a5c51c15d8f1cc8c4a3594c74101b00ecb81b46ed075aaed066134fa4e6396c2'
s=v['subject'];k=s['ticker'];end=s['referenceDate'];assert (k,end)==('VCB','2026-11-30')
p=next((root.parent/'research').glob('exec-*/MARKET.json'));m=load(p)
cap=load('data/market-history/cafef/VCB.json')
assert cap['symbol']==k and cap['exchange']==s['exchange'] and not cap['conflicts']
r,=[r for r in cap['requests'] if r['url']==m['source']]
assert r['httpStatus']==200 and r['receivedAt']==m['received'] and sha(r['rawResponse'].encode())==r['sha256']==m['response']
row,=json.loads(r['rawResponse'],parse_float=Decimal)['Data']['Data']
assert row['Symbol']==k and row['Ngay']=='30/11/2026' and row['GiaDongCua']*1000==m['priceVND']
html=read(p.parent/'sources/cafef.html').decode().splitlines()
assert 'nghìn VNĐ' in html[3663] and 'PriceHistory.ashx' in html[3890] and 'GiaDongCua' in html[4363]
a=m['anchor'];f,ptr=a['sourceReference'].split('#');mapping=load(f)
assert pins[f]=='cd8618cc8655dc4ce8940d57b493f8b0dda4e2ab2cc441691faf8b540df8d5af'
assert mapping['financialMapping']['shares']['value']==a['shares']
for e in m['review']['events']:
 path=Path(e['sourceReference'].split(' p')[0]);assert sha(read(path))==load(path.with_suffix('.json'))['sha256']
service='skills/vn30-market-price-corporate-actions/scripts/share_count_carry_forward.py'
read(service);review=runpy.run_path(service)['assess_share_count'](a,end,m['review'])
assert all(m['result'][key]==value for key,value in review.items())
common=dict(ticker=k,securityId=s['securityId'])
result=dict(pins=pins,scope='RETAINED_RESEARCH_ONLY',price=dict(**common,date=end,field='GiaDongCua',value=str(m['priceVND']),unit='VND_PER_SHARE',receipt=r['sha256'],receivedAt=r['receivedAt'],pointer='/Data/Data/0/GiaDongCua'),shares=dict(**common,asOf=end,unit='SHARES',value=review['shares'],status=review['status']),review=review,sourceAdmission=False,automaticCarryAuthorized=False,productionActivated=False)
(root/'VCB_S4_REPLAY.json').write_text(json.dumps(result,indent=2)+'\n')
