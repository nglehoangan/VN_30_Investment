"""VCB read-only source and route preparation. Never register, admit or dispatch."""
import hashlib,json,subprocess,sys
from pathlib import Path
from types import SimpleNamespace

OUT=Path(__file__).resolve().parent
ROOT=OUT.parents[2]
assert Path.cwd()==ROOT and not sys.flags.optimize
sys.path[:0]=[str(ROOT),str(ROOT/'tools/scoring'),str(ROOT/'skills/vn30-rollout-orchestrator/scripts')]
from tools.scoring import vn30_score as scoring, vn30_issuer_preparation as bank
from tools.scoring import vn30_company_assessment_prepare as company
from tools.scoring.vn30_wr01_native import FinancialNativeAdapter
from tools.scoring.annual_reassessment import require_financial_execution
from control import pinned
def read(path):
    return json.loads(Path(path).read_bytes())
def pin(p):
    return dict(path=str(Path(p).resolve().relative_to(ROOT)),sha256=hashlib.sha256(Path(p).read_bytes()).hexdigest())
def save(name,value):
    p=OUT/name
    raw=(json.dumps(value,ensure_ascii=False,sort_keys=True,indent=2)+'\n').encode()
    if p.exists():
        if p.read_bytes()!=raw:raise ValueError('Use a separate successor for changed inputs: '+name)
    else:
        with p.open('xb') as f:f.write(raw)
    return pin(p)
def verified(p):
    return json.loads(pinned(ROOT,p))

D=Path('outputs/vn30-rollout/acceptance/vcb-2026-11-30')
U=Path('docs/maintenance/uto-v1')
a=SimpleNamespace(ticker='VCB',cutoff='2026-11-30',universe_version='vn30-20260803-lifecycle-20261130',
                  candidate=D/'VCB_NATIVE_REGISTRY_CATALOG_CANDIDATE.json',previous_proposal=None)
v,req,job,route=scoring.scope(a)
r=job['request']
subject={k:r[k] for k in ['ticker','securityId','exchange','sector','referenceDate','universe']}
assert r['sector']=='BANK' and r['ticker']=='VCB'
mapping=D/'VCB_Q3_MAPPING_20261221.json'
assert pin(mapping)['sha256']=='cd8618cc8655dc4ce8940d57b493f8b0dda4e2ab2cc441691faf8b540df8d5af'
m=read(mapping)
rows=bank.bank_catalog_candidates(m['financialMapping'],m['bankStatementBindings'])
assert rows==m['bankCatalogCandidates'] and len(rows)==7
q3=m['financialSource']['pin']
assert pinned(ROOT,q3).startswith(b'%PDF-')
mirror=D/'VCB_MIRROR_PUBLICATION_RECEIPT_AUTOMATED.json'
doc=next(x for x in read(mirror)['documents'] if x['pdfSha256']==q3['sha256'])
assert doc['periodEnd']=='2026-09-30' and doc['scope']=='CONSOLIDATED'
cap='00398b608ac1b0d6d3aafe958e4d041ee8c1972812550a744c7fb2146c9c7481'
receipt=Path('docs/fundamental-data-engine/scoring-dataset-acceptance/2026-10-30/b6-close-inputs-r1/archive-recovery-additional.json')
record=next(x for x in read(receipt)['records'] if x.get('sha256')==cap and x['ticker']=='VCB')
assert pin(record['path'])['sha256']==cap
extracted=Path('data/manual-extracted-pdf/supplements/2026-10-30-b6-r1/VCB')/(cap+'.json')
data=read(extracted)
assert data['source']['sha256']==cap
cells=data['reports']['bao-cao-bo-sung']['periods']['UNRESOLVED-YEAR-C2']['variants'][0]['groups'][0]['rows']
ratios=[]
for metric,index,value in [('CET1',0,'11.43'),('CAR',2,'11.71')]:
    cell=cells[index]
    assert cell['id']==f'p2:c1:r{index}' and cell['value']==value and cell['lexicalValue']==value.replace('.',',')+'%'
    ratios.append(dict(concept='BANK_REPORTED_'+metric,scope='REGULATORY_CONSOLIDATED',start='2026-06-30',
                       end='2026-06-30',native=value,unit='PERCENT',page=2,framework='TT14_2025_STANDARDIZED',
                       locator=f"Biểu 1 / Hợp nhất / {index+1} / {cell['label']}",mappingRef=cell['id']))
