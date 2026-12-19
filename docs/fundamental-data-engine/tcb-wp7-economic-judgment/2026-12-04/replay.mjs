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
const here=docs+'tcb-wp7-economic-judgment/2026-12-04/';
const base=docs+'tcb-final-three/2026-12-04/';
const sha=bytes=>createHash('sha256').update(bytes).digest('hex');
const canonical=x=>Array.isArray(x)?x.map(canonical):x&&typeof x==='object'
  ?Object.fromEntries(Object.keys(x).sort().map(k=>[k,canonical(x[k])])):x;
const digest=x=>sha(JSON.stringify(canonical(x)));
const read=path=>JSON.parse(readFileSync(path));
const acceptance=read(base+'TCB_FINAL_THREE_23_RUBRIC_ACCEPTANCE_RECEIPT.json');
const bytes=readFileSync(acceptance.candidate.path);
assert.equal(sha(bytes),acceptance.candidate.sha256);
const {candidate:prior,candidateHash}=JSON.parse(bytes);
assert.equal(digest(prior),acceptance.candidate.canonicalHash);
assert.equal(candidateHash,acceptance.candidate.canonicalHash);
const scope=read(here+'equity-s1-s5-assessment.scope.json');
const pdfScope=read(here+'read-pdf-json-first.scope.json');
const cutoff=prior.identity.cutoff;
for(const {request} of [scope,pdfScope]) {
  assert.deepEqual([request.ticker,request.sector,request.referenceDate,request.purpose,request.universe],
    ['TCB','BANK',cutoff,'RETROSPECTIVE_RESEARCH',prior.identity.universe]);
}
const sourcePacketPath=here+'TCB_ISSUER_EVIDENCE.json';
const sourcePacket=read(sourcePacketPath);
for(const source of Object.values(sourcePacket.sources)){
  assert.equal(sha(readFileSync(source.path)),source.sha256);
  assert(Date.parse(source.receivedAt)>Date.parse(cutoff));
}
const snapshot=read(prior.predecessor.path).candidate;
const previous=prior.calculations.distribution;
const ratios=sourcePacket.observedRatios;
const dist={payout:previous.payment,payoutRatio:previous.payoutOverNpat,available:previous.available,
  npat:previous.npat,headroom:previous.parentCapital[1].overReportedHistoricalFloor,
  cumulative90d:previous.parent90dGap,retainedAfterPayout:previous.h1EndRetained,ratios};
const older=snapshot.calculations.esop;
const newTerms=sourcePacket.esopTerms;
const cohorts=older.events.map(row=>{
  const terms=newTerms[String(row.year)];
  assert.equal(row.m,terms.issuedShares);
  const post=(row.n*row.v+row.m*terms.price)/(row.n+row.m);
  return {...row,p:terms.price,restrictionMonths:terms.restrictionMonths,
    grossSubscriptionBn:row.m*terms.price/1e9,post,grossTransferBn:row.n*(row.v-post)/1e9,
    relativeToOldValue:(row.v-post)/row.v,relativeToEarnings:(row.n*(row.v-post)/1e9)/row.earnings,
    relativeToPayroll:(row.n*(row.v-post)/1e9)/row.wages};
});
const oldZeroBenefit=older.combinedNoBenefitBn;
const pricePath=snapshot.pins.cafef.path;
const marketBytes=readFileSync(pricePath);
assert.equal(sha(marketBytes),snapshot.pins.cafef.sha256);
const closes=JSON.parse(marketBytes).prices;
for(const event of cohorts) {
  const row=closes.find(r=>r.date===event.date);
  assert.deepEqual([1000*row.raw.GiaDongCua,row.receivedAt,row.responseSha256],
    [event.v,event.receivedAt,event.responseSha256]);
}
const window=closes.filter(r=>r.date>='2024-11-21'&&r.date<='2024-12-02');
const highestWindowClose=Math.max(...window.map(r=>1000*r.raw.GiaDongCua));
const cohort24=cohorts[1];
const windowTransferIncrease=(highestWindowClose-cohort24.v)*cohort24.m*(1-cohort24.ownership)/1e9;
const notes=read('data/manual-extracted-pdf/notes/TCB.json');
const fy2023=notes.documents.find(r=>r.pdfPath?.endsWith('2023_Kiemtoan_Hopnhat.pdf'));
assert(fy2023.pages.find(p=>p.page===15).text.includes('52.664'));
assert(fy2023.pages.find(p=>p.page===65).text.includes('52.723'));
const esop={cohorts,cumulativeOwnershipDilution:1-cohorts.reduce((x,r)=>x*(1-r.ownership),1),
  updatedZeroBenefit:cohorts.reduce((x,r)=>x+r.grossTransferBn,0),
  previousZeroBenefit:oldZeroBenefit,commonNpat:prior.calculations.dilution.cumulativeNpat,
  fy2025CommonNpat:prior.calculations.dilution.npat[2],fy2025StaffExpense:prior.calculations.dilution.compensation2025,
  cohort2024Window:{first:'2024-11-21',last:'2024-12-02',highestWindowClose,windowTransferIncrease},
  auditedNetShareIssuanceCash2023Bn:52.664,offsetCredit:0,offsetStatus:'UNVERIFIED_NOT_IMPUTED',november2026CompletedShares:0};
