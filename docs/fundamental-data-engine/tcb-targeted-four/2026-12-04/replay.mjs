import assert from 'node:assert/strict';
import {runInNewContext} from 'node:vm';
import {readFileSync,realpathSync} from 'node:fs';
import {createHash} from 'node:crypto';
import {createRequire} from 'node:module';
import {resolve} from 'node:path';
import {pathToFileURL} from 'node:url';
const vr=createRequire(realpathSync(resolve('node_modules/vitest/package.json')));
const vite=createRequire(vr.resolve('vite/package.json'));
const {createJiti}=await import(pathToFileURL(vite.resolve('jiti')).href);
const jiti=createJiti(import.meta.url,{alias:{'@':resolve('src')},fsCache:false});
const load=name=>jiti.import(resolve('src/domain/current-scoring',name+'.ts'));
const docs='docs/fundamental-data-engine/';
const here=docs+'tcb-targeted-four/2026-12-04/';
const priorDir=docs+'tcb-final-six/2026-12-04/';
const pins={};
const sha=b=>createHash('sha256').update(b).digest('hex');
const canonical=v=>Array.isArray(v)?v.map(canonical):v&&typeof v==='object'
  ?Object.fromEntries(Object.keys(v).sort().map(k=>[k,canonical(v[k])])):v;
const digest=v=>sha(JSON.stringify(canonical(v)));
function read(key,path) {
  const bytes=readFileSync(path);
  pins[key]={path,sha256:sha(bytes)};
  return JSON.parse(bytes);
}
const {candidate:prior,candidateHash:priorHash}=read('previous',priorDir+'TCB_FINAL_23_RUBRIC_RESEARCH_CANDIDATE.json');
const approval=read('previousApproval',priorDir+'TCB_FINAL_23_RUBRIC_RESEARCH_ACCEPTANCE_RECEIPT.json');
assert.equal(priorHash,'5b6969ff2702798c34a02a873960e15409ca05996750a056a28474691e71696d');
assert.equal(digest(prior),priorHash);
assert.equal(approval.candidate.sha256,pins.previous.sha256);
assert.equal(approval.candidate.canonicalHash,priorHash);
const scope=read('scope',here+'equity-s1-s5-assessment.scope.json');
const pdfScope=read('pdfScope',here+'read-pdf-json-first.scope.json');
for(const {request} of [scope,pdfScope]) assert.deepEqual(
  [request.ticker,request.sector,request.referenceDate,request.purpose,request.universe],
  ['TCB','BANK','2026-11-30','RETROSPECTIVE_RESEARCH',prior.identity.universe]);
const cutoff=scope.request.referenceDate;
const {sources:issuer,accessedOn}=read('issuer',here+'TCB_ISSUER_SOURCE_READBACK.json');
const acb=read('acb',docs+'acb-final-23-rubric-research/2026-11-30/ACB_FINAL_23_RUBRIC_RESEARCH_RESULT.json').ledger.find(r=>r.id==='CA-REINV');
const acbRej=read('acbRej',docs+'acb-wp5-wp6-wp7/2026-11-30/ACB_WP7_CAPITAL_ALLOCATION_REJ_FY2025.json')['CA-REINV'];
assert.deepEqual([acb.route,acb.historicalPoints,acb.directCurrentPoints,acb.score.validity,acbRej.result.points],
  ['REJ v1',1,null,'PROVISIONAL',1]);