script="""
import {reportedBankCapital} from './src/domain/fundamentals/bank-contract.ts';
import {decimal} from './src/domain/portfolio/values.ts';
const {ratios,rows,cap}=JSON.parse(process.argv[1]);
const amount=k=>decimal(rows.find(r=>r.concept===k).native).mul(decimal('1000000'));
const normalized=Object.fromEntries(rows.map(row=>[row.concept,amount(row.concept).toString()]));
normalized.BANK_LOAN_LOSS_RESERVES=amount('BANK_RESERVE_GENERAL').add(amount('BANK_RESERVE_SPECIFIC')).toString();
for (const r of ratios){
 const result=reportedBankCapital({metric:r.concept.slice(14),value:decimal(r.native).div(decimal('100')).toString(),
 method:'REPORTED',framework:r.framework,scope:'CONSOLIDATED',end:r.end,sourceHash:cap,locator:r.locator});
 if(result.status!=='AVAILABLE') throw Error(result.reason);
 normalized[r.concept]=result.value;
}
console.log(JSON.stringify(normalized))
"""
normalized=json.loads(subprocess.check_output(['node','--import','tsx','--input-type=module','-e',script,json.dumps(dict(rows=rows,ratios=ratios,cap=cap))]))
assert normalized['BANK_REPORTED_CAR']=='0.1171' and normalized['BANK_REPORTED_CET1']=='0.1143'
assert normalized['BANK_LOAN_LOSS_RESERVES']=='31168107000000'
catalog=save('BANK_MAPPING.json',dict(subject=subject,authority='REVIEW_ONLY_NOT_ADMITTED',
    mapping=pin(mapping),statement=dict(pdf=q3,receipt=pin(mirror),listing=doc,cells=rows),
    capital=dict(pdf=pin(record['path']),receipt=pin(receipt),source=record,extraction=pin(extracted),cells=ratios,
    review='Independent AI source review /root/vcb_capital_review. Page 1 June 30 standardized method. Page 2 Circular 14 consolidated rows 1 and 3. No formal admission.'),
    normalized=normalized,units='VND except reported CAR and CET1 as ratios',reserveFormula='GENERAL_PLUS_SPECIFIC_EXCLUDING_MARGIN_LENDING'))
print(catalog)
intake=U/'wr01-VCB-2026-11-30.subject.json'
binding=read(U/'PILOT.json')['intake']
assert pin(intake)['sha256']==binding['inputHash']
s=read(intake)
freeze=verified(s['freeze'])
assert s['freeze']['sha256']==binding['freezeHash']
fr=verified(s['financialReporting'])
trace=require_financial_execution(fr['identity'],s['financialReporting'])
assert fr['identity']['universe']==v.pin
assert trace['coverage']['OPEN']['count']==23 and trace['coverage']['N/R']['count']==0
sg=Path('docs/maintenance/VCB_SG01_PREFLIGHT_20261130.json')
assert pin(sg)['sha256']=='f0fc846631d8e62cdd6ebe61b07446905d4d6d4c1c8e43cfee47dd931f5040a8'
catalogRows=verified(read(sg)['catalog'])['rubrics']
rubrics={}
for row in trace['rows']:
    k=row['rubric']
    assert row['disposition']=='OPEN' and row['effective'] is None and freeze['dependencies'][k]
    rubrics[k]=dict(weight=row['weight'],status='OPEN',reason=row['current']['reason'],
        history=row['historicalApplicabilityStatus'],dependencies=freeze['dependencies'][k],
        nativeOrder=catalogRows[k]['nativeOrder'],admittedTransitions=catalogRows[k]['admittedTransitions'],
        execution='NOT_DISPATCHED_SG01_AND_WR01_REQUIRED')