esop.adjustment=oldZeroBenefit-esop.updatedZeroBenefit;
esop.zeroBenefitAt2024WindowHigh=esop.updatedZeroBenefit+windowTransferIncrease;
esop.cumulativeTransferRatio=esop.updatedZeroBenefit/esop.commonNpat;
esop.fy25TransferToNpat=cohorts.at(-1).grossTransferBn/esop.fy2025CommonNpat;
esop.fy25TransferToStaff=cohorts.at(-1).grossTransferBn/esop.fy2025StaffExpense;
assert(Math.abs(esop.updatedZeroBenefit-912.142)<.001);
const {assessPublicInformation}=await load('public-information-assessment');
const {validateRej,resolveRej}=await load('reasoned-economic-judgment');
const {assessCapitalAllocation}=await load('capital-allocation-research');
const {assessReasonedRiskDistribution}=await load('reasoned-risk-distribution');
const refs={...snapshot.pins,...prior.pins,retained:{path:acceptance.candidate.path,sha256:acceptance.candidate.sha256},
  sourcePacket:{path:sourcePacketPath,sha256:sha(readFileSync(sourcePacketPath))}};
for(const name of ['public-information-assessment','reasoned-economic-judgment','capital-allocation-research',
  'public-proxy-review','reasoned-risk-distribution','capital-allocation-bounded']){
  const path='src/domain/current-scoring/'+name+'.ts';
  refs[name]={path,sha256:sha(readFileSync(path))};
}
const evidenceIds=new Set([...Object.keys(refs),...Object.keys(sourcePacket.sources),'retainedTerms','retainedOwnerEconomics','esopEconomics','esop']);
const usable=id=>evidenceIds.has(id)||prior.packets.updatedFreeze.facts.some(f=>f.id===id);
const fact=(ref,finding)=>({ref,finding});
const finding='The 24.43% verified payout coexists with positive retained standalone profit and post-payment capital headroom, and the actual VND 30-day solvency ratio strengthened. Reserve, funding mix and maturity risk are adverse counterevidence. The evidence supports the observed distribution prudence on its dated basis.';
const D='CA-DIST', L='CA-DIL';
const freezeId=digest(refs);
const freeze={...prior.packets.updatedFreeze,sha256:freezeId,facts:[
  ...prior.packets.updatedFreeze.facts,
  ...Object.entries(sourcePacket.sources).map(([id,s])=>({id,source:s.path,
    pointer:s.physicalPages.join(','),publicBy:s.receivedAt.slice(0,10),classification:'FACT'}))
]};
const packet=structuredClone(prior.packets.standardPacket);
packet.initial.freeze=freezeId;
delete packet.initial.models['CA-REINV'];
packet.finalReview.freeze=freezeId;
for(const id of [D,L]) for(const m of Object.values(packet.initial.models[id])){
  if(id===D){
    m.criteria.parentCash=true;
    m.criteria.paidVsAnnounced=true;
    m.limitation='Full native retention economics and buyback disposition evidence are incomplete. Observed distribution outcome is evaluated separately under PA04.';
    m.topics=Object.fromEntries(Object.keys(m.topics).map(k=>[k,['soloPayment','soloCapital','soloFunding','bond']]));
  }else{
    m.criteria.authoritativeTerms=true;
    m.criteria.entitlementAligned=true;
    m.limitation='2024 quote is a window proxy and full restriction-adjusted event values and evidenced offset bounds were not established. Total Rewards alignment and conservative scale are evaluated under REJ.';
    m.topics=Object.fromEntries(Object.keys(m.topics).map(k=>[k,['esop23','esop24','esop25','close24','close25']]));
  }
}
packet.finalReview.proposal=digest(packet.initial);
packet.initialReview=packet.finalReview;
const standard=assessCapitalAllocation(freeze,packet,digest,(source,pointer)=>freeze.facts.some(f=>f.source===source&&f.pointer===pointer));
const direct=id=>standard.find(r=>r.id===id);
const reasonedPacket=structuredClone(prior.packets.reasonedPacket);
reasonedPacket.initial.freeze=freezeId;
reasonedPacket.finalReview.freeze=freezeId;
reasonedPacket.initial.support.push({kind:'FACT',statement:'Actual post-payment standalone prudential ratios are confirmed, alongside weaker reserves and term funding utilization.',refs:['bond']});
reasonedPacket.initial.rationale='The original WP7 reasoned cash/funding mechanism cannot establish matched realized funded retention outcomes from the rounded prudential snapshots. Evaluate actual historical distribution discipline under PA04.';
reasonedPacket.finalReview.proposal=digest(reasonedPacket.initial);
reasonedPacket.initialReview=reasonedPacket.finalReview;
const distReasoned=assessReasonedRiskDistribution({ticker:'TCB',sector:'BANK',cutoff,freeze:freezeId,rubric:D,
  purpose:'ISOLATED_RESEARCH',approvedPredecessor:false,authorizedResearchScope:true},direct(D).routes.B,direct(D).routes.A,
  reasonedPacket,digest,usable);