const notes=read('notes','data/manual-extracted-pdf/notes/TCB.json').documents;
function checkPage(suffix,page,...texts) {
  const doc=notes.find(d=>d.pdfPath?.endsWith(suffix));
  const text=doc.pages.find(p=>p.page===page).text;
  assert(texts.every(token=>text.includes(token)),suffix+' page '+page);
  return {pdfPath:doc.pdfPath,sourceHash:doc.sourceHash,page};
}
const locators={
  parentAnnual:checkPage('2025_Kiemtoan_Congtyme.pdf',60,'20.305.056','45.854.034','7.086.240','36.528.558'),
  parentPayment:checkPage('6T_2026_Soatxet_Congtyme.pdf',58,'4.960.368','12.391.897','53.285.563'),
  parentCash:checkPage('6T_2026_Soatxet_Congtyme.pdf',8,'3.909.425','95.127.975'),
  parentLadder:checkPage('6T_2026_Soatxet_Congtyme.pdf',82,'21.164.405','58.882.407'),
  compensationEarlier:checkPage('2023_Kiemtoan_Hopnhat.pdf',70,'6.573.569'),
  compensationLatest:checkPage('2025_Kiemtoan_Hopnhat.pdf',75,'7.109.261','6.894.019'),
};
const disc={pbt:25423.288,tax:5118.232,npat:20305.056,openingRetained:36528.558,reserves:[2030.506,1827.455,35.379],
  priorPayment:7086.240,outstanding:7086240414,entitlement:700,recordDate:'2026-05-20',paymentDate:'2026-06-10',
  h1Npat:12391.897,h1ReportedPayment:4960.368,h1EndRetained:53285.563,h1Cash:3909.425,h1CentralBankDeposits:95127.975,
  h1ParentMonthGap:-21164.405,h1ParentNextTwoMonthGap:-58882.407,h1GroupCar:.1495,q3GroupCar:.15,
  verifiedStandaloneRegulatoryHeadroom:null};
disc.available=disc.openingRetained+disc.npat-disc.reserves.reduce((a,b)=>a+b,0)-disc.priorPayment;
disc.payment=disc.outstanding*disc.entitlement/1e9;
disc.payoutOverNpat=disc.payment/disc.npat;
disc.payoutOverAccountingAvailable=disc.payment/disc.available;
disc.parent90dGap=disc.h1ParentMonthGap+disc.h1ParentNextTwoMonthGap;
disc.h1GrossCashAndCentralBankDeposits=disc.h1Cash+disc.h1CentralBankDeposits;
assert(Math.abs(disc.pbt-disc.tax-disc.npat)<1e-8);
assert(Math.abs(disc.available-45854.034)<1e-8);
assert(Math.abs(disc.available+disc.h1Npat-disc.h1ReportedPayment-disc.h1EndRetained)<1e-8);
assert.equal(Math.round(disc.payment*1000)/1000,disc.h1ReportedPayment);
const pricefile=read('cafef',docs+'tcb-fy2025-bq-eq/2026-12-03/sources/TCB.json');
assert.equal(pricefile.symbol,'TCB');
const esopInput=[
  {date:'2023-11-20',year:2023,n:3517238514,m:5272297,p:null,earnings:17955.802,wages:6573.569,dateBasis:'Reported completion; gross proceeds unverified'},
  {date:'2024-11-21',year:2024,n:7045021622,m:19830117,p:10000,earnings:21486.928,wages:6894.019,dateBasis:'Event-window proxy; final reallocation date not certified'},
  {date:'2025-08-04',year:2025,n:7064851739,m:21388675,p:10000,earnings:25254.851,wages:7109.261,dateBasis:'Reported completion'},
];
const events=esopInput.map(e=>{
  const quote=pricefile.prices.find(r=>r.date===e.date);
  assert(quote&&quote.raw.Symbol==='TCB'&&quote.receivedAt&&quote.responseSha256);
  const v=quote.raw.GiaDongCua*1000;
  const post=p=>(e.n*v+e.m*p)/(e.n+e.m);
  const transfer=p=>e.n*(v-post(p))/1e9;
  const gross=e.p===null?null:transfer(e.p);
  return {...e,v,receivedAt:quote.receivedAt,responseSha256:quote.responseSha256,sourceUrl:quote.sourceUrl,
    post:e.p===null?null:post(e.p),issueDiscount:e.p===null?null:1-e.p/v,grossTransferBn:gross,zeroProceedsSensitivityBn:transfer(0),
    relativeToOldValue:gross===null?null:gross*1e9/(e.n*v),relativeToEarnings:gross===null?null:gross/e.earnings,
    relativeToPayroll:gross===null?null:gross/e.wages,ownership:e.m/(e.n+e.m)};
});
const combinedNoBenefitBn=events.reduce((sum,e)=>sum+(e.grossTransferBn??e.zeroProceedsSensitivityBn),0);
const esop={events,combinedNoBenefitBn,noBenefitOverSumEarnings:combinedNoBenefitBn/events.reduce((sum,e)=>sum+e.earnings,0),
  noBenefitOverSumPayroll:combinedNoBenefitBn/events.reduce((sum,e)=>sum+e.wages,0),zeroProceedsIllustrationBn:events.reduce((sum,e)=>sum+e.zeroProceedsSensitivityBn,0),
  ownership:1-events.reduce((prod,e)=>prod*(1-e.ownership),1),
  indicativeKnownGrossTransferBn:events.reduce((sum,e)=>sum+(e.grossTransferBn??0),0),
  projected30kIllustrationBn:7064851739*(30000-(7064851739*30000+21388675*10000)/(7064851739+21388675))/1e9,
  confirmedEmployeeOffset:null};