assert len(rubrics)==23 and sum(x['weight'] for x in rubrics.values())==100
save('RUBRICS.json',dict(fr=s['financialReporting'],freeze=s['freeze'],catalog=read(sg)['catalog'],
    traceDates=[x['date'] for x in trace['checkpoints']],rubrics=rubrics))
bundle=verified(trace['nativeBundle'])
assert 'securityId' not in bundle['identity'] and not bundle['observations']
try:
    FinancialNativeAdapter(job,trace['nativeBundle'])
except ValueError as err:
    assert str(err)=='FR_NATIVE_BUNDLE_IDENTITY'
else:
    raise ValueError('Reconcile existing adapter input before creating a successor')
candidate=save('FR_ADAPTER_INPUT_CANDIDATE.json',dict(bundle,identity=dict(bundle['identity'],securityId=r['securityId']),
    inputs={},analyst=s['analyst'],reviewer=s['reviewer'],predecessor=trace['nativeBundle'],
    scope='ISOLATED_IDENTITY_CHECK_ONLY_NO_ACCEPTED_ASSESSMENTS'))
adapter=FinancialNativeAdapter(job,candidate)
adapter.recheck()
assert not adapter.predecessors
reqs=[]
for cell in rows+ratios:
    reqs.append(dict(itemId=cell['concept'],scope=cell['scope'],start=cell['start'],end=cell['end'],
                     unit='RATIO' if cell in ratios else 'VND',source=cell['mappingRef']))
general=next(x for x in reqs if x['itemId']=='BANK_RESERVE_GENERAL')
reqs.append(dict(general,itemId='BANK_LOAN_LOSS_RESERVES',source=['general','specific']))
events=Path('data/manual-download/VCB/events-2026-09-30_2026-11-30')
issue=events/'VCB_20261103_APPROVAL.json'
assert pin(issue.with_suffix('.pdf'))['sha256']==read(issue)['sha256']
price=verified(m['priceSource']['pin'])
assert price['symbol']=='VCB' and price['prices'][0]['date']==a.cutoff and str(price['prices'][0]['raw']['GiaDongCua'])==m['priceSource']['rawClose']
source=Path('src/infrastructure/source-admission')
services=[source/p for p in ['current-bank-admission.ts','current-bank-dataset.ts','current-bank-scoring.ts','current-dataset.ts','company-bank-incremental.ts']]
formal=scoring.prepare_route(a)
ca=company.prepare_company(a)
assert route is None and formal['status']=='BLOCKED' and ca['status']=='BLOCKED'
save('DOWNSTREAM.json',dict(contract='VCB_PREPARATION_ONLY',admission=False,registration=False,
    scoring=False,publication=False,subject=subject,catalog=catalog,financialRequirements=reqs,
    consumer=dict(ticker=r['ticker'],securityId=r['securityId'],sector='BANK',cutoff=a.cutoff),
    sourceInterfaces=list(map(pin,services)),formalPurpose=req['purpose'],formalRouteCheck=formal,
    companyCheck=ca,companyInput=candidate,companyInputTest='FinancialNativeAdapter constructor and pin recheck passed only. No registered accepted predecessors.',
    companyRemaining='Trusted registered FR execution, security-bound inputs and accepted effective coverage. Original trace unchanged.',
    sourceGap='Both documents need exact native documentId and traceable mirror receipt bindings. Derive vintages from approved roles and IDs only.',
    market=m['priceSource'],shares=m['financialMapping']['shares'],eventEvidence=pin(issue),
    eventScope='Approval for private placement only. Completion not established. Calendar and treasury coverage incomplete. No cutoff carry.',
    executionSubject=pin(intake),sg01=pin(sg)))
print('23 OPEN, no admission or registration. Candidate identity validated.')