const pa={...prior.packets.distPA.find(r=>r.candidate===1),
  support:[fact('soloPayment','Paid entitlement and shareholder-approved distribution verified against parent accounting.'),
    fact('soloCapital','Solo prudential capital, post-payment reserves and retained earnings verified.'),
    fact('bond',finding)],
  counterevidence:[fact('bond','Liquidity reserve weakened; short-term funding use and LDR rose. Actual observations remain on the favorable side of the issuer-reported historical thresholds.'),
    fact('soloFunding','VND 80,046.812bn parent 90-day deficit remains a broader funding constraint.')],
  distributionEvidence:fact('soloPayment','Paid June cash distribution at 24.43% of standalone FY NPAT.'),
  latestCapitalEvidence:fact('bond','Issuer-filed latest verified standalone CAR and liquidity observations.'),
  observedSatisfactoryDiscipline:fact('bond',finding),
  rationale:'Actual limited payout followed by measured operating headroom and material retained earnings supports disciplined historical distribution under PA04; no causal inference or uncovered waiver of funding risks.',
  higher:'This is the ceiling of the distribution rubric only.',
  lower:'Reported counterevidence does not demonstrate observed payout-related impairment, particularly given cash retention and stronger post-payment local liquidity.',
  confidence:[2,1,1,1,1]};
delete pa.review;
pa.review={proposalSha256:digest(pa),checks:['Matched executed June payout to paid parent movement','Verified actual standalone columns',
  'Assessed simultaneous reserve and funding deterioration','Excluded forecast ratios and proposed proceeds','Kept broader maturity gap distinct','Recorded triggers for material new distributions, headroom declines and funding evidence']};
