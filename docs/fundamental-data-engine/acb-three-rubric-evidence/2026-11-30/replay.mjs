import assert from 'node:assert/strict';
import {createHash} from 'node:crypto';
import {readFileSync,writeFileSync,existsSync,realpathSync} from 'node:fs';
import {createRequire} from 'node:module';
import {resolve} from 'node:path';
import {fileURLToPath,pathToFileURL} from 'node:url';

const dir=fileURLToPath(new URL('.',import.meta.url));
const docs='docs/fundamental-data-engine/';
const prior=docs+'acb-final-23-rubric-research/2026-11-30/';
const closure=docs+'acb-wp5-wp6-wp7/2026-11-30/targeted-v1.1/';
const sha=b=>createHash('sha256').update(b).digest('hex');
const digest=x=>sha(JSON.stringify(x));
const read=p=>JSON.parse(readFileSync(p));
const here=n=>read(dir+n+'.json');
const keep=(n,x)=>{
  const file=dir+n+'.json', bytes=JSON.stringify(x,null,2)+'\n';
  if(existsSync(file)) assert.equal(readFileSync(file,'utf8'),bytes,file);
  else writeFileSync(file,bytes,{flag:'wx'});
};
const require=createRequire(realpathSync(resolve('node_modules/vitest/package.json')));
const vite=createRequire(require.resolve('vite/package.json'));
const {createJiti}=await import(pathToFileURL(vite.resolve('jiti')).href);
const jiti=createJiti(import.meta.url,{alias:{'@':resolve('src')},fsCache:false});
const load=n=>jiti.import(resolve('src/domain/current-scoring/'+n+'.ts'));
const {scoreIndustry,scoreIncrementalIndustry}=await load('ic-research');
const {assessReasonedRiskDistribution}=await load('reasoned-risk-distribution');
const {evaluateRiskGovernance,resolveRiskEffectiveScore}=await load('risk-governance-research');
const {assessCapitalAllocation,resolveCapitalEffective}=await load('capital-allocation-research');
const register=here('ACB_THREE_RUBRIC_DOCUMENT_ACQUISITION_REGISTER');
const dataset=here('BANK_COMPETITIVE_EVIDENCE_DATASET');
const original=read(prior+'ACB_FINAL_23_RUBRIC_RESEARCH_RESULT.json');
const directClosure=read(closure+'result.json');
const sources=new Map(register.documents.map(x=>[x.id,x]));
for(const r of register.documents) assert.equal(sha(readFileSync(r.path)),r.sha256,r.id);
for(const obs of dataset.observations) assert(sources.has(obs.source));
const cutoff='2026-11-30', historicalAt='2026-10-19';
const available=new Map([['acb-sustainability','2025-12-31'],['tcb-annual','2025-12-31'],
  ['vib-annual','2025-12-31'],['tcbs-q2','2026-06-30'],['tcb-interim','2026-09-30'],
  ['vib-interim','2026-09-30'],['acb-interim','2026-09-30']]);
