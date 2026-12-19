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
const output='outputs/vn30-rollout/acceptance/tcb-2026-11-30/';
const here=docs+'tcb-final-six/2026-12-04/';
const priorDir=docs+'tcb-research-scorecard-closure/2026-12-04/';
const pins={};
const sha=b=>createHash('sha256').update(b).digest('hex');
const canon=x=>Array.isArray(x)?x.map(canon):x&&typeof x==='object'
  ?Object.fromEntries(Object.keys(x).sort().map(k=>[k,canon(x[k])])):x;
const digest=x=>sha(JSON.stringify(canon(x)));
const pin=(id,path)=>{
  const raw=readFileSync(path);
  pins[id]={path,sha256:sha(raw)};
  return raw;
};
const read=(id,path)=>JSON.parse(pin(id,path));
const {candidate:prior,candidateHash}=read('predecessor',priorDir+'TCB_23_RUBRIC_RESEARCH_CANDIDATE.json');
const receipt=read('receipt',priorDir+'TCB_23_RUBRIC_RESEARCH_ACCEPTANCE_RECEIPT.json');
assert.equal(candidateHash,'69c57660fc91a4e625aebee26eeae836cc69ddbfd08fe7d949736699768e5835');
assert.equal(candidateHash,digest(prior));
assert.equal(receipt.candidate.sha256,pins.predecessor.sha256);
assert.equal(receipt.candidate.canonicalHash,candidateHash);
assert.equal(receipt.status,'OWNER_ACCEPTED_RETROSPECTIVE_RESEARCH');
assert.equal(sha(readFileSync(prior.predecessor.path)),prior.predecessor.sha256);
const scope=read('scope',here+'equity-s1-s5-assessment.scope.json');
const pdfScope=read('pdfScope',here+'read-pdf-json-first.scope.json');
for(const {request} of [scope,pdfScope]) {
  assert.deepEqual([request.ticker,request.referenceDate,request.sector,request.purpose],
    ['TCB','2026-11-30','BANK','RETROSPECTIVE_RESEARCH']);
  assert.deepEqual(request.universe,prior.identity.universe);
}
const annualDir=docs+'tcb-fh-stress/2026-12-04/';
const annual=read('wp2',annualDir+'TCB_FY2025_FH_STRESS_RESULT.json');
read('annualReceipt',annualDir+'TCB_FY2025_ANNUAL_RESEARCH_ACCEPTANCE_RECEIPT.json');
assert.equal(pins.annualReceipt.sha256,prior.methodologyPins.annualReceipt.sha256);
const valuation=read('wp5',prior.methodologyPins.valuation.path);
assert.equal(pins.wp5.sha256,prior.methodologyPins.valuation.sha256);
const {calculations:c3}=read('c3',prior.methodologyPins.c3.path);
const {calculations:c2}=read('c2',prior.methodologyPins.c2.path);
pin('q3presentation',prior.methodologyPins.q3presentation.path);
pin('governance',output+'TCB_WR01_ACCEPTED_SCORECARD_PAYLOAD.json');
pin('rpt',prior.methodologyPins.rpt.path);
pin('dividend',c2.distribution.sources[0]);
const esop=read('esop',c2.esop.sources[0]);
const {financials}=read('ledger',docs+'dfr-05/p2-6-tcb-78d7069d/evidence-ledger.json');
const notes=read('historicalNotes','data/manual-extracted-pdf/notes/TCB.json');
const pages=notes.documents.find(row=>row.pdfPath?.endsWith('2023_Kiemtoan_Hopnhat.pdf')).pages;
const contains=(page,...texts)=>assert(texts.every(t=>pages.find(p=>p.page===page).text.includes(t)));
contains(11,'131.616.065','113.424.966','1.316.833','1.128.915');
contains(67,'3.522.510.811','3.517.238.514');
contains(71,'17.955.802','20.111.877','3.517.772.966','3.513.028.478');
contains(10,'518.641.568','420.523.705');
contains(13,'3.921.068','1.936.294');
const val=(key,year=2025)=>Number(financials[key+':'+year].value)/1e9;
const method=async name=>{
  pin(name,'src/domain/current-scoring/'+name+'.ts');
  return load(name);
};
const {scoreAnalystRisk}=await method('fh-analyst-risk');
const {assessCapitalAllocation,economicTransfer}=await method('capital-allocation-research');
const {assessReasonedRiskDistribution}=await method('reasoned-risk-distribution');
const {validateRej}=await method('reasoned-economic-judgment');
const {aggregateResearchEffectiveScores}=await method('research-effective-score');
const {RUBRICS}=await jiti.import(resolve('src/domain/scoring/methodology.ts'));

