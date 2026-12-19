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
const here=docs+'tcb-final-three/2026-12-04/';
const head=docs+'tcb-targeted-four/2026-12-04/';
const acbPath=docs+'acb-public-information-resolution/2026-11-30/';
const pins={};
const sha=bytes=>createHash('sha256').update(bytes).digest('hex');
const canonical=x=>Array.isArray(x)?x.map(canonical):x&&typeof x==='object'
  ?Object.fromEntries(Object.keys(x).sort().map(k=>[k,canonical(x[k])])):x;
const digest=x=>sha(JSON.stringify(canonical(x)));
function pin(id,path){
  const bytes=readFileSync(path);
  pins[id]={path,sha256:sha(bytes)};
  return bytes;
}
const read=(id,path)=>JSON.parse(pin(id,path));
const {candidate:prior,candidateHash:priorHash}=read('predecessor',head+'TCB_TARGETED_FOUR_23_RUBRIC_CANDIDATE.json');
assert.equal(priorHash,'a642c2463d3fdb26dcc793f81567b7e2ad50c0362bd77faa1bfb90f6bb9b8d5e');
assert.equal(digest(prior),priorHash);
assert.equal(sha(readFileSync(prior.predecessor.path)),prior.predecessor.sha256);
assert.equal(sha(readFileSync(prior.predecessor.approval.path)),prior.predecessor.approval.sha256);
const scope=read('scope',here+'equity-s1-s5-assessment.scope.json');
const pdfScope=read('pdfScope',here+'read-pdf-json-first.scope.json');
for(const {request} of [scope,pdfScope]) assert.deepEqual(
  [request.ticker,request.referenceDate,request.sector,request.purpose,request.universe],
  ['TCB','2026-11-30','BANK','RETROSPECTIVE_RESEARCH',prior.identity.universe]);