const p=read(prior+'ACB_IC-POS_ASSESSMENT.json').incremental;
for(const [ref,periodEnd] of available){ const {publicBy}=sources.get(ref); p.evidence[ref]={periodEnd,publicBy}; }
const note=(refs,rationale)=>({refs,rationale});
function qualify(observer,current){
  const a=observer.assessment, latest=current?'q3':'fy2025';
  const pairs=current?['acb-interim','tcb-interim','vib-interim','tcbs-q2','tcb-annual']:['tcb-annual','vib-annual','tcbs-q2'];
  const issued=['acb-sustainability','annualIR',latest];
  const refs=[...issued,...pairs];
  a.evidenceFamilies=Object.fromEntries(refs.map(ref=>[ref,{ref,origin:issued.includes(ref)?'ISSUER':'EXTERNAL'}]));
  a.ownership=refs.map(ref=>({family:ref,refs:[ref],primary:'IC-POS',secondary:['IC-POS'],
    channel:'IC-POS '+ref+' evidence for execution and commercial capability',
    commonDependency:'Retail/SME banking and payments capabilities',independence:issued.includes(ref)?'Issuer':'Separate entity',
    duplication:'No moat retention claim or WP2 credit-loss score',counterevidence:'Volumes, segments and underwriting perimeters differ.',
    admission:'Dated isolated research only'}));
  a.profile={reason:'Public operating capability, with comparison limits',proposal:{points:2,band:'ESTABLISHED_COMPETITIVE_CAPABILITY_PROFILE',
    rationale:'Observed delivery, broad access and commercial execution with independent comparator context.',
    higher:'No corroborated relative strength, standardized activity measure or leadership.',
    lower:'Large executed activity and commercial penetration counter a weak or disadvantaged capability view.'},
    evidence:{
      participation:note([latest,'acb-sustainability'],'Documented banking business and broad functioning retail and SME distribution.'),
      commercial:note(current?['acb-interim','tcb-interim','vib-interim']:[latest,'tcb-annual','vib-annual'],
        'Observed balances or growth and independently disclosed comparators, with credit and segment definitions retained separately.'),
      delivery:note(['acb-sustainability','annualIR','tcb-annual'].filter(x=>refs.includes(x)),
        'Online app/web throughput, service handling and separately benchmarked peer digital execution.'),
      access:note(['acb-sustainability','annualIR'],'Observed eKYC account usage and assisted service channels, with active-user definitions separated.'),
      economics:note([latest,'tcbs-q2',current?'tcb-interim':'tcb-annual'],'Issuer operating evidence and external comparative asset quality. No NPL or ROE ranking inference.'),
      established_capability:note(refs,'Sustained observable digital use, delivery and access, commercial traction, and independent economic context.')
    }};
  a.counter=[{...note(refs,'TCB scale and VIB business mix differ. Credit quality does not prove competitive leadership. Current ACB uses FY2025 digital throughput with 9M2026 commercial confirmation.'),disposition:'BOUNDED_LIMITATION',effectOnBand:'Limits relative strength or leadership claims without defeating established execution.'}];
  a.scope.comparators='Vietnam retail/SME overlapping TCB and VIB. TCBS 27-bank cohort supplies only accounting risk context.';
  observer.confidence={dimensions:[2,1,2,1,1],rationale:'Four documented capability families, scoped peer corroboration, and no market-share claim.'};
}
qualify(p.baseline,false); qualify(p.reassessment,true);
p.updateRefs=[...p.updateRefs,'tcb-interim','vib-interim','acb-interim'];
p.review.reviewedRefs=[...new Set([...p.review.reviewedRefs,...available.keys()])];
p.review.confidence=p.reassessment.confidence;
const us=(ref,date)=>p.evidence[ref]?.publicBy<=date;
assert.equal(us('acb-interim',historicalAt),false);
const icHistorical=scoreIndustry(p.baseline.assessment,'BANK',x=>us(x,historicalAt));
const icCurrent=scoreIndustry(p.reassessment.assessment,'BANK',x=>us(x,cutoff));
const ic=scoreIncrementalIndustry(p,{eligible:false,reviewReason:'Direct current evidence independently reviewed',usableThrough:null});
assert.equal(ic.effectiveScore.points,icCurrent.points);
assert(icCurrent.routes.PX03.gaps.includes('PX03_EXISTING_CONTRACT_REJECTED'));
assert.equal(icHistorical.points,2);
assert.equal(icCurrent.points,2);
const treasuryDisposition=({confirmedEvent,formalNoEvent,coverageComplete,contradiction})=>
  confirmedEvent?'EVENT_CONFIRMED':coverageComplete&&!contradiction?
    (formalNoEvent?'NO_EVENT_CONFIRMED':'NO_EVENT_OBSERVED_QUALIFIED'):'COVERAGE_INCOMPLETE';