const ws=valuation.current;
const stressObserved={fyCAR:.1461,fyRWA:annual.observed.rwa,q3CAR:.15,q3RWA:ws.startRwa,
  q3ApproxCapital:ws.startRegCapital,q3GrossLoans:ws.startLoans,issuerTotalCredit:961000,
  issuerRoundedRealEstateShare:.30,q3Pbt:c3.jointStress.Q3PbtBillion,
  threeMonthGaps:[-25474.916,...c3.jointStress.threeMonthHaircutGapVnd.map(x=>-x/1e9)],
  provision:[282,755],npl:[9171,11048]};
const stressCase=(label,gap,credit,premium,rwaGrowth)=>{
  const fundingCost=Math.max(gap,0)*premium*90/365;
  const rwa=ws.startRwa*(1+rwaGrowth);
  const loss=credit+fundingCost;
  return {label,gap,credit,premium,rwaGrowth,fundingCost,loss,rwa,car:(ws.startRegCapital-loss)/rwa,
    lossOverQuarterPbt:loss/stressObserved.q3Pbt};
};
const concentrationProxy=stressObserved.issuerTotalCredit*stressObserved.issuerRoundedRealEstateShare;
const stressCases=[
  stressCase('5% haircut; observed provision move as loss-scale sensitivity',stressObserved.threeMonthGaps[1],473,.0046,.042),
  stressCase('10% haircut; historical provision shock',stressObserved.threeMonthGaps[2],1652.376,.04,.153),
  stressCase('10% haircut; 5% issuer real-estate-credit proxy loss overlay',stressObserved.threeMonthGaps[2],concentrationProxy*.05,.04,.153),
];
const stressInput=structuredClone(annual.assessment);
const stressRefs=['wp2','q3presentation','c3','wp5'];
function refresh(object,updates) {
  for(const [key,text] of Object.entries(updates)) Object.assign(object[key],{refs:stressRefs,rationale:text});
}
refresh(stressInput.full.topics,{scenario:'Current 90-day coherent loss and funding sensitivities using observed Q3 anchors.',
  capital_response:'Approximate consolidated starting capital and shocked RWA; no verified committed replacement funding or standalone response.'});
refresh(stressInput.basic.topics,{
  severeScenario:'10% asset haircut and separately tested historical-loss and concentration-loss cases.',
  earningsAndInterest:'VND 10,375bn Q3 pretax earnings is scale only; time-matched premium applies only to positive gaps.',
  cashAndCapex:'Reviewed gross and net behavioral maturity balances, no additional restricted-cash credit.',
  bufferAndMaturity:'First month remains in surplus under haircut; the 90-day ladder changes sign.',
  fundingAndCapital:'Q3 observed rounded CAR and RWA, with no credit for unsupported liquidity, earnings, or duplicate provisions.'});