const {evaluateRiskGovernance}=await load('risk-governance-research');
const {assessCapitalAllocation}=await load('capital-allocation-research');
const {assessReasonedRiskDistribution}=await load('reasoned-risk-distribution');
const {validateRej,resolveRej}=await load('reasoned-economic-judgment');
const {aggregateResearchEffectiveScores}=await load('research-effective-score');
read("c3",prior.pins.c3.path);
read("ledger",prior.pins.ledger.path);
for(const name of ['risk-governance-research','capital-allocation-research','reasoned-risk-distribution',
  'public-proxy-review','reasoned-economic-judgment','research-effective-score']){
  const path='src/domain/current-scoring/'+name+'.ts';
  pins[name]={path,sha256:sha(readFileSync(path))};
}
const freezeId=digest(pins);
const issuerFacts=Object.entries(issuer).filter(([id])=>id!=='sustainabilityPdf').map(([id,[source,pointer,detail]])=>({
  id,source,pointer,detail,publicBy:id==='security2026'?'2026-06-13':id==='backup'?'2026-08-20':
    ['standalone','bos'].includes(id)?'2026-04-03':id==='agm'?'2026-04-25':id==='div'?'2026-05-12':null,
  classification:'FACT',state:'OBSERVED',kind:id==='it'?'CONTROL_EFFECTIVENESS':'ISSUER_DISCLOSURE',topic:id,evidence:'PRIMARY',
  receivedOn:accessedOn
}));
const inheritedFreeze=read('priorPacket',docs+'tcb-research-scorecard-closure/2026-12-04/TCB_23_RUBRIC_RESEARCH_CANDIDATE.json').candidate.inputs.freeze;
assert.equal(pins.priorPacket.sha256,prior.predecessor.sha256);
const facts=[...inheritedFreeze.facts,...issuerFacts.map(({publicBy,...row})=>({...row,
  // Unknown first-public dates are kept in the registry; this is the actual retrospective
  // information bound, never a November-eligible historical source clock.
  publicBy:publicBy??accessedOn}))];
