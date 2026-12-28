import {readFileSync as read,writeFileSync as write} from 'node:fs'
import {createHash} from 'node:crypto'
import assert from 'node:assert/strict'
import {RUBRICS} from './src/domain/scoring/methodology.ts'
import {compoundRatios,assessCapitalAllocation,fullCapitalResearchScore} from './src/domain/current-scoring/capital-allocation-research.ts'
import {portfolioLinkage,resolveBoundedCapitalEffective,ownershipBridge} from './src/domain/current-scoring/capital-allocation-bounded.ts'
const dir='docs/maintenance/vcb-20261130/research/',out=dir+'fy2025-effective/',prev=dir+'exec-531777fb479d96fa2354e7e0/five-final/',pdf='data/manual-download/VCB/VCB_Baocaotaichinh_',a='outputs/vn30-rollout/acceptance/vcb-2026-11-30/'
const hash=x=>createHash('sha256').update(x).digest('hex'),digest=x=>hash(JSON.stringify(x)),pin=p=>hash(read(p)),get=p=>JSON.parse(read(p,'utf8')),save=(name,x)=>{const p=out+name+'.json';write(p,JSON.stringify(x,null,2)+'\n');return pin(p)}
const base=get(prev+'CLOSURE.json'),receipt=pin(prev+'OWNER_PARTIAL_CLOSURE_ACCEPTANCE.json')
assert.equal(receipt,'979aa94f7b043f078b446ebf2517213e162fd2b95c9cde73ce100dfd54ca35f9')
assert.equal(pin(prev+'CLOSURE.json'),'eea1c434fb67993135447c49615285359bd04a6c9ea85cef61819aaa2944074c')
const fy='2026-03-27',end='2026-11-30',events=get(a+'VCB_FR_NATIVE_INDEX.json').events
const fact=(id,source,pointer,publicBy=fy)=>({id,source,pointer,publicBy,classification:'FACT',sha256:pin(source)})
const annual=['9,56,63','10,59,65','9,10,12,59,65,86-88','8,9,11,14,17,29,48-50,56-57,63'].map((pages,i)=>fact('F'+(22+i),pdf+(2022+i)+'_Kiemtoan_Hopnhat.pdf',pages))
annual.push(fact('CPI',prev+'FINAL_THREE_DIAGNOSTIC.json','PSV.annualAverageCPI NSO annual averages p7 (underlying public by FY date)'))
const later=[fact('H1',pdf+'6T_2026_Soatxet_Hopnhat.pdf','13,15,16,49,50',events[1].publishedOn),fact('Q3',a+'VCB_Q3_2026_CONSOLIDATED_DISCLOSURE_SOURCE.pdf','16-20',events[2].publishedOn)]
assert.deepEqual([annual[3],...later].map(x=>x.sha256),events.map(x=>x.sha256))
const shares=[3708877448,4732516571,5589091262,5589091262,8355675094],n=shares[4],cpi=[1.0315,1.0325,1.0363,1.0331]
const series=shares.map((closing,i)=>{
const net=[21996601,29899014,33101027,33831386,35177663][i],fund=[2299162,3344476,2575897,2692912,2975811][i],book=[109186429,135646085,165080490,196209168,224558726][i],minority=[87113,88383,93990,96261,71521][i]
return {year:2021+i,closing,restatedWeighted:shares[Math.min(i+1,4)],net,fund,book,minority,eps:(net-fund)*1e6/n,bvps:(book-minority)*1e6/n,ppop:[38964041,46832309,45858414,45551133,47211823][i],charge:[11478198,9464218,4529947,3314998,3192186][i]}})
function growth(k,start=0,deflate=true){return compoundRatios(series.slice(start+1).map((r,i)=>r[k]/series[start+i][k]/(deflate?cpi[start+i]:1)))}
const bank=[1270359018,1449198899,1673525675].map((loans,i)=>{
const income=[108115840,93654841,105216484][i],cost=[54501409,38249106,46445074][i],nii=income-cost,r=series[i+2]
return {year:r.year,loans,income,cost,nii,afterCharge:nii-r.charge,postProvision:r.ppop-r.charge,capex:[1008160,1480121,1453488][i],saleReceipts:[9435,12504,17231][i],loansPerParentEquity:loans/(r.book-r.minority)}})
const calc={units:'VND million except shares, ratios and normalized VND/share. Weighted denominators use next comparative. CPI annual average approximates year-end book.',series,bank,cpi,nominal:['eps','bvps'].map(k=>growth(k,0,false)),real:['eps','bvps','ppop'].map(k=>growth(k)),recentRealEPS:growth('eps',2),actions:shares.slice(1).map((v,i)=>({issued:v-shares[i],roundingShortfall:shares[i]*[.276,.181,0,.495][i]-(v-shares[i])})),bridge:ownershipBridge(31138474e6/shares[3],series[4].eps,shares[3],0,n-shares[3],n),interim:{h1EpsGrowth:2872/2098-1,h1PpopGrowth:32218105/23455794-1,h1ChargeGrowth:2995727/1561946-1,nineMonthEpsGrowth:3953/3177-1,nineMonthBVPS:(253761146-92442)*1e6/n,loanGrowth:1816093286/1673525675-1,bookComparatorDelta:224587750-224558726},restatements:'FY22 27549914 to 26554538 numerator and 4732516571 to 5589091262. FY23 audit +67824 book and profit. FY24 EPS 5571 to 3727, denominator only.'}
console.log(calc.real,calc.recentRealEPS,calc.actions,calc.interim)
const risk='Nov 3 SBV permission is not placement completion. TCBS 11 observations through Oct 29 only. No comprehensive treasury/calendar response. Reopen on qualified event reconciliation including cancellations, rights, consideration and effective date.'
const link={decision:'Extend customer credit using deposits and retained capital, hold capital against risk',deployed:'FY23–25 loans +403166657. Retained 98332086 to 87822642 FY25 includes 27665838 capitalization, not a capital outflow. Loans/parent equity 7.70→7.45.',outcome:'After funding and provisions NII 49084484→55579224. PPOP grew only 3% vs 31.7% loans. Positive franchise output, no proven marginal spread.',counterevidence:'Lower charges support profit. Mandatory CB transfer outside consolidation leaves exposure. Capex 1453488 vs receipts 17231. Tangible additions 1237452 reductions 773874, exclude unfinished branch works p50 from operating returns. No project IRR or sale gain inferred.',material:true,attribution:'SUPPORTED',refs:['F24','F25']}
const update='H1 NII 36792844 vs 27847345, charges almost doubled. 9M income 108579304 less funding 51400505 less charge 9179836 = 47998963 vs 42504585 less 2337533 = 40167052. PPOP 49619890 vs 35470486. Q3 alone PBT 11217676 vs 11239105 as provisions rose. Mixed persists. 9M capex 1428546, no sale proceeds attributed to earnings.'
const dil='No external capital from three proportional dividends. Ownership retained except rounding below 0.00024% per issue in aggregate. FY25 equity reclassification 27665838, issued equals outstanding, State 74.80%, Mizuho 15% unchanged, no financing cash raised or buyback identified.'
const psv='Same entitlement basis, restated fund deductions and audit correction. Real EPS +9.43% and book +15.90% CAGR. Real PPOP per share +6.27% cumulative despite lower charges boosting profit. FY23 onward real EPS CAGR -0.73% challenges persistence.'
const notes=['FY25 available March 27. Exclude CB and compare interim EPS only YoY before annual fund allocation.','Reconcile pro rata shortfalls 11053,10808,16343 shares, immaterial in aggregate.','Mixed portfolio outcome subject to commissioning, acquisitions and disposals review.','Real earnings and book gains challenged by recent -0.73% real EPS CAGR.','Separate neutrality, compounding and allocation. October observation predates permission.','Maximum FY25 DIL and PSV with limits. Mixed REINV conditional on deployment bridge. Pending carry only through reviewed horizon.']
const criteria={'CA-DIL':['materialEventCoverage','authoritativeTerms','eventValue','netProceedsOrBounds','offsetsBounded','entitlementAligned'],'CA-PSV':['actionsComparable','cycleReviewed','scopeComparable','distinctPerShareCrossCheck'],'CA-REINV':['identifiedDecisions','deployedResources','outcomeLinkage','commissioningReviewed','maAndDisposalsReviewed']}
const approval='data/manual-download/VCB/events-2026-09-30_2026-11-30/VCB_20261103_APPROVAL.pdf'
const flags={approval:pin(approval),path:approval,receipt:pin(approval.replace('.pdf','.json')),role:'Adverse review signal only. Event date distinct from later capture. No positive inference of availability or completion.',api:['9beaf7eb9f5ad07f05867ac2','086b008706d8a9af539fcd83'].map(id=>{const path='outputs/ca-maintenance-20261228/executions/VCB/exec-'+id+'/attempt-0001/RESULT.json';return {path,sha256:pin(path)}})}
function evaluate(current){
 const facts=current?[...annual,...later]:annual,cutoff=current?end:fy,ids=facts.map(f=>f.id)
 const body={sector:'BANK',ticker:'VCB',cutoff,informationCutoff:cutoff,facts,annualCalculations:{...calc,interim:undefined},...(current?{flags,interim:calc.interim}:{})}
 const freeze={...body,sha256:digest(body)},models={'CA-DIST':{}},rows={'CA-DIST':{disposition:'OUT_OF_SCOPE'}}
 for(const id of Object.keys(criteria)){
 const r=RUBRICS.find(r=>r.id===id),income=id==='CA-REINV',issue=id==='CA-DIL',pending=current&&!income
 const rationale=income?[link.deployed,link.outcome,current?update:''].join(' '):pending?risk:issue?dil:psv
 const refs=ids.filter(k=>!income||!['F22','F23','CPI'].includes(k))
 const m={route:'B',points:pending?null:1,band:pending?null:r.bands.find(b=>b.min===1).label,topics:Object.fromEntries(r.topics.map(t=>[t,refs])),rationale,counterevidence:income?link.counterevidence:issue?'Rounding affects small holders and closing treasury balances alone cannot exclude turnover.':'Credit normalization and weaker recent real earnings.',limitation:pending?risk:income?'Portfolio association only. Prudential scope may differ.':'Aggregate economic comparability only. CPI is an annual average.',reopening:income?'Material changes to credit losses, transfer perimeter or deployment.':'Change in entitlements or revised comparatives.',confidence:income?[2,1,1,1,1]:pending?[1,0,0,1,0]:[2,2,1,1,1],criteria:Object.fromEntries(criteria[id].map(k=>[k,!pending])),overlapResolved:true,...(!pending&&!income?{maximum:{prerequisite:r.maximumPrerequisite,rationale,refs}}:{})}
 models[id]={B:m}
 if(pending&&issue)models[id].PROXY={...m,route:'PROXY',proxy:{proxy:'PX05',mode:'CONSERVATIVE',economicScope:'PER_SHARE_OR_SCOPE_AFFECTED',materialDependency:'UNRESOLVED',checks:[],counterReview:risk,routeReview:{rubricId:id,route:'PROXY',improvementRounds:1,originalSearchContinued:false,originalSearchAfterSufficientEvidence:false,reason:risk}}}
 rows[id]={disposition:pending?'RETAIN_NR':'ACCEPTED_WITH_LIMITATIONS',dimensions:notes.map((finding,i)=>({id:'RV0'+(i+1),challenge:['scope','rounding','attribution','cycle','overlap','eligibility'][i],finding,refs:ids})),blockers:[]}
 }
 const initial={ticker:'VCB',cutoff,freeze:freeze.sha256,revision:0,models}
 const review={proposal:digest(initial),freeze:freeze.sha256,revision:0,rows}
 const results=assessCapitalAllocation(freeze,{initial,initialReview:review,finalReview:review},digest,(s,p)=>facts.some(f=>f.source===s&&f.pointer===p&&pin(s)===f.sha256)).filter(r=>r.id in criteria)
 return {freeze,initial,review,results}
}
import {REJ,validateRej} from './src/domain/current-scoring/reasoned-economic-judgment.ts'
const hist=evaluate(false),today=evaluate(true)
const eligible=new Set([...today.freeze.facts.map(f=>f.id),'permission'])
const usable=id=>eligible.has(id)
assert(portfolioLinkage([link],usable))
const evidence=statement=>({statement,refs:['F25','H1','Q3','permission']})
const judgment={methodology:REJ,rubric:'CA-DIL',band:null,judgment:risk,facts:[evidence('Prior issue pro rata. Regulatory consent only.')],calculations:[evidence('8355675094 - 5589091262 = 2766583832. No verified November bridge.')],estimates:[],support:[],counterevidence:[evidence('Prior neutrality cannot qualify future rights.')],limitations:risk,dependency:'Executed terms, proceeds and shareholder rights or complete no-event coverage',whyNoBand:'Cannot bound transfer without execution status',confidence:[1,0,0,1,0]}
const rejReview={checks:Object.fromEntries(notes.map((s,i)=>['RV0'+(i+1),evidence(s)])),disposition:'RETAIN_NR',blockers:[{code:'RB01',challenge:'Completion',requirement:'Bound event economics',defect:'Approval only',effectOnBand:'Neither harmful nor neutral established',alternative:'Review FY25 applicability'}]}
const rej=validateRej(judgment,rejReview,eligible)
assert.deepEqual(rej.gaps,[])
const effective=today.results.map((row,i)=>{
 const historical=hist.results[i],pending=row.id!=='CA-REINV'
 const review={reviewedAt:'2026-12-28',reviewThrough:end,validUntil:end,applicable:true,status:pending?'MATERIAL_REVIEW_PENDING':'UPDATE_PENDING',refs:[...eligible],rationale:pending?'The audited ownership and cycle results remain valid for completed years. Interim EPS and book support persistence, no verified invalidating transfer. Approval remains unresolved. Limit inheritance strictly to cutoff, never carry shares.':update,events:[{date:'2026-08-14',ref:'H1',impact:'BOUNDED',reason:'H1 EPS 2872 vs 2098, higher funding-adjusted income and risk charges. Stable share basis.'},{date:'2026-11-02',ref:'Q3',impact:'BOUNDED',reason:'9M 3953 vs 3177, no annual fund normalization assumed. Separate book revision +29024.'},{date:'2026-11-03',ref:'permission',impact:pending?'UNRESOLVED':'BOUNDED',reason:pending?risk:'No attributable deployment included from proposed financing.'}]}
 return resolveBoundedCapitalEffective(row,historical,historical,review,usable)
})
console.log(effective.map(x=>[x.id,x.points,x.updateStatus,x.currentRoutes.B.gaps]))
const rows=base.rows.map(r=>{const x=effective.find(e=>e.id===r.id);return x?{id:r.id,points:x.points,weight:r.weight,status:'PROVISIONAL',origin:x.basis}:r})
const points=fullCapitalResearchScore(rows),coverage=rows.filter(r=>r.points!==null).reduce((s,r)=>s+r.weight,0)
assert.equal(points,42);assert.equal(coverage,100)
const work=save('WORKPAPER',{reviewer:'Codex separate AI context /root/reviewfy. Analytical review of supplied facts only. RV summaries mapped by analyst, no independent PDF authentication or cryptographic approval.',verdict:'Concur 1 each FY25, direct REINV 1, provisional pending DIL and PSV only through cutoff. DIST unchanged outside review.',calc,link,hist,today,judgment,rejReview,rej,effective,flags,supplementalCAR:[11.39,12.16,11.56].map((percent,i)=>({percent,source:factCar(2023+i)})),mapping:pin(a+'VCB_Q3_MAPPING_20261221.json'),index:pin(a+'VCB_FR_NATIVE_INDEX.json'),FR:pin(out+'FR.json'),implementation:pin(out+'run.mts')})
function factCar(y){const path='data/manual-download/VCB/2026-10-30-source-recovery/VCB_BaocaoTyleAnToanVon_'+y+'.pdf';return {path,page:3,sha256:pin(path),role:'Retrospective risk sensitivity only. Clock not established.'}}
console.log(save('OWNER_RESEARCH_SUBJECT',{ticker:'VCB',securityId:'32002fe9-b6cd-4760-91ba-8b7a59d4758e',universe:base.universe,cutoff:end,resume:true,delegation:'auto',decision:'Accept successor retrospective research only. No formal admission, execution, publication or investment authority.',status:'PENDING_OWNER',priorReceipt:receipt,prior:pin(prev+'CLOSURE.json'),workpaperSha256:work,rows,points,coverage,limits:[base.limitations,risk,'DIL and PSV FY25 baseline dated 2026-03-27 only provisionally retained to cutoff, no current denominator carry. REINV mixed portfolio attribution. No formal PIT claim. All results provisional.']}))