const stressLimit='Combined sensitivities show material vulnerability; modeled group capital remains meaningful. No verified replacement funding, current standalone prudential headroom, CET1 or survival conclusion.';
for(const section of ['full','basic']) Object.assign(stressInput[section].counter,{refs:stressRefs,rationale:stressLimit});
Object.assign(stressInput.analyst,{
  economicRationale:'Observed worsening migration and approximate 30% real-estate concentration coexist with a three-month funding gap under a bounded haircut and capital sensitivities.',
  higherBand:'A three-month haircut generates a material gap and no verified replacement capacity closes it. Resilience and manageable pressure are not established.',
  lowerBand:'Observed first-month surplus, profit and positive modeled capital across scenarios are counterevidence to severe fragility or critical failure.',
  counterevidence:[{refs:stressRefs,rationale:stressLimit,disposition:'BOUNDED_LIMITATION',effectOnBand:'Supports material vulnerability; higher and lower bands lack affirmative support.'}],
  assumptions:['Funding premium is charged on the deficit for 90 days; the gap itself is not charged as a loss.',
    'Provision moves and 5% real-estate concentration losses are alternative sensitivities. The rounded issuer exposure is not identical to the FY core-only scope.'],
  limitations:[stressLimit]});
refresh(stressInput.analyst.findings,{
  materialPressure:'Normal quarterly specific provisions rose 282 to 755bn; NPL balances rose 9,171 to 11,048bn. Q3 90-day ladder changes from surplus to 13,764bn deficit at 10% haircut.',
  economicVulnerability:'Reported approximately 30% real-estate share of consolidated total credit and deterioration are distinct exposure and migration evidence. Combined funding and credit sensitivity consumes meaningful economic capacity.'});
const stress=scoreAnalystRisk(stressInput,'BANK',ref=>stressRefs.includes(ref));
assert.deepEqual([stress.points,stress.assessmentMethod,stress.gaps],[2,'A_ANALYST_RISK',[]]);

const deltaEarnings=val('COMMON_EPS_NUMERATOR')-val('COMMON_EPS_NUMERATOR',2024);
const deltaEquity=val('PARENT_EQUITY')-val('PARENT_EQUITY',2024);
const shareCapital=val('PARENT_SHARE_CAPITAL_MOVEMENT')+val('PARENT_SHARE_PREMIUM_MOVEMENT');
const directOutsideProfit=val('PARENT_RETAINED_CAPITAL_TRANSACTION');
const reinvestment={retainedEarningsFY2024:42219.306,retainedEarningsFY2025:62773.576,deltaRetainedEarnings:20554.270,
  deltaEarnings,deltaEquity,incrementalCommonROE:deltaEarnings/deltaEquity,shareCapital,
  directOutsideProfit,netOrganicCapitalFormation:deltaEquity-shareCapital-directOutsideProfit,
  earnedRetentionAfterDividendAndFundUse:val('COMMON_EPS_NUMERATOR')+val('PARENT_DIVIDEND_MOVEMENT')+val('PARENT_FUND_USE'),
  incrementalReturnOnOrganicCapitalProxy:deltaEarnings/(deltaEquity-shareCapital-directOutsideProfit),
  relatedAcquisition:'Techcom non-life stake from 11% to 68% in FY2025. Retained facts do not attribute an operating return to either the acquisition tranche or the TCBS ownership transaction.'};
assert(Math.abs(reinvestment.earnedRetentionAfterDividendAndFundUse-reinvestment.netOrganicCapitalFormation)<1e-8);
const distribution={issuerCash:c3.shareEconomics.historicalPayoutVnd/1e9,
  pctCommonEarnings:Number(c3.shareEconomics.referencePayoutPercent),annualRetainedAfterDeclared:val('COMMON_EPS_NUMERATOR')+val('PARENT_DIVIDEND_MOVEMENT'),
  reportedFYGroupGrossHeadroom:annual.observed.capital-annual.observed.rwa*annual.observed.floor,
  h1GroupCAR:.1495,q3GroupCAR:.15,eligibleStandaloneSurplus:null,
  limitation:'Consolidated capital over the retained FY floor is a scale indicator, not accessible parent distribution capacity. The payout and declared equity movement are separate time/basis observations.'};