const freeze={...inheritedFreeze,cutoff,informationCutoff:accessedOn,sha256:freezeId,facts};
const usable=id=>facts.some(row=>row.id===id)||Object.hasOwn(pins,id);
const known=(source,pointer)=>facts.some(row=>row.source===source&&row.pointer===pointer);
const checkDimensions=(findings,refs)=>findings.map((finding,i)=>({
  id:'RV0'+(i+1),challenge:['Period','Source scope','Economic effect','Outcome versus intent','Counterevidence','Disposition'][i],
  finding,refs:i===1?[]:refs
}));
const R='RG-RISK', D='CA-DIST', I='CA-REINV', L='CA-DIL';
const risks=[
  ['CYBER','Security interruption','IT_AVAILABILITY','FY2025 issuer reported zero system availability impact across the detected cohort; no comparable 2026 outcome series.',['it','security2026']],
  ['OPERATIONS','Process or failover disruption','SERVICE_PROCESS','August backup testing notice establishes a planned test, with no observed effectiveness result.',['backup','bos']],
  ['FRAUD','Customer impersonation or loss','FRAUD_LOSS','2,642 malicious channels mitigated; realized loss reduction was qualitative.',['it','risk']],
  ['RELATED_PARTY','Preferential pricing or conflict','RPT_TRANSFER','Audit follow-up and transaction disclosure occurred; issuer did not establish transaction-specific economics or recusal outcome.',['bos','rpt']],
  ['ECOSYSTEM','Cross-entity data exposure','CROSS_ENTITY_EXPOSURE','64 vulnerabilities and nine critical issues were remediated in FY2025; current residual exposure is unbounded.',['it','subs']],
];
function enterprise(reviewCutoff) {
  const historical=reviewCutoff==='2025-12-31';
  const channels=risks.map(([id,exposure,consequenceType,effect,refs],i)=>{
    const used=historical?refs.filter(ref=>!['security2026','backup','rpt'].includes(ref)):refs;
    return {id,exposure,trigger:'Adverse event within the disclosed exposure population',transmission:exposure,loss:consequenceType,
      owner:R,priorTreatment:'Separate from WP2 credit or liquidity and RG-GOV process scoring.',consequenceType,
      control:{stage:historical&&i===0?'EVIDENCED_EFFECTIVE':i===1?'PLANNED':'IMPLEMENTED',
        refs:used,through:i===0?'2025-12-31':reviewCutoff,detail:effect,
        effectiveness:i===0?'Availability outcome only for detected FY2025 cohort.':effect},
      remaining:'Residual losses, coverage and later outcomes may differ.',severity:'Elevated possible impairment',
      plausibility:'Issuer disclosed exposure or response',horizon:'Assessed period only',materiality:effect,
      counterevidence:effect,distinct:true,refs:used,conclusion:effect,reviewerDisposition:'Bounded to reviewed disclosure'};
  });
  const refs=['it','risk','bos'];
  const rationale='Significant observed exposure with implemented FY2025 controls and demonstrated cohort availability outcomes; residual operator, fraud, ecosystem and related-party channels remain.';
  const initial={ticker:'TCB',cutoff:reviewCutoff,freeze:freezeId,revision:0,candidates:{[R]:{A:{
    route:'A',points:2,band:'ELEVATED_CONTROLLED',researchStatus:'ELEVATED_CONTROLLED',
    topics:{residual_risks:refs,mitigation:refs,distinct_channels:refs},channels,rationale,
    lower:'Recorded remediation and availability outcomes oppose blanket weak controls.',
    higher:'Reported credential exposure, high-risk attempts and related-party uncertainty oppose a moderate or low-risk profile.',
    counterevidence:'Availability addresses one impact dimension; fraud and data harm can occur without downtime.',
    limits:historical?'FY2025 measured evidence, published later and assessed retrospectively.':'Measured FY2025 control effectiveness cannot be extended through November 2026 by an announcement.',
    confidence:[2,1,1,1,1],confidenceRationale:'Issuer outcome, limited period and incomplete enterprise loss measurement.',
    materialContradiction:false
  }}}};
  const review={proposal:digest(initial),freeze:freezeId,revision:0,rubrics:{[R]:{
    disposition:'ACCEPTED_WITH_LIMITATIONS',limits:initial.candidates[R].A.limits,blockers:[],
    dimensions:checkDimensions(risks.map(r=>r[3]).concat(rationale),refs)
  }}};
  const packet={initial,initialReview:review,finalReview:review};
  const result=evaluateRiskGovernance({...freeze,cutoff:reviewCutoff},packet,{rows:[],joint:{}},digest,known).find(row=>row.id===R);
  return {packet,result};
}
const riskCurrent=enterprise(cutoff),riskHistorical=enterprise('2025-12-31');
assert.deepEqual([riskCurrent.result.points,riskHistorical.result.points],[null,2]);
const standardInitial=structuredClone(prior.inputs.caPacket.initial);
standardInitial.freeze=freezeId;
standardInitial.models=Object.fromEntries([I,D,L].map(id=>[id,standardInitial.models[id]]));
const standardReview=structuredClone(prior.inputs.caPacket.finalReview);
standardReview.rows=Object.fromEntries([I,D,L].map(id=>[id,standardReview.rows[id]]));
standardReview.rows["CA-PSV"]={disposition:"OUTSIDE_TARGET_SCOPE",dimensions:[],blockers:[]};
standardReview.freeze=freezeId;
const limitations={
  [D]:'Audited and AGM-approved distributable accounting earnings reconcile and the June payment is verified. The standalone H1 90-day net maturity deficit is VND 80,046.812bn. No qualified standalone capital/RWA headroom or accessible funding cushion closes that gap; group CAR cannot substitute.',
  [I]:'FY2025 commissioning link supports a mixed portfolio band. The incremental period does not supply updated attributable operating outcomes, so retain the dated basis provisionally.',
  [L]:'Actual quotes improve event-level estimates; the 2024 final event date, 2023 actual proceeds, comparable restrictions and net transfer remain unresolved. Neither an existing documented immateriality ceiling nor verified cohort offsets clears the downside.',
  [R]:'Measured efficacy covers FY2025. Later implementation and testing announcements do not establish loss or continuity effectiveness through November; residual fraud, customer-data and related-party impacts are unbounded.',
};
const newRefs={[D]:['standalone','agm','div'],[I]:['rd','it','subs'],[L]:['esop2023','esop2024','hr']};
for(const id of [D,I,L]){
  for(const model of Object.values(standardInitial.models[id])) {
    model.limitation=limitations[id];
    model.rationale=limitations[id];
    model.topics=Object.fromEntries(Object.keys(model.topics).map(topic=>[topic,newRefs[id]]));
    if(id===D) model.criteria.paidVsAnnounced=true;
    if(id===I) {model.criteria.deployedResources=true;model.criteria.commissioningReviewed=true;}
  }
  standardReview.rows[id].blockers=[{code:'RB03',finding:limitations[id]}];
}
standardReview.proposal=digest(standardInitial);
const standardPacket={initial:standardInitial,initialReview:standardReview,finalReview:standardReview};
const standards=assessCapitalAllocation(freeze,standardPacket,digest,known);
const standard=id=>standards.find(row=>row.id===id);
function fallback(id,base,rows,support,calc,against) {
  const initial=structuredClone(base.initial);
  initial.freeze=freezeId;
  initial.rationale=limitations[id];
  initial.support=[support,...(calc?[calc]:[])];
  initial.counterevidence=[against];
  initial.uncertainties=[{evidence:{kind:'UNKNOWN',statement:limitations[id],refs:against.refs},
    materiality:'COULD_REVERSE',reasoning:limitations[id]}];
  if(id===D) initial.actualDistribution=support;
  if(id===R) initial.exposedControl={state:'IMPLEMENTED',evidence:support};
  const finalReview=structuredClone(base.finalReview);
  Object.assign(finalReview,{freeze:freezeId,proposal:digest(initial),blockers:[{code:'RB03',reason:limitations[id]}]});
  const packet={initial,initialReview:finalReview,finalReview};
  const result=assessReasonedRiskDistribution({ticker:'TCB',sector:'BANK',cutoff,freeze:freezeId,rubric:id,
    purpose:'ISOLATED_RESEARCH',approvedPredecessor:false,authorizedResearchScope:true},rows.B,rows.A,packet,digest,usable);
  return {packet,result};
}
const ev=(kind,statement,...refs)=>({kind,statement,refs});
const risk=fallback(R,prior.inputs.risk,riskCurrent.result.routes,
  ev('FACT','Observed FY2025 remediation and continued 2026 implementation disclosures.','it','security2026'),null,
  ev('FACT','Supervisory disclosure and backup testing announcement do not quantify surviving loss or control outcome through cutoff.','bos','backup'));