const cutoff=scope.request.referenceDate;
const reportDate='2026-12-04';
const ACB=read('acbResult',acbPath+'ACB_PUBLIC_INFORMATION_RESULT.json');
const acbDist=ACB.ledger.find(r=>r.id==='CA-DIST');
assert.deepEqual([acbDist.historicalPoints,acbDist.directCurrentPoints,acbDist.score.points,acbDist.score.validity],[0,null,0,'PROVISIONAL']);
const approvalText=pin('acbAuthority',acbPath+'ACB_FINAL_RESEARCH_OWNER_APPROVAL.txt').toString();
assert(approvalText.includes('for prospective isolated BANK research use'));
read('paRules','docs/03 SCORING/PUBLIC_INFORMATION_FINANCIAL_ANALYST_STANDARD_v1.0.json');
read('rejAuthority','docs/03 SCORING/REJ_OWNER_APPROVAL.json');
read('rejMatrix','docs/03 SCORING/REJ_RUBRIC_APPLICABILITY_MATRIX.json');
pin('proxyPolicy','docs/03 SCORING/PUBLIC_DATA_PROXY_SPECIFICATION_23_RUBRICS.md');
const notes=read('notes','data/manual-extracted-pdf/notes/TCB.json').documents;
const ledger=read('financials',prior.pins.ledger.path).financials;
const page=(suffix,n,tokens)=>{
  const doc=notes.find(r=>r.pdfPath?.endsWith(suffix));
  const evidence=doc.pages.find(p=>p.page===n);
  assert(tokens.every(t=>evidence.text.includes(t)),suffix+' page '+n);
  return {path:doc.pdfPath,sha256:doc.sourceHash,page:n};
};
const h1='6T_2026_Soatxet_Congtyme.pdf',fy='2025_Kiemtoan_Congtyme.pdf';
const capitalReport='BaocaoTyleAnToanVon_6T_2026.pdf';
const locators={
  standaloneCapital:page(capitalReport,5,['Riêng lẻ','143,029','136,310']),
  standaloneRwa:page(capitalReport,6,['Riêng lẻ','1,148,621','1,138,836','12.45','11.97','(8%)']),
  fyCapital:page('BaocaoTyleAnToanVon_2025.pdf',5,['Riêng lẻ','136,310']),
  parentH1Funding:page(h1,82,['(21.164.405)','(58.882.407)','41.716.946','357.778','9.975.022']),
  parentFYFunding:page(fy,85,['(36.198.713)','54.034,360']),
  reserveScope:page(h1,81,['dự trữ','Chính phủ']),
  equivalents:page(h1,63,['169.359.137','191.141.056','70.321.737']),
  pledged:page(h1,64,['4.400.000']),
  payment:page(h1,58,['4.960.368','53.285.563']),
  compensation:page('2025_Kiemtoan_Hopnhat.pdf',75,['7.109.261','6.894.019']),
  earnings23:page('2023_Kiemtoan_Hopnhat.pdf',71,['18.003.802','17.955.802']),
};
// Reported Tables 1–2 provide solo prudential amounts on the same scopes and dates.
const parentCapital=[
  {date:'2025-12-31',capital:136310,rwa:1138836,reportedCAR:.1197},
  {date:'2026-06-30',capital:143029,rwa:1148621,reportedCAR:.1245}
].map(x=>({...x,computedCAR:x.capital/x.rwa,overReportedHistoricalFloor:x.capital-.08*x.rwa}));
for(const x of parentCapital) assert(Math.abs(x.reportedCAR-x.computedCAR)<.00005);
const dist=prior.calculations.distribution;
const parentFunding={
  fy90d:-(36198.713+54034.360),h190d:dist.parent90dGap,h1CashEquivalents:169359.137,fyCashEquivalents:191141.056,
  pledgedInvestmentsH1:4400,disclosedH1SovereignEligibleGross:41716.946,
  benefitAssumingAllGrossIsAdditional:dist.parent90dGap+41716.946,
  prudentUnencumberedIncrement:null,committedFundingVerified:null,
  reason:'All-gross uplift is a deliberately favorable sensitivity, not new eligible liquidity. It includes overlapping maturities, eligibility and encumbrance uncertainty. State Bank deposits include required reserves and the maturity ladder already includes cash and scheduled flows.'
};
parentFunding.improvement=parentFunding.h190d-parentFunding.fy90d;
const capitalStress=[.042,.153].map(rwaGrowth=>{
  const {capital,rwa}=parentCapital[1];
  const fundingPremium=-parentFunding.h190d*.04*90/365;
  const historicalCreditScale=1652.376;
  const modeledCapital=capital-fundingPremium-historicalCreditScale;
  const stressedRwa=rwa*(1+rwaGrowth);
  return {rwaGrowth,historicalCreditScale,fundingPremium,modeledCapital,stressedRwa,
    car:modeledCapital/stressedRwa,headroomAtH1ReferenceFloor:modeledCapital-.08*stressedRwa,
    limitation:'Sensitivity. The historical credit shock is a consolidated scale proxy without verified standalone incidence or funding commitment. Dividend already reflected in H1, so no second deduction.'};
});
const gross=prior.calculations.esop.events.find(e=>e.year===2025).grossTransferBn;
const npat=[18003.802,...[2024,2025].map(y=>Number(ledger['PARENT_NPAT:'+y].value)/1e9)];
const cumulativeNpat=npat.reduce((a,b)=>a+b,0);
const ratio={
  npat,cumulativeNpat,gross2025:gross,compensation2025:7109.261,
  grossTo2025Npat:gross/npat[2],grossTo2025GroupEmployeeCompensation:gross/7109.261,
  cumulativeNoBenefit:prior.calculations.esop.combinedNoBenefitBn,
  cumulativeNoBenefitToNpat:prior.calculations.esop.combinedNoBenefitBn/cumulativeNpat,
  cumulativeOwnershipDilution:prior.calculations.esop.ownership,
  adjustedEpsNumerators:prior.calculations.esop.events.map(e=>e.earnings),
};
assert(Math.abs(cumulativeNpat-64816.960)<1e-7);
const mod=async name=>{
  pin(name,'src/domain/current-scoring/'+name+'.ts');
  return load(name);
};
const {evaluateRiskGovernance,resolveRiskEffectiveScore}=await mod('risk-governance-research');
const {assessPublicInformation}=await mod('public-information-assessment');
const {assessCapitalAllocation,resolveCapitalEffective}=await mod('capital-allocation-research');
const {assessReasonedRiskDistribution}=await mod('reasoned-risk-distribution');
const {validateRej}=await mod('reasoned-economic-judgment');
pin('proxyExecutable','src/domain/current-scoring/public-proxy-review.ts');
const byId=id=>prior.rubrics.find(row=>row.id===id);
const riskRow=byId('RG-RISK'), distRow=byId('CA-DIST'), dilRow=byId('CA-DIL');
const priorFreeze=prior.inputs.freeze;
const known=(source,pointer)=>priorFreeze.facts.some(f=>f.source===source&&f.pointer===pointer);
const riskCurrent=evaluateRiskGovernance(priorFreeze,prior.inputs.riskCurrent,{rows:[],joint:{}},digest,known)
  .find(r=>r.id==='RG-RISK');