const issue2025=esop.issues.find(row=>row.year===2025);
const oldShares=c3.shares.old-issue2025.issuedShares;
const dilution=Number(issue2025.issuedShares/c3.shares.old);
const esopScenarios=c2.esop.result['2025Scenarios'].map(row=>{
  const value=Number(row.restrictedValueProxyVnd),gross=Number(c2.esop.result['2025GrossProceeds']);
  return {value,issueDiscount:1-issue2025.issuePriceVnd/value,ownershipDilution:dilution,
    grossSensitivity:economicTransfer({before:oldShares,issued:issue2025.issuedShares,value,netProceeds:gross,incrementalBenefit:0}),
    preservedExistingTransferVnd:row.existingShareholderTransferVnd};
});
const issue2024=esop.issues.find(row=>row.year===2024);
const diluted2024=issue2024.issuedShares/c3.shareEconomics.closingSharesFY2024;
const diluted2023=esop.issues.find(row=>row.year===2023).issuedShares/3522510811;
const esopMetrics={esopScenarios,dilution,diluted2024,diluted2023,
  cumulativeOwnershipLoss:1-(1-diluted2023)*(1-diluted2024)*(1-dilution),
  workforce:esop.workforce,verifiedCohortCompensationOffset:null,
  novemberEffectiveIssued:0,novemberScope:'Number excluded at cutoff; subscription began December 1; no inferred economic transfer on announcement.'};

const factor=c3.shares.result/c3.shares.old;
const annualRows=[
  [2022,20111.877,113424.966-1128.915,3513028478,3517238514,420523.705,1936.294],
  [2023,17955.802,131616.065-1316.833,3517772966,3522510811,518641.568,3921.068],
  ...c2.perShare.result.annual.map(row=>[row.year,val('COMMON_EPS_NUMERATOR',row.year),val('PARENT_EQUITY',row.year),
    Number(row.weightedEPSshares),Number(row.closingShares),val('GROUP_GROSS_LOANS',row.year),val('TOTAL_CREDIT_PROVISION_FLOW',row.year)])
];
const charges=[.0065,.008,.0095];
const perShare=annualRows.map(([year,earnings,book,weighted,closing,credit,provision])=>{
  const action=(year<=2023?2:1)*factor;
  const eps=earnings*1e9/weighted/action;
  const bvps=book*1e9/closing/action;
  const normalized=charges.map(rate=>(earnings+provision-rate*credit)*1e9/weighted/action);
  return {year,earnings,book,weighted,closing,action,eps,bvps,normalized};
});
const opening=perShare[0],end=perShare.at(-1);
const perShareResults={chargeScales:charges,series:perShare,epsCagr:(end.eps/opening.eps)**(1/3)-1,
  bvpsCagr:(end.bvps/opening.bvps)**(1/3)-1,
  normalizedEpsCagr:charges.map((_,i)=>(end.normalized[i]/opening.normalized[i])**(1/3)-1),
  bonusNeutralQ3Book:valuation.current.startEquity*1e9/valuation.current.shares,
  fy25BookWithoutExternalCapitalFlows:(end.book-shareCapital-directOutsideProfit)*1e9/end.closing/end.action,
  combinedConservativeDiagnosticEPS:(end.normalized.at(-1)-c3.reserves.recoveredDebtsFY2025*1e6/end.weighted/end.action),
  annualConservativeResearchEPS:Number(valuation.annual.normalization[0].earnings)*1e9/end.weighted/end.action};
assert(perShareResults.combinedConservativeDiagnosticEPS>Math.max(...opening.normalized));