assert.equal(treasuryDisposition({formalNoEvent:false,coverageComplete:true}),'NO_EVENT_OBSERVED_QUALIFIED');
assert.equal(treasuryDisposition({formalNoEvent:true,coverageComplete:false}),'COVERAGE_INCOMPLETE');
assert.equal(treasuryDisposition({confirmedEvent:true,coverageComplete:false}),'EVENT_CONFIRMED');
const eventReceipt='data/manual-download/ACB/events-2026-10-01_2026-11-30/manifest-failed-20261202T020900584679Z.json';
const treasury={from:'2026-10-01',through:cutoff,confirmedEvent:false,formalNoEvent:false,coverageComplete:false,
  dateConventions:'No cross-substitution of issued, outstanding, treasury, voting or registered shares.',
  FY2025:{issuerOrdinaryTreasuryShares:0,source:'annual',page:43,statement:'Issuer documents absence since 1 April 2020 within annual-report coverage.'},
  Q3:{issued:5804421957,outstanding:5804421957,source:'q3-parent',page:24},
  November:{registered:5804421957,effectiveDate:'2026-11-27',source:'vsdc-rp046',page:15,outstanding:null,treasury:null},
  intervalChecks:[
    {source:'ACB IR and HOSE/public indexed notices',scope:'October–November search for repurchase, disposal, cancellation, voting and ownership changes',qualifiedComplete:false},
    {source:'VSDC',scope:'Issuer registration plus daily RP046 snapshot, no treasury ledger',qualifiedComplete:false},
    {source:'Vietstock',scope:'Recovered exact URL template and requested both months; HTTP 200 returned empty response before pagination',qualifiedComplete:false}],
  missing:'October–November acquisition/disposal/cancellation and completion filings or a qualified full issuer/exchange no-event register.',
  recoveredEventTemplate:'https://finance.vietstock.vn/lich-su-kien.htm?page=1&from=<YYYY-MM-DD>&to=<YYYY-MM-DD>&code=<TICKER>&tab=1',
  eventReceipt:{path:eventReceipt,sha256:sha(readFileSync(eventReceipt))}};
treasury.disposition=treasuryDisposition(treasury);
keep('ACB_CA_DIST_TREASURY_RECONCILIATION',treasury);
const opening={capital:86774.234,rwa:826234.583,tier1:83425.178,tier2:3349.055,tier2BeforeDeductions:4449.611,tier2Deductions:1100.556,
  capitalLessTier1:86774.234-83425.178,q3StandaloneNpat:4490.823};
const scenarios=[['Conservative',0,.06],['Representative',.5,.03],['Favorable',1,0]].map(([name,recognition,rwaGrowth])=>{
  const capital=opening.capital+recognition*opening.q3StandaloneNpat;
  const rwa=opening.rwa*(1+rwaGrowth);
  return {name,recognition,rwaGrowth,capital,rwa,modeledCar:capital/rwa,
    headroomAt925:capital-.0925*rwa,headroomAt1025:capital-.1025*rwa};
});
assert(scenarios[0].modeledCar<scenarios[1].modeledCar&&scenarios[1].modeledCar<scenarios[2].modeledCar);
const capital={unit:'VND billion except ratios',opening:{...opening,reportedCarComputed:opening.capital/opening.rwa},
  sources:['h1-car physical pp.6–7','q3-parent physical pp.6, 8 and 24','approved WP2 standalone anchors'],
  distributions:{cashActuallyPaidH1:3595.660,cashActuallyPaid9M:3595.660,
    incrementalCashPaidQ3:0,stockDividendNominal:6677.654,treatment:'Cash appears in H1 opening stock and is not deducted again. Stock dividend is a reclassification.'},
  consolidatedCapitalSeparate:100347.094,consolidatedRwaSeparate:845674.174,
  capitalAdjustments:'Post-H1 deductions and Tier 1/Tier 2 eligible changes unknown. Supplemental AT1/T2 or prospective funding not credited. Published standalone Tier 2 is reported separately. The VND 0.001bn Tier 1 plus Tier 2 residual reflects statement rounding.',
  scenarioAssumptions:'Profit recognition and RWA factors are sensitivities tied to retained parent Q3 earnings and prior capital review; no later November observation presumed.',
  scenarios,formalCapacity:'NOT_ASSESSED'};
keep('ACB_CA_DIST_PRUDENTIAL_CAPITAL_BRIDGE',capital);
const riskMateriality={charterCapitalVndBn:500,ACBAEstablishmentShare:.91,ACBSShare:.09,ACBSContributionVndBn:45,
  q3ConsolidatedBookEquityVndBn:104013.132,normalizedFY2025CommonEarningsVndBn:2417*5804421957/1e9,
  approximate9MOperatingRevenueVndBn:28000,
  capitalToEquity:500/104013.132,capitalToNormalizedEarnings:500/(2417*5804421957/1e9),
  capitalToOperatingRevenue:500/28000,transactionExposureUpperBound:null,
  interpretation:'Scale screening for charter capital; ACBI executed transaction exposure and contingent support remain unknown.'};