const paResult=assessPublicInformation({detailed:direct(D).routes.B,methodA:direct(D).routes.A,reasoned:distReasoned.fallback},pa,usable,digest);
assert.equal(paResult.selected?.points,1);
assert.equal(paResult.selected.method,'public-information-financial-analyst-v1.0');
const currentRej=structuredClone(prior.packets.dilPacket);
const annualRej=structuredClone(currentRej);
const statement=(statement,...refs)=>({statement,refs});
Object.assign(annualRej.input,{
  band:'REASONABLE_ECONOMIC_DISCIPLINE',judgment:'Paid, capped annual awards with materially evidenced allocation criteria and execution safeguards are proportionate on the reviewed 2023–25 shareholder and compensation scale, using the gross zero-benefit sensitivity as a cost.',
  facts:[
    statement('2023 was a paid issue and audited share capital reconciles to completed share count.','esop23','esop24','retained'),
    statement('2024 Board allocation screens and below-price reallocation prohibition are evidenced; 2025 proposal aligns actual price, paid share count and lock-up.','esop24','close24','esop25','close25')],
  calculations:[statement('Zero assumed retention benefit and unrestricted-price gross transfer total approximately 912.142bn, 1.41% of cumulative common-owner NPAT; cumulative share dilution 0.7305%.','retained','retainedTerms','esop23','close25')],
  estimates:[statement('The 2024 event-window close is a proxy and unrestricted quotes are a gross transfer sensitivity, no lock-up discount or benefit reduction asserted.','retained','close24')],
  support:[
    statement('Restrained measured gross cost, participant-paid subscription, 12-month lock-up and performance/skill-based allocations and handling constraints support programme proportionality in context.','esop23','esop24','esop25','close24','close25'),
    statement('Retained action-adjusted FY2022–25 EPS and BVPS trends corroborate owner economics while awards remained recurring; no attribution to ESOP.','retainedOwnerEconomics','retained')],
  counterevidence:[statement('The discounted grants are real economic transfers, the FY2025 gross transfer is 7.60% of aggregate payroll, old holders did not participate, and actual cohort benefits remain unverified. Positive proportionality does not rely on an offset.','retained','close25','esop25')],
  limitations:'Aggregate employee expense is a scale reference; no independently verified employee-level allocation or causal retention results. Do not assign a final-day 2024 price or exact restricted fair value.',
  dependency:null,whyNoBand:null,confidence:[2,1,1,1,1]});