const newLimits={
  'FH-STRESS':stressLimit,
  'RG-RISK':'Issuer board appointment and reviewed audit, voting and related-party disclosures identify a conflict channel. Fee economics, preferential pricing or realized adverse outcomes remain unverified, and no implemented mitigation plus defensible exposure bound was demonstrated. Credit and funding concentration are already assigned to WP2.',
  'CA-REINV':'Audited organic formation and incremental returns are positive diagnostics; the FY2025 acquisition and capital transaction prevent attribution of incremental common earnings to aged organic deployment. Neither the 11% to 68% insurer stake nor the technology-spend/TCBS outcomes supply a comparable attributable contribution.',
  'CA-DIST':distribution.limitation+' The reviewing scope still lacks a parent capital/retention and funded distribution bridge; no adverse payout or evidenced residual capacity can be inferred.',
  'CA-DIL':'Cumulative ownership loss is calculable and the 2025 price discount is material. Event value, net proceeds and compensation substitutes can change net economic loss. Group turnover and tenure improvement cannot identify a causal cohort offset.',
  'CA-PSV':'Historical common compounding is supported across the retained cycle diagnostics, including a 2023 drawdown. No new full-year 2026 EPS or purchasing-power claim. Corporate actions are adjusted in derived financial metrics, with the actual ESOP float kept in each denominator.',
};
const successorFreeze=digest(pins);
const revisedFacts=prior.inputs.freeze.facts.map(row=>({...row}));
revisedFacts.push({id:'historicalNotes',classification:'FACT',state:'OBSERVED',topic:'PER_SHARE',kind:'AUDITED_PER_SHARE',
  detail:'FY2023 audit and FY2022 comparator, reported EPS components, shares and book.',
  source:pins.historicalNotes.path,pointer:'FY2023 physical pp. 10–13, 67, 71',publicBy:'2024-03-22',evidence:'RETAINED_REVIEW'});
revisedFacts.push({id:'ledger',classification:'FACT',state:'OBSERVED',topic:'COMMON_EQUITY',kind:'AUDITED_COMMON_EQUITY',
  detail:'FY2024/25 audited financial values and equity rollforward.',source:pins.ledger.path,pointer:'/financials',publicBy:'2026-11-30',evidence:'RETAINED_REVIEW'});
const freeze={...prior.inputs.freeze,facts:revisedFacts,sha256:successorFreeze};
const caInitial=structuredClone(prior.inputs.caPacket.initial);
caInitial.freeze=successorFreeze;
const caReview=structuredClone(prior.inputs.caPacket.finalReview);
caReview.freeze=successorFreeze;
for (const id of ['CA-REINV','CA-DIST','CA-DIL']) {
  for(const model of Object.values(caInitial.models[id])) {
    model.rationale=newLimits[id];
    model.limitation=newLimits[id];
  }
  caReview.rows[id].blockers=[{code:'RB03',finding:newLimits[id]}];
}
const psvId='CA-PSV';
const psvRubric=RUBRICS.find(r=>r.id===psvId);
const psvRefs=['historicalNotes','ledger','psv'];
const historicalPVSRationale='Four-year action-consistent audited EPS and independently reconciled BVPS both compound through a reported 2023 earnings trough. Same-scope credit-charge cases and conservative FY2025 checks preserve positive endpoint growth after the October action and with external flows removed from the book cross-check.';
delete caInitial.models[psvId].B;
Object.assign(caInitial.models[psvId].A,{
  points:1,band:psvRubric.bands.find(b=>b.min===1).label,
  topics:{per_share:psvRefs,actions:psvRefs,cycle_adjustment:psvRefs},rationale:historicalPVSRationale,
  counterevidence:'FY2023 reported EPS fell. Normalized estimates apply complete common incidence of group credit provisions and adverse FY2025 recovery removal as a sensitivity.',
  limitation:newLimits[psvId],reopening:'Reassess on qualified FY2026 common earnings, material corporate action or correction to through-cycle estimates.',
  confidence:[2,1,1,1,1],
  criteria:{actionsComparable:true,cycleReviewed:true,scopeComparable:true,distinctPerShareCrossCheck:true},
  maximum:{prerequisite:psvRubric.maximumPrerequisite,rationale:historicalPVSRationale,refs:psvRefs}
});
Object.assign(caReview.rows[psvId],{disposition:'ACCEPTED_WITH_LIMITATIONS',blockers:[],
  dimensions:[
    'Audited EPS numerator, average shares, closing common book and closing shares are kept separate.',
    'No price series needed for the per-share financial series.',
    'Measured 2023 earnings downturn and three common provision normalizations.',
    'Use only the 2024 and 2026 proportional factors for rebasing; ESOP remains actual dilution through its denominators.',
    'FY2025 adverse cost and recovery case remains above the favorable normalized FY2022 starting measure. FY2025 common book remains above FY2024 after stripping direct capital movements.',
    'Nine-month 2026 pro forma BVPS corroborates the scope; no full-year FY2026 EPS inferred.',
  ].map((finding,i)=>({id:'RV0'+(i+1),challenge:caReview.rows[psvId].dimensions[i].challenge,finding,refs:i===1?[]:psvRefs}))});