const valuation=read(docs+'acb-wp5-wp6-wp7/2026-11-30/ACB_WP6_RISK_GOVERNANCE_RESULT.json');
const outcomes={};
for(const [id,key] of [['RG-RISK','risk'],['CA-DIST','dist']]){
  const risk=key==='risk';
  const byWindow={};
  for(const w of ['FY2025','CURRENT']){
    const current=w==='CURRENT';
    const freeze=read(closure+'freeze-'+w+'.json');
    const packets=read(closure+'packets-'+w+'.json');
    const known=(source,pointer)=>freeze.facts.some(x=>x.source===source&&x.pointer===pointer);
    const existing=(risk?evaluateRiskGovernance(freeze,{initial:packets.riskProposal,initialReview:packets.riskReview,finalReview:packets.riskReview},
      valuation.calculations.find(x=>x.name===w).sensitivity,digest,known):
      assessCapitalAllocation(freeze,{initial:packets.distProposal,initialReview:packets.distReview,finalReview:packets.distReview},digest,known)).find(x=>x.id===id);
    assert.deepEqual(existing,directClosure[current?'current':'historical'][key]);
    const baselinePacket=read(prior+'ACB_'+id+'_'+w+'_REASONED_PACKET.json');
    const initial=structuredClone(baselinePacket.initial);
    const newRefs=current?(risk?['acbi-establishment','acbs-hnx','acbs-prospectus']:['vsdc-rp046','h1-car']):[];
    const refs=new Set([...freeze.facts.map(f=>f.id),...newRefs]);
    const reviewed=baselinePacket.finalReview.checks[0].refs;
    for(const r of newRefs) assert(sources.get(r).publicBy<=cutoff);
    const successor={baseFreeze:freeze.sha256,evidence:newRefs.map(x=>sources.get(x)),
      derived:current?(risk?riskMateriality:{treasury,capital}):null};
    initial.freeze=digest(successor);
    if(current&&risk){
      initial.support.push({kind:'FACT',refs:newRefs,statement:'ACBA 91% and ACBS 9% establishment split. ACBS reports executed equity participation, and its prospectus discloses historical SSC sanctions.'});
      initial.counterevidence.push({kind:'CALCULATED',refs:['acbi-establishment','acbs-hnx','q3Parent'],
        statement:'Charter capital is about 0.48% of ACB Q3 book equity. It cannot bound guarantees, future support, service fees or other executed ACB–ACBI balances.'});
      initial.uncertainties[0].reasoning='Small equity-capital screen does not constrain Resolution 4490 transaction pricing or contingent support. ACBS enforcement history shows a distinct compliance channel but no total group loss bound.';
    }
    if(current&&!risk){
      initial.support.push({kind:'FACT',refs:['vsdc-rp046'],statement:'VSDC at 27 November shows 5,804,421,957 registered shares only.'});
      initial.counterevidence.push({kind:'ANALYST_ESTIMATE',refs:['h1-car','parentCapital'],
        statement:'Conservative, representative and favorable modeled capital outcomes straddle the prior management-buffer reference.'});
      initial.uncertainties[0].reasoning='Incomplete issuer buyback coverage and prudential capital adjustments can reverse the economic conclusion.';
    }
    const review={...baselinePacket.finalReview,proposal:digest(initial),freeze:initial.freeze,
      checks:baselinePacket.finalReview.checks.map((x,i)=>i===1?x:{...x,refs:[...new Set([...x.refs,...newRefs])]}),
      blockers:[{code:'RB03',reason:initial.uncertainties[0].reasoning}]};
    const reasoned=assessReasonedRiskDistribution({ticker:'ACB',sector:'BANK',cutoff:freeze.cutoff,freeze:initial.freeze,rubric:id,
      purpose:'ISOLATED_RESEARCH',approvedPredecessor:false,authorizedResearchScope:true},
      existing.routes.B,existing.routes.A,{initial,initialReview:review,finalReview:review},digest,ref=>refs.has(ref));
    if(!current&&!risk) assert.equal(reasoned.selected,existing.routes.A);
    else assert(reasoned.fallback.gaps.includes('MATERIAL_UNCERTAINTY_COULD_REVERSE'));
    assert(reviewed.every(x=>refs.has(x)));
    keep(id+'_'+w+'_PACKET',{successor,initial,review});
    byWindow[w]={existing,reasoned,points:reasoned.selected?.points??null};
  }
  const historic=byWindow.FY2025.existing, latest=byWindow.CURRENT.existing;
  const effective=risk?resolveRiskEffectiveScore(latest,historic):
    resolveCapitalEffective(latest,historic,{validUntil:cutoff,unaffected:false,reviewed:true,
      rationale:'Changed payout/deployment and band-reversing uncertainty in treasury coverage and current capital buffer'});
  assert.equal(effective.points,null);
  outcomes[id]={...byWindow,effective};
}
keep('ACB_CA_DIST_CONTINUED_APPLICABILITY_REVIEW',{historicalPoints:0,directCurrentPoints:null,latestValidPoints:0,
  effectivePoints:null,validity:'N/R',applicability:'MATERIAL_UNCERTAINTY',
  treasuryDisposition:treasury.disposition,capitalSources:capital.sources,materialReview:[
    'Current paid distribution resets the payout basis; H1 and 9M cash paid agree.',
    'Capital deployment alternatives and normalized incremental return assessment have changed.',
    'Incomplete treasury register and recognized-capital sensitivity leave the band reversible.'
  ],resolver:outcomes['CA-DIST'].effective});