const dist=fallback(D,prior.inputs.dist,standard(D).routes,
  ev('FACT','Final AGM resolution and VSDC entitlement reconcile to H1 standalone cash dividend movement.','agm','div','notes'),
  ev('CALCULATED','24.43% standalone payout ratio, 10.82% of audited distributable retained earnings; H1 90-day parent deficit VND 80,047bn.','standalone','notes'),
  ev('FACT','Standalone ladder retains material funding needs after payment; reported group ratios do not state standalone RWA or accessible headroom.','notes'));
assert.deepEqual([risk.result.fallback.points,dist.result.fallback.points],[null,null]);
const annualReinv=structuredClone(prior.inputs.reinv);
Object.assign(annualReinv.input,{band:'PORTFOLIO_REASONABLE_MIXED',
  judgment:'FY2025 issuer describes how deployed technology and security foundations enabled Techcom Life commissioning. The IPO and operating subsidiary results provide portfolio execution corroboration.',
  facts:[{statement:'FY2024 R&D and FY2025 tech spend both evidenced, on different scopes; Life commissioned within six months.',refs:['rd','it','c3']}],
  support:[{statement:'Technology build and testing facilitated a specific operating launch, establishing directional deployment-to-output evidence.',refs:['it','subs']}],
  counterevidence:[{statement:'TCBS IPO and PBT are separate group observations; launch does not quantify Life return or incremental capital efficiency.',refs:['subs']}],
  limitations:'No return attribution to individual projects or inference that TCBS earnings were produced by the technology investment.',
  dependency:null,whyNoBand:null,confidence:[2,1,1,1,1]});