const riskFY=evaluateRiskGovernance({...priorFreeze,cutoff:'2025-12-31'},prior.inputs.riskHistorical,{rows:[],joint:{}},digest,known)
  .find(r=>r.id==='RG-RISK');
assert.deepEqual([riskFY.points,riskFY.confidence.total,riskCurrent.points],[2,6,null]);
assert(riskCurrent.routes.A.gaps.includes('RESIDUAL_CONTROL_EFFECTIVENESS_UNQUALIFIED'));
const riskCarryContext={validUntil:cutoff,materialEvent:false,applicabilityReviewed:true,coverage:'RETAINED_ONLY',
  rationale:'Test carry even with November horizon and favorable material-event assumption. June device-control implementation and the August drill notice do not show deterioration; the November affiliate appointment remains a monitored channel. Controls and conflicts require outcome follow-up.'};
const riskEffective=resolveRiskEffectiveScore(riskCurrent,riskFY,riskCarryContext);
assert.deepEqual([riskEffective.points,riskEffective.carry],[null,null]);
const parentCalcs={...dist,parentCapital,parentFunding,capitalStress};
const freezeHash=digest({pins,locators,parentCapital,ratio});
const ref=(ref,finding)=>({ref,finding});
const newFacts=[
  {id:'soloCapital',ref:locators.standaloneCapital,pointer:'Tables 1 and 2, H1 2026 and FY2025',fact:'H1 solo prudential capital 143,029bn, solo RWA 1,148,621bn and reported solo CAR 12.45%; FY2025 comparator 136,310bn, 1,138,836bn and 11.97%.',publicBy:'2026-11-30'},
  {id:'soloFunding',ref:locators.parentH1Funding,pointer:'Separate 90-day maturity table and year-end comparator',fact:'H1 cumulative parent 90-day deficit 80,046.812bn, improving 10,186.261bn from FY. No incremental verified committed/collateral funding proved.',publicBy:'2026-11-30'},
  {id:'soloPayment',ref:locators.payment,pointer:'Parent H1 equity movement and notes',fact:'VND 4,960.368bn paid; end-H1 distributable accounting bridge reconciles to VND 53,285.563bn retained earnings.',publicBy:'2026-11-30'}
];
const updatedFreeze={...priorFreeze,sha256:freezeHash,facts:[...priorFreeze.facts,...newFacts.map(row=>({
  id:row.id,source:row.ref.path,pointer:row.pointer,detail:row.fact,topic:row.id,publicBy:row.publicBy,
  classification:'FACT',state:'OBSERVED',kind:'AUDITED_OR_REGULATORY',evidence:'PRIMARY'
}))]};
const usable=id=>updatedFreeze.facts.some(f=>f.id===id)||Object.hasOwn(pins,id)||
  Object.hasOwn(prior.pins,id);