keep('IC-POS_PROPOSAL_AND_REVIEW',{datasetDigest:digest(dataset),packet:p,
  review:['RV01 timing and scope','RV02 independently sourced peers and TCBS','RV03 four economic evidence families',
    'RV04 no cross-bank market or accounting equivalence','RV05 distinguish issuer credit from matched market shares','RV06 test wider and narrower alternatives'],
  historical:icHistorical,current:icCurrent,effective:ic.effectiveScore});
const target=new Set(['IC-POS','RG-RISK','CA-DIST']);
const retained=original.ledger.filter(r=>!target.has(r.id));
assert.equal(retained.length,20);
const ledger=original.ledger.map(r=>!target.has(r.id)?r:
  r.id==='IC-POS'?{...r,historicalPoints:icHistorical.points,directCurrentPoints:icCurrent.points,latestValidPoints:icCurrent.points,
    route:icCurrent.route,confidence:ic.effectiveScore.confidence.total,score:ic.effectiveScore}:
    {...r,score:outcomes[r.id].effective});
assert.deepEqual(ledger.filter(r=>!target.has(r.id)),retained);
const rated=ledger.filter(r=>r.score.points!==null);
const counts={effective: rated.length,points:rated.reduce((n,r)=>n+r.score.points,0),
  weight:rated.reduce((n,r)=>n+r.maximum,0),nr:ledger.length-rated.length};
const confirmation=rated.filter(x=>x.score.validity==='CONFIRMED_CURRENT');
const provisional=rated.filter(x=>x.score.validity==='PROVISIONAL');
const bucket=rs=>({count:rs.length,points:rs.reduce((n,r)=>n+r.score.points,0),weight:rs.reduce((n,r)=>n+r.maximum,0)});
keep('ACB_THREE_RUBRIC_VALIDATION_RESULT',{cutoff,counts,confirmed:bucket(confirmation),provisional:bucket(provisional),
  riskMateriality,outcomes,ic:{historical:icHistorical,current:icCurrent,effective:ic.effectiveScore},
  evidencePin:digest(register),preservedTwenty:digest(retained),ledger,formalCompanyAssessment:null,
  formalResidualRisk:'NOT_RATED',m1:'PENDING',investmentActionability:'BLOCKED',publicationAuthorized:false});
console.log(JSON.stringify({counts,confirmed:bucket(confirmation),provisional:bucket(provisional),treasury:treasury.disposition,
  ic:[icHistorical.points,icCurrent.points],risk:outcomes['RG-RISK'].effective.points,dist:outcomes['CA-DIST'].effective.points,
  car:scenarios.map(s=>s.modeledCar)}));
