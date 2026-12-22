"""Research worksheet only. No native worker or production reads."""
from pathlib import Path
import json, hashlib, sys
from datetime import datetime,timezone
from decimal import Decimal
D=Path(__file__).resolve().parent
R=D.parents[4]
sys.path.insert(0,str(R/'skills/vn30-market-price-corporate-actions/scripts'))
from share_count_carry_forward import assess_share_count
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def get(p):return json.loads(p.read_bytes())
def save(name,obj):
 with (D/name).open('x') as f:json.dump(obj,f,ensure_ascii=False,indent=2)
assert sha(D.parent/'RESEARCH.json')=='2e4ec1f643874d873f90c7a9b6eac8d348ace790b2fdf5f2ecbadea38a9a8936'
for pin in get(D.parent/'SOURCES.json'):
 assert sha(R/pin['path'])==pin['sha256'],pin
market=get(R/'data/market-history/cafef/VCB.json')
row=market['prices'][0]
req=market['requests'][0]['rawResponse']
assert hashlib.sha256(req.encode()).hexdigest()==row['responseSha256']
assert json.loads(req)['Data']['Data'][0]==row['raw'] and row['raw']['Symbol']=='VCB' and row['date']=='2026-11-30'
unit=(D/'sources/cafef.html').read_text()
assert 'Giá (nghìn VNĐ)' in unit and 'item.GiaDongCua' in unit and 'PriceHistory.ashx' in unit
price=int(Decimal(str(row['raw']['GiaDongCua']))*1000)
event=next((R/'data/manual-download/VCB').glob('events-*/VCB_20261103_APPROVAL.pdf'))
assert sha(event)==get(event.with_suffix('.json'))['sha256']
q=R/'outputs/vn30-rollout/acceptance/vcb-2026-11-30/VCB_Q3_MAPPING_20261221.json'
anchor=dict(ticker='VCB',asOf='2026-09-30',shares=get(q)['financialMapping']['shares']['value'],eligibleForOwnerReference=True,sourceReference=str(q.relative_to(R))+'#/financialMapping/shares')
review=dict(ticker='VCB',through=row['date'],reviewedAt=datetime.now(timezone.utc).isoformat(),inventoryReviewed=True,unreviewedRelevantDocuments=[],completeNegativeSearch=False,limitations=['Vietstock calendars incomplete. Reviewed downloaded inventory only. Permission for a future issue is not an issuance. No verified zero treasury flow.'],events=[dict(ticker='VCB',affectsOutstanding=False,sourceReference=str(event.relative_to(R))+' p2',kind='SBV approval of proposed placement only')])
review['from']='2026-10-01'
carry=assess_share_count(anchor,row['date'],review)
assert carry['shares']=='8355675094'
save('MARKET.json',dict(anchor=anchor,review=review,result=carry,priceVND=price,raw=row['raw']['GiaDongCua'],source=row['sourceUrl'],received=row['receivedAt'],response=row['responseSha256'],unitEvidence='sources/cafef.html lines 3664, 3891, 4364',purpose='RETROSPECTIVE_RESEARCH_ONLY'))