const knownNew=(source,pointer)=>updatedFreeze.facts.some(f=>f.source===source&&f.pointer===pointer);
const standardInitial=structuredClone(prior.inputs.standardPacket.initial);
delete standardInitial.models['CA-REINV'];
standardInitial.freeze=freezeHash;
const standardReview=structuredClone(prior.inputs.standardPacket.finalReview);
standardReview.freeze=freezeHash;
delete standardReview.rows['CA-REINV'];
standardReview.rows['CA-REINV']={disposition:'OUTSIDE_TARGET_SCOPE'};
const D='CA-DIST',L='CA-DIL',R='RG-RISK';
const distLimit='Paid distribution and reported standalone capital are verified. Parent 90-day maturity deficit remains VND 80,046.812bn, and available funding beyond the ladder or resilient monetization under stress remains unqualified. No verified causal indication the payout caused the deficit.';
for(const model of Object.values(standardInitial.models[D])){
  model.limitation=distLimit;
  model.rationale=distLimit;
  model.criteria.paidVsAnnounced=true;
  model.criteria.parentCash=true;
  model.topics=Object.fromEntries(Object.keys(model.topics).map(k=>[k,['soloPayment','soloCapital','soloFunding']]));
}
standardReview.rows[D].blockers=[{code:'RB03',finding:distLimit}];
const dilLimit='Relative stakes and compensation scale are quantified. Event consideration, restriction-adjusted value and comparative recipient/shareholder safeguards are incomplete for mature cohorts, so material net economics can support either direction under different defensible assumptions.';
for(const model of Object.values(standardInitial.models[L])){
  model.limitation=dilLimit;
  model.rationale=dilLimit;
}
standardReview.rows[L].blockers=[{code:'RB03',finding:dilLimit}];
standardReview.proposal=digest(standardInitial);
const standardPacket={initial:standardInitial,initialReview:standardReview,finalReview:standardReview};
const standards=assessCapitalAllocation(updatedFreeze,standardPacket,digest,knownNew);
const standard=id=>standards.find(r=>r.id===id);
const reasonedPacket=structuredClone(prior.inputs.distributionFallback);
const rp=reasonedPacket.initial;
rp.freeze=freezeHash;
rp.support=[
  {kind:'FACT',statement:'Verified historical issuer payout and post-payout separate accounting movement.',refs:['soloPayment','soloCapital']},
  {kind:'CALCULATED',statement:'Solo CAR rose 48 bp, and the 90-day parent gap narrowed by VND 10,186.261bn.',refs:['soloFunding','soloCapital']}];
rp.actualDistribution=rp.support[0];
rp.counterevidence=[{kind:'FACT',statement:distLimit,refs:['soloFunding','soloCapital']}];
rp.rationale=distLimit;
rp.uncertainties=[{evidence:{kind:'UNKNOWN',statement:'Uncommitted maturities, unencumbered assets and refinancing availability.',
  refs:['soloFunding']},materiality:'COULD_REVERSE',reasoning:distLimit}];
Object.assign(reasonedPacket.finalReview,{freeze:freezeHash,proposal:digest(rp),blockers:[{code:'RB03',reason:distLimit}]});
reasonedPacket.initialReview=reasonedPacket.finalReview;
const distReasoned=assessReasonedRiskDistribution({ticker:'TCB',sector:'BANK',cutoff,freeze:freezeHash,rubric:D,
  purpose:'ISOLATED_RESEARCH',approvedPredecessor:false,authorizedResearchScope:true},standard(D).routes.B,standard(D).routes.A,
  reasonedPacket,digest,usable);
const makePA=(rubric,detail)=>{
  const proposal={purpose:'ISOLATED_RESEARCH',sector:'BANK',cutoff,rubric,exactResearchScope:true,approvedPredecessor:false,...detail};
  return {...proposal,review:{proposalSha256:digest(proposal),checks:[
    'Verify dates and retained evidence','Identify scope and claims','Identify loss or cash mechanism',
    'Challenge duplication and source eligibility','Review sensitivity and counterevidence','Verify continuing applicability']}};
};
const distPrior={detailed:standard(D).routes.B,methodA:standard(D).routes.A,reasoned:distReasoned.fallback};
const makeDistPA=candidate=>makePA(D,{candidate,
  support:[ref('soloPayment','Approved payout as paid, 24.43% standalone NPAT, and accounting reserves reconciled.'),
    ref('soloCapital','Latest measured standalone prudential capital and RWA. Capital strengthened after payment.')],
  counterevidence:[ref('soloFunding',distLimit)],distributionEvidence:ref('soloPayment','Parent payment verified.'),
  latestCapitalEvidence:ref('soloCapital','Reported FY and H1 standalone capital and RWA; H1 is the latest verified same-scope data.'),
  rationale:distLimit,higher:'No qualified current post-stress accessible funding bridge supports a favorable discipline band.',
  lower:'A maturity mismatch is not evidence that the payout impaired the bank. Headroom, equity and earnings increased post-payment.',
  confidence:[2,1,1,1,1],
  ...(candidate===null?{continuity:{latestValidEligible:false,noBandReversingChange:false,
    review:ref('soloFunding','No accepted historical numeric distribution band and no qualified funding bridge to carry.')}}:{})});