annualReinv.review.disposition='ACCEPTED_WITH_LIMITATIONS';
annualReinv.review.blockers=[];
annualReinv.review.checks.RV03={statement:annualReinv.input.judgment,refs:['it','subs']};
const annualValidated=validateRej(annualReinv.input,annualReinv.review,new Set(annualReinv.input.facts.flatMap(f=>f.refs)
  .concat(['it','subs','deployment','ledger','rd','c3']).filter(id=>usable(id)||id==='deployment')));
const nowValidated=validateRej(prior.inputs.reinv.input,prior.inputs.reinv.review,new Set(['deployment','ledger']));
const reinv=resolveRej(standard(I),{...standard(I),reviewCutoff:'2025-12-31'},nowValidated,annualValidated,{
  status:'MATERIAL_REVIEW_PENDING',reviewedAt:accessedOn,reviewThrough:cutoff,validUntil:cutoff,
  refs:['it','subs','c3'],rationale:limitations[I],applicable:true,
  events:[{date:'2026-09-30',ref:'c3',impact:'UNRESOLVED',reason:'Q3 economics are observable; incremental outcomes attributable to this particular deployment remain unreported.'}]
},usable);
assert.deepEqual([reinv.points,reinv.validity,reinv.currentReassessmentPoints],[1,'PROVISIONAL',null]);
const dilutionPacket=structuredClone(prior.inputs.dil);
dilutionPacket.input.calculations.push({statement:'2024/25 raw-price gross transfer estimates and 2023 no-proceeds sensitivity distinguish transfer from cap-table dilution. Audited payroll is a scale denominator.',refs:['cafef','notes']});
dilutionPacket.input.counterevidence.push({statement:'Aggregate rewards disclosure is consistent with a compensation purpose but cannot establish economically immaterial zero-benefit downside.',refs:['hr','rd']});
dilutionPacket.review.blockers[0].effectOnBand=limitations[L];
const dilution=validateRej(dilutionPacket.input,dilutionPacket.review,new Set(['esop','esopEconomics','cafef','notes','hr','rd']));
assert.deepEqual([dilution.points,dilution.gaps],[null,[]]);
const updates={
  [R]:{points:null,directCurrentPoints:null,historicalPoints:2,route:'WP6_A_HISTORICAL_ONLY; CURRENT_FALLBACK_N/R',
    refs:['issuer','it','risk','bos'],confidence:5,validator:{current:riskCurrent.result,historical:riskHistorical.result,fallback:risk.result}},
  [I]:{points:1,directCurrentPoints:null,historicalPoints:1,band:annualValidated.band,route:'REJ_V1_LATEST_VALID_HISTORICAL',
    validity:'PROVISIONAL',refs:['issuer','it','subs','rd','acbRej'],confidence:6,validator:{standard:standard(I),annualValidated,reinv}},
  [D]:{points:null,directCurrentPoints:null,route:'WP7_A_B_THEN_REASONED_FALLBACK_N/R',refs:['issuer','notes','div'],
    confidence:6,validator:{standard:standard(D),fallback:dist.result}},
  [L]:{points:null,directCurrentPoints:null,route:'WP7_B_PX05_A_REJ_N/R',refs:['issuer','cafef','notes','hr'],
    confidence:5,validator:{standard:standard(L),rej:dilution}}
};
const rubrics=prior.rubrics.map(row=>updates[row.id]?{...row,...updates[row.id],limitations:[limitations[row.id]]}:row);
assert.equal(prior.rubrics.filter(r=>r.points!==null).length,19);
for(const row of prior.rubrics.filter(r=>r.points!==null)) assert.deepEqual(row,rubrics.find(r=>r.id===row.id));
const totals=aggregateResearchEffectiveScores(prior.totals.rubric,rubrics.filter(r=>r.id!=='BQ-EQ'&&r.points!==null)
  .map(r=>({id:r.id,points:r.points,evidenceReference:r.refs[0]})));