caReview.proposal=digest(caInitial);
const caPacket={initial:caInitial,initialReview:caReview,finalReview:caReview};
const ca=assessCapitalAllocation(freeze,caPacket,digest,(source,pointer)=>freeze.facts.some(f=>f.source===source&&f.pointer===pointer));
const a=id=>ca.find(row=>row.id===id);
assert.equal(a(psvId).points,1);
function reasoned(id,oldPacket,olderRoutes) {
  const initial=structuredClone(oldPacket.initial);
  Object.assign(initial,{freeze:successorFreeze,rationale:newLimits[id]});
  initial.uncertainties[0].reasoning=newLimits[id];
  initial.uncertainties[0].evidence.statement=newLimits[id];
  if(id==='CA-DIST') initial.support.push({kind:'CALCULATED',statement:'Observed payout is 19.61% of common-owner earnings. FY group reference buffer is approximately VND 82.3tn above the historical floor, without a standalone equivalent.',refs:['distribution','parentRetention']});
  else initial.counterevidence.push({kind:'FACT',statement:'Prior governance review affirmed auditor, voting rights and transaction disclosure evidence but identified unresolved independent pricing and conflict-review outcomes.',refs:['rpt','governance']});
  const finalReview=structuredClone(oldPacket.finalReview);
  Object.assign(finalReview,{freeze:successorFreeze,proposal:digest(initial),blockers:[{code:'RB03',reason:newLimits[id]}]});
  finalReview.checks[2].finding=newLimits[id];
  const packet={initial,initialReview:finalReview,finalReview};
  return {packet,result:assessReasonedRiskDistribution({ticker:'TCB',sector:'BANK',cutoff:scope.request.referenceDate,
    freeze:successorFreeze,rubric:id,purpose:'ISOLATED_RESEARCH',approvedPredecessor:false,authorizedResearchScope:true},
    olderRoutes.B,olderRoutes.A,packet,digest,id=>Object.hasOwn(pins,id)||Object.hasOwn(prior.methodologyPins,id))};
}
const riskOld=prior.rubrics.find(r=>r.id==='RG-RISK');
const risk=reasoned('RG-RISK',prior.inputs.reasonedRisk,riskOld.validator.standard.routes);
const dist=reasoned('CA-DIST',prior.inputs.reasonedDist,a('CA-DIST').routes);
function rejWithCalculations(priorPacket,id,statement,extraRef) {
  const input=structuredClone(priorPacket.input);
  input.calculations.push({statement,refs:[extraRef]});
  input.limitations=newLimits[id];
  input.dependency=newLimits[id];
  input.whyNoBand=newLimits[id];
  const review=structuredClone(priorPacket.review);
  review.blockers[0].effectOnBand=newLimits[id];
  review.checks.RV03={statement,refs:[extraRef]};
  return {input,review,result:validateRej(input,review,new Set([...Object.keys(pins),...Object.keys(prior.methodologyPins)]))};
}
const reinv=rejWithCalculations(prior.inputs.reinv,'CA-REINV','VND 18.167tn organic formation and 20.74% incremental income over organic formation are group-wide screens; acquisition- or project-specific return is unidentified.','ledger');
const dil=rejWithCalculations(prior.inputs.dilution,'CA-DIL','Multiplicative cohort ownership loss is approximately 0.73% for 2023–25; 2025 net economic value still depends on event-date restrictions and actual compensation offsets.','esop');
assert.deepEqual([risk.result.fallback.points,dist.result.fallback.points,reinv.result.points,dil.result.points],Array(4).fill(null));
assert.deepEqual([reinv.result.gaps,dil.result.gaps],[[],[]]);
const replacements={
  'FH-STRESS':{points:stress.points,directCurrentPoints:stress.points,band:stress.band,route:stress.route,
    validator:stress,refs:stressRefs,confidence:6,validity:'CONFIRMED_CURRENT',basis:'NOVEMBER_INCREMENTAL_Q3_BANK_WP2',
    evidenceClassification:['FACT','CALCULATED','SCENARIO_ASSUMPTION','ANALYST_JUDGMENT']},
  'CA-PSV':{points:a(psvId).points,directCurrentPoints:a(psvId).points,band:caInitial.models[psvId].A.band,
    route:'WP7_METHOD_A',validator:a(psvId),refs:[...psvRefs,'wp5'],confidence:6,validity:'CONFIRMED_CURRENT',
    basis:'FY2022_25_THROUGH_CYCLE_Q3_BOOK_INCREMENT',evidenceClassification:['FACT','CALCULATED','ANALYST_ESTIMATE','ANALYST_JUDGMENT']},
  'RG-RISK':{validator:{standard:prior.rubrics.find(row=>row.id==='RG-RISK').validator.standard,reasoned:risk.result},
    refs:['rpt','governance','c3']},
  'CA-DIST':{validator:{standard:a('CA-DIST'),reasoned:dist.result},refs:['dividend','c2','wp2','c3']},
  'CA-REINV':{validator:{standard:a('CA-REINV'),rej:reinv.result},refs:['ledger','c2','c3','historicalNotes']},
  'CA-DIL':{validator:{standard:a('CA-DIL'),rej:dil.result},refs:['esop','c2','c3']},
};
const rows=prior.rubrics.map(row=>replacements[row.id]?{...row,...replacements[row.id],limitations:[newLimits[row.id]]}:row);
assert(prior.rubrics.filter(r=>r.points!==null).every(r=>JSON.stringify(r)===JSON.stringify(rows.find(q=>q.id===r.id))));
const totals=aggregateResearchEffectiveScores(prior.totals.rubric,rows.filter(r=>r.id!=='BQ-EQ'&&r.points!==null)
  .map(r=>({id:r.id,points:r.points,evidenceReference:r.refs[0]})));