const distPA=[0,1,null].map(band=>{
  const packet=makeDistPA(band);
  return {band,packet,result:assessPublicInformation(distPrior,packet,usable,digest)};
});
assert(distPA.every(x=>x.result.selected===null));
assert.equal(distPA.at(-1).result.continuedApplicability,false);
const distEffective=resolveCapitalEffective(standard(D),{...standard(D),reviewCutoff:'2025-12-31'});
assert.equal(distEffective.points,null);

const channels=[
  ['regulatory','bos','No positive evidence of a 2026 regulatory loss in reviewed controls; disclosure is scoped.','2026-04-03'],
  ['operational','backup','August test scheduled; no claim of the test outcome.','2026-08-20'],
  ['cybersecurity','security2026','June device screening implementation affirms use of controls; FY2025 bounded reported availability applies only to that cohort.','2026-06-13'],
  ['legal','bos','Oversight and follow-up provide limited continuity evidence.','2026-04-03'],
  ['relatedParty','rpt','November TCBS appointment monitored for fee economics, recusal and loss. Authorization alone does not demonstrate material change in net exposure.','2026-11-13'],
  ['fx','risk','Scoped risk-management disclosure, without a verified increment in standalone residual FX exposure.','2025-12-31'],
  ['fraud','it','FY tracked phishing and impersonation response; loss and November outcome are unmeasured.','2025-12-31'],
  ['other','subs','Ecosystem expansion and IT commissioning create a monitor for spillover.','2025-12-31'],
].map(([channel,id,finding,freshness])=>({channel,disposition:'EMERGING_RISK_MONITOR',evidence:ref(id,finding),
  lossMechanism:finding,exposure:finding,materiality:'Scoped review found no verified band-reversing change; full current loss/effectiveness evidence is absent.',
  mitigation:finding,controlLimitation:'Do not infer effectiveness from policy, test announcement or lack of reports.',
  counterevidence:finding,owner:R,freshness,trigger:'New realized loss, lapse, enforcement, transaction economics or measured efficacy.'}));
const riskPA=makePA(R,{candidate:null,channels,
  support:[ref('it','FY2025 measured scoped effectiveness'),ref('security2026','Continuing device-control implementation')],
  counterevidence:[ref('rpt','New TCBS role is an exposure monitor, with no independently measured pricing or outcome.')],
  rationale:'PA05 monitors new channels and preserves the historical calculation. November WP6 qualification and carry remain separately governed.',
  higher:'Current recognized efficacy and exposure completeness do not support a better direct band.',
  lower:'Device controls and historical outcome provide counterevidence to presumed deterioration.',
  confidence:[2,1,1,1,1],
  continuity:{latestValidEligible:riskFY.points===2,noBandReversingChange:true,
    review:ref('security2026','Limited monitoring review supports continuity of implemented device controls. It does not replace accepted historical baseline authority or override current route failure.')}});
const riskPaResult=assessPublicInformation({detailed:riskCurrent.routes.B,methodA:riskCurrent.routes.A,reasoned:riskRow.validator.fallback.fallback},riskPA,usable,digest);

const dilPacket=structuredClone(prior.inputs.dilutionPacket);
dilPacket.input.calculations.push({statement:'Reported parent-attributable profit sums to VND 64,816.960bn before EPS welfare adjustments. Gross transfer is 2.14% of FY2025 parent profit, 7.60% of audited consolidated employee costs and the cumulative no-benefit sensitivity is 1.49% of cumulative parent profit.',
  refs:['financials','notes','cafef']});