for(const [key,validity] of [['confirmedCurrent','CONFIRMED_CURRENT'],['provisional','PROVISIONAL']]) {
  const matched=rubrics.filter(r=>r.points!==null&&r.validity===validity);
  totals.coverage[key]={count:matched.length,weight:matched.reduce((sum,r)=>sum+r.max,0)};
}
for(const category of totals.categories) {
  category.includesProvisional=rubrics.some(r=>r.category===category.id&&r.validity==='PROVISIONAL');
}
assert.deepEqual([totals.coverage.effective.count,totals.coverage.genuineNR.count,totals.ratedWeight,totals.assessedPoints],[20,3,94,41]);
const candidate={identity:prior.identity,executionId:scope.executionId,scope:'RETROSPECTIVE_RESEARCH_ONLY',
  status:'PREPARED_FOR_CIO_REVIEW',predecessor:{...pins.previous,canonicalHash:priorHash,approval:pins.previousApproval},
  selectedKe:prior.selectedKe,sandboxKe:prior.sandboxKe,sourceClock:prior.sourceClock,annualBaselines:prior.annualBaselines,
  authority:prior.authority,formalLiquidityAdequacy:prior.formalLiquidityAdequacy,formalStressSurvivability:prior.formalStressSurvivability,
  formalResidualRisk:'NOT_RATED',pins,issuerEvidence:issuerFacts,locators,acbComparison:{entry:acb,annual:acbRej},
  calculations:{distribution:disc,esop,reinvestment:prior.inputs.reinvestment,
    cyber:{handled:142548,medium:57371,high:41143,highShare:41143/142548,availabilityImpact:0,
      exposedItemsAddressed:28423,impersonationChannels:2642,ecosystemVulnerabilities:64,criticalIssues:9}},
  inputs:{freeze,standardPacket,riskCurrent:riskCurrent.packet,riskHistorical:riskHistorical.packet,riskFallback:risk.packet,
    distributionFallback:dist.packet,annualReinv,dilutionPacket},rubrics,totals};
console.log(JSON.stringify({candidateHash:digest(candidate),candidate},null,2));