assert.deepEqual([totals.coverage.effective.count,totals.coverage.genuineNR.count,totals.assessedPoints,totals.ratedWeight],[19,4,40,92]);
const candidate={identity:prior.identity,scope:'RETROSPECTIVE_RESEARCH_ONLY',status:'PREPARED_FOR_CIO_REVIEW',
  executionId:scope.executionId,predecessor:{...pins.predecessor,candidateHash,acceptance:pins.receipt},
  authority:{registered:false,formalScore:null,publicationAuthorized:false,investmentActionability:'BLOCKED'},
  selectedKe:prior.selectedKe,sandboxKe:prior.sandboxKe,annualBaselines:prior.annualBaselines,
  pins,rubrics:rows,totals,inputs:{stressObserved,stressCases,stressInput,distribution,perShareResults,esopMetrics,
    reinvestment,caPacket,risk:risk.packet,dist:dist.packet,reinv,dil},
  formalLiquidityAdequacy:'NOT_ASSESSED',formalStressSurvivability:'NOT_ASSESSED',
  sourceClock:{marketAvailableAt:'2026-12-02T15:01:49.868Z',historicalPitQualified:false,
    companyAssessmentAdmittedDatasetRetained:true,companyAssessmentCandidateQualified:false}};
console.log(JSON.stringify({candidateHash:digest(candidate),candidate},null,2));