dilPacket.input.limitations=dilLimit;
dilPacket.input.dependency=dilLimit;
dilPacket.input.whyNoBand=dilLimit;
dilPacket.review.blockers[0].effectOnBand=dilLimit;
const identified=[...dilPacket.input.facts,...dilPacket.input.calculations,...dilPacket.input.estimates,...dilPacket.input.counterevidence,
  ...Object.values(dilPacket.review.checks)].flatMap(v=>v.refs);
assert(identified.every(usable));
const dilResult=validateRej(dilPacket.input,dilPacket.review,new Set(identified));
assert.deepEqual([dilResult.points,dilResult.gaps],[null,[]]);
assert(standard(L).routes.PROXY.gaps.includes('EXISTING_PROXY_INELIGIBLE'));
const annualPayload={ticker:'TCB',sector:'BANK',rubric:R,period:'FY2025',economicCutoff:'2025-12-31',
  purpose:'RETROSPECTIVE_RESEARCH_ONLY',points:riskFY.points,band:riskFY.routeQualification.researchResidualRisk,
  confidence:riskFY.confidence.total,validator:riskFY.routeQualification,
  evidence:{prior:{...pins.predecessor,canonicalHash:priorHash},packetSha256:digest(prior.inputs.riskHistorical),executable:pins['risk-governance-research']},
  novemberDirectPoints:null,novemberEffectivePoints:null};
const annualApproval={payload:annualPayload,payloadHash:digest(annualPayload),status:'ELIGIBLE_FOR_EXACT_OWNER_ACCEPTANCE'};
const replacements={
  [R]:{...riskRow,route:'WP6_METHOD_A_FY2025_ONLY',
    limitations:['FY WP6 Method A qualifies for exact research acceptance. No rule defines an automatic age expiry. November A has a substantive outcome-coverage rejection and the existing WP6 carry resolver only permits ROUTE_NOT_SUPPORTED gaps.'],
    validator:{historical:riskFY,current:riskCurrent,carry:riskEffective,pa05:riskPaResult}},
  [D]:{...distRow,route:'WP7_A_B_REASONED_PA05_N/R',limitations:[distLimit],
    validator:{standard:standard(D),reasoned:distReasoned,publicInformation:distPA.map(x=>({band:x.band,result:x.result})),effective:distEffective}},
  [L]:{...dilRow,route:'WP7_A_B_PX05_REJ_N/R',limitations:[dilLimit],
    validator:{standard:standard(L),rej:dilResult}},
};
const rows=prior.rubrics.map(row=>replacements[row.id]??row);
assert.equal(rows.length,23);
for(const row of prior.rubrics.filter(r=>r.points!==null)) assert.deepEqual(row,rows.find(r=>r.id===row.id));
assert.deepEqual(rows.filter(r=>r.points===null).map(r=>r.id),[R,D,L]);
const candidate={identity:prior.identity,scope:prior.scope,executionId:scope.executionId,status:'BOUNDED_REVIEW_COMPLETE',
  authority:prior.authority,predecessor:{...pins.predecessor,canonicalHash:priorHash,ownerApprovalVerified:false},
  sourceClock:prior.sourceClock,annualBaselines:prior.annualBaselines,
  formalLiquidityAdequacy:prior.formalLiquidityAdequacy,formalStressSurvivability:prior.formalStressSurvivability,
  formalResidualRisk:'NOT_RATED',formalDistributionCapacity:'NOT_ASSESSED',
  selectedKe:prior.selectedKe,sandboxKe:prior.sandboxKe,
  rubrics:rows,totals:prior.totals,annualApproval,pins,locators,
  calculations:{distribution:parentCalcs,dilution:ratio},acbComparator:{
    historicalPoints:acbDist.historicalPoints,directPoints:acbDist.directCurrentPoints,effectivePoints:acbDist.score.points,
    route:acbDist.route,validity:acbDist.score.validity},
  packets:{updatedFreeze,standardPacket,reasonedPacket,distPA:distPA.map(r=>r.packet),riskPA,riskCarryContext,dilPacket}};
console.log(JSON.stringify({candidateHash:digest(candidate),candidate},null,2));