annualRej.review={disposition:'ACCEPTED_WITH_LIMITATIONS',blockers:[],checks:{
  RV01:statement('Reconcile actual issue counts, scope and prices.','retained','esop23','close24','close25'),
  RV02:statement('Raw close is the unrestricted gross scenario anchor; no need for exact confidential offset.','retained','close24'),
  RV03:statement('Assess conservative cost and programme proportionality across cohorts.','retainedTerms','esop24','esop25'),
  RV04:statement('Separate gross subscription, paid amount, issue expense and historical dilution, preserving pro-rata 2026 action scope.','retained','esop23'),
  RV05:statement('Apply no retention benefit and no restriction discount. Significant discounts and shareholder non-participation stay visible.','close25','retained'),
  RV06:statement('Review case only for historical completed series. Separately monitor 2026 pending execution.','retained','esop25')
}};
currentRej.input.limitations='Current ESOP announcement is an identifiable subsequent event; no completed comparable execution at cutoff.';
currentRej.input.dependency=currentRej.input.limitations;
currentRej.input.whyNoBand='The reviewed completed programme supports a dated result. Current direct reassessment lacks completed 2026 economic terms and outcomes.';
currentRej.review.blockers[0].effectOnBand=currentRej.input.whyNoBand;
const eligible=new Set([...evidenceIds,...freeze.facts.map(f=>f.id)]);
const annualResult=validateRej(annualRej.input,annualRej.review,eligible);
const currentResult=validateRej(currentRej.input,currentRej.review,eligible);
assert.deepEqual([annualResult.points,currentResult.points,annualResult.gaps,currentResult.gaps],[1,null,[],[]]);
const dilutionEffective=resolveRej(direct(L),{...direct(L),reviewCutoff:'2025-12-31'},currentResult,annualResult,{
  status:'MATERIAL_REVIEW_PENDING',reviewedAt:'2026-12-04',reviewThrough:cutoff,validUntil:cutoff,
  refs:['retained','esop25','close25'],applicable:true,
  rationale:'Completed 2023–25 programme was proportionate. The 2026 bonus was proportional, and ESOP remained uncompleted before December subscriptions. Monitor pending terms and any confirmed change; keep direct N/R.',
  events:[{date:'2026-11-20',ref:'retained',impact:'UNRESOLVED',reason:'Announced ESOP not completed at cutoff; effective historical economics not invalidated.'}]
},usable);
assert.deepEqual([dilutionEffective.points,dilutionEffective.currentReassessmentPoints,dilutionEffective.validity],[1,null,'PROVISIONAL']);
const updates={
  [D]:{points:1,directCurrentPoints:1,validity:'CONFIRMED_CURRENT',band:'Disciplined distribution/retention',
    route:paResult.selected.route,confidence:paResult.selected.confidence,
    refs:['bond','soloCapital','soloPayment','soloFunding'],
    limitations:['Historical cash outcome reviewed using the latest observed standalone ratios. No funding guarantee, causal estimate, projected bond benefit or formal stress assessment.'],
    validator:{priorRoutes:direct(D).routes,reasoned:distReasoned,pa04:paResult}},
  [L]:{points:1,directCurrentPoints:null,historicalPoints:1,validity:'PROVISIONAL',band:annualResult.band,
    route:'REJ_V1_LATEST_VALID_HISTORICAL',confidence:annualResult.confidence.total,
    refs:['esop23','esop24','close24','esop25','close25','retained'],
    limitations:[annualRej.input.limitations,currentRej.input.limitations],
    validator:{priorRoutes:direct(L).routes,annualREJ:annualResult,currentREJ:currentResult,effective:dilutionEffective}}
};
const rubrics=prior.rubrics.map(row=>updates[row.id]?{...row,...updates[row.id]}:row);
assert.equal(rubrics.length,23);
assert.deepEqual(rubrics.filter(row=>!updates[row.id]),prior.rubrics.filter(row=>!updates[row.id]));
const summarize=rows=>({count:rows.length,weight:rows.reduce((n,r)=>n+r.max,0),points:rows.reduce((n,r)=>n+(r.points??0),0)});
const stats={effective:summarize(rubrics.filter(r=>r.points!==null)),provisional:summarize(rubrics.filter(r=>r.validity==='PROVISIONAL')),
  confirmedCurrent:summarize(rubrics.filter(r=>r.validity==='CONFIRMED_CURRENT')),unrated:summarize(rubrics.filter(r=>r.points===null)),
  fullResearchScore:null};
assert.deepEqual([stats.effective.count,stats.effective.weight,stats.effective.points,stats.provisional.count,stats.unrated.count],[22,96,43,3,1]);
const candidate={identity:prior.identity,executionId:scope.executionId,purpose:'RETROSPECTIVE_RESEARCH_ONLY',
  status:'PREPARED_FOR_CIO_REVIEW',predecessor:acceptance.candidate,sourceClock:prior.sourceClock,
  authority:{formalScoringAuthorized:false,publicationAuthorized:false,successorAccepted:false,investmentActionability:'BLOCKED'},
  notes:'Proposed two-rubric isolated successor. RG-RISK authorities and assessment remain outside this scope.',
  refs,rubrics,stats,calculations:{dist,esop},packets:{freeze,packet,reasonedPacket,pa,annualRej,currentRej}};
console.log(JSON.stringify({candidateHash:digest(candidate),candidate},null,2));
