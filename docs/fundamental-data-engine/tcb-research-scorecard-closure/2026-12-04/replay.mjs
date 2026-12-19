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
import {fileURLToPath} from 'node:url';
const here=fileURLToPath(new URL('.',import.meta.url));
const out='outputs/vn30-rollout/acceptance/tcb-2026-11-30/';
const docs='docs/fundamental-data-engine/';
const cutoff='2026-11-30';
const hash=b=>createHash('sha256').update(b).digest('hex');
const canon=x=>Array.isArray(x)?x.map(canon):x!==null&&typeof x==='object'
  ?Object.fromEntries(Object.keys(x).sort().map(k=>[k,canon(x[k])])):x;
const digest=x=>hash(JSON.stringify(canon(x)));
const pins={};
function pin(id,path,pointer='') {
  const bytes=readFileSync(path);
  pins[id]={path,sha256:hash(bytes),pointer};
  return bytes;
}
const read=(id,path)=>JSON.parse(pin(id,path));
const scope=read('scope',here+'TCB_RESEARCH_SCOPE.json');
const prior=read('wr01',out+'TCB_WR01_ACCEPTED_SCORECARD_PAYLOAD.json');
const originalFreeze=read('wr01Freeze',out+'TCB_WR01_EVIDENCE_FREEZE.json');
const wr01Acceptance=read('wr01Acceptance',out+'TCB_WR01_OWNER_RESEARCH_ACCEPTANCE.json');
assert.equal(wr01Acceptance.status,'ACCEPTED_RESEARCH_ONLY');
assert.deepEqual(wr01Acceptance.identity,prior.identity);
assert.equal(wr01Acceptance.result.path,pins.wr01.path);
assert.equal(wr01Acceptance.result.sha256,pins.wr01.sha256);
assert.deepEqual(wr01Acceptance.executionAuthorization,prior.authorization);
assert.equal(hash(readFileSync(prior.authorization.path)),prior.authorization.sha256);
assert.equal(prior.freeze.sha256,pins.wr01Freeze.sha256);
assert.deepEqual([scope.request.ticker,scope.request.sector,scope.request.referenceDate,scope.request.purpose],
  [prior.identity.ticker,prior.identity.sector,prior.identity.cutoff,'RETROSPECTIVE_RESEARCH']);
assert.deepEqual(scope.request.universe,prior.identity.universe);
assert(Object.values(scope.permissions).every(v=>v===false));
pins.scope.path=here.slice(process.cwd().length+1)+'TCB_RESEARCH_SCOPE.json';
const c3dir=out+'c3-final-bounded-remediation/';
const c3Path=c3dir+'TCB_C3_FINAL_EVIDENCE_AND_DISPOSITION_MATRIX.json';
const c3=read('c3',c3Path).calculations;
const c2=read('c2',out+'c2-solution-qualification/TCB_C2_QUALIFICATION_CANDIDATES.json').calculations;
const annual=read('annualReceipt',docs+'tcb-fh-stress/2026-12-04/TCB_FY2025_ANNUAL_RESEARCH_ACCEPTANCE_RECEIPT.json');
assert.equal(pins.annualReceipt.sha256,'7db4bd03f43ea52b94b439e17bcc31f86adf0fd05bb048ee0e24d43a339d5f4d');
assert.equal(annual.status,'APPROVED_RESEARCH_BASELINE');
for (const entry of annual.acceptances) {
  const raw=readFileSync(entry.proposal.path);
  const {payload,payloadHash,proposedOwnerStatement}=JSON.parse(raw);
  assert.equal(hash(raw),entry.proposal.sha256);
  assert.equal(digest(payload),entry.proposal.payloadHash);
  assert.equal(payloadHash,entry.proposal.payloadHash);
  assert.equal(proposedOwnerStatement,entry.ownerStatement);
  for (const ref of [payload.scope,...payload.references]) assert.equal(hash(readFileSync(ref.path)),ref.sha256);
}
const stress=read('annualStress',docs+'tcb-fh-stress/2026-12-04/TCB_FY2025_FH_STRESS_RESULT.json');
const val=read('valuation',docs+'tcb-unified-bank-valuation/2026-12-04/TCB_UNIFIED_BANK_VALUATION_RESULT.json');
assert.deepEqual([val.status,val.cutoff,val.market.ticker,val.assessment[1].ke,val.keSensitivity.ke],
  ['RESEARCH_CLOSED',cutoff,'TCB',.11164538,.13]);
assert.deepEqual(val.validation.map(v=>[v.id,v.points,v.routes.A.gaps]),[
  ['VAL-PRIMARY',4,[]],['VAL-RET',0,[]],['VAL-MOS',0,[]]]);
for(const source of c3.reserves.primarySourcePins) assert.equal(hash(readFileSync(source.path)),source.sha256);
pin('q3presentation',c3dir+'Q3Presentation.pdf','physical pp. 8, 19–21, 30–31');
pin('rpt',c3dir+'TCBSRelatedParty.pdf','resolution 0631 section 1.1');
pin('esop',c3dir+'ESOP.pdf','physical p. 4');
pin('reserves',c3Path,'/calculations/reserves');
pin('mix',c3Path,'/calculations/earningsMix');
pin('migration',c3Path,'/calculations/migration');
pin('psv',c3Path,'/calculations/shareEconomics');
pin('deployment',c3Path,'/calculations/deployment');
pin('distribution',pins.c2.path,'/calculations/distribution');
pin('parentRetention',pins.c2.path,'/calculations/parentRetention');
pin('esopEconomics',pins.c2.path,'/calculations/esop');
pin('perShare',pins.c2.path,'/calculations/perShare');
const readModule=async name=>{
  pin(name,'src/domain/current-scoring/'+name+'.ts');
  return load(name);
};
const {scoreCashRealization}=await readModule('bq-cash-res-research');
const {scoreGrowth,projectGrowth}=await readModule('gq-research');
const {scoreIndustry}=await readModule('ic-research');
const {evaluateRiskGovernance,thesisSensitivity}=await readModule('risk-governance-research');
const {assessReasonedRiskDistribution}=await readModule('reasoned-risk-distribution');
const {assessCapitalAllocation}=await readModule('capital-allocation-research');
const {validateRej,REJ}=await readModule('reasoned-economic-judgment');
const {resolveEconomicQualityEffectiveScore,aggregateResearchEffectiveScores}=await readModule('research-effective-score');
pin('rubrics','src/domain/scoring/methodology.ts');
for (const [id,path] of Object.entries({
  policy:'docs/01 SYSTEM/SCORING_MODEL_v1.0.md',
  metrics:'docs/03 SCORING/METRIC_DEFINITIONS.md',sector:'docs/03 SCORING/SECTOR_NORMALIZATION.md',
  wp5:'docs/03 SCORING/WP5_VALUE_INVESTING_ANALYSIS_AMENDMENT_v2.0.json',
  worker:'tools/scoring/vn30_research_worker.py',
})) pin(id,path);
const {RUBRICS}=await jiti.import(resolve('src/domain/scoring/methodology.ts'));
const band=(id,points)=>RUBRICS.find(r=>r.id===id).bands.find(b=>points>=b.min&&points<=b.max).label;
const usable=ref=>Object.hasOwn(pins,ref);
const note=(rationale,...refs)=>({rationale,refs});
const counter=(rationale,effectOnBand,...refs)=>({...note(rationale,...refs),disposition:'BOUNDED_LIMITATION',effectOnBand});
const limits={cash:'Core reserve bridge is a credit/recognition proxy. Q3 migration pools collection and write-off; it cannot isolate cash collections.',
  growth:'FY fee momentum extends into Q3, but CIBG concentration, flat NAPAS share, lower CASA and worsening credit limit extrapolation.',
  cycle:'Lending demand and fee activity offset margin compression and adverse credit migration. Regulatory capital is excluded from the upside.',
  unc:'Joint range is modeled sensitivity, not a probability distribution. Credit, margins, terminal normalization and payout cannot be estimated precisely.',
  risk:'The TCBS depository appointment identifies a distinct conflict channel. Fees, beneficiary terms and demonstrated control outcomes are missing, so neither adverse economics nor bounded effective mitigation is established.',
  dist:'Actual issuer cash entitlement and accounting equity movement reconcile. Scope-aligned post-distribution prudential capital/funding and retention economics are unbounded, so observed payout does not settle either band.',
  reinv:'Technology spend and outcomes have no dated same-scope deployment linkage; TCBS IPO and operating outcomes neither establish accretion nor demonstrate destruction.',
  dil:'The October bonus is proportionate and November ESOP subscription starts in December. Historic non-proportional ESOP offsets and event-date net transfer remain unbounded.',
  psv:'Positive action-restated FY24–25 EPS and Q3 pro forma BVPS are compatible with cycle effects and equity movements. Retained cycle-normalized comparisons cannot distinguish durable compounding from reported uplift.'};
const {fy2025,h1}=c3.reserves;
for (const r of [fy2025,h1]) assert.equal(r.opening+r.expense-r.utilization,r.closing);
const cashInput={
  realization:{...note('Same-scope FY2025 and H1 core reserve use reconciles against recognized expense; written-off recovery and unpaid interest are separate.','reserves','migration'),route:'BANK_RECOGNITION',comparable:true},
  recognition:note('FY uncollected interest rose 21.34%; new Q3 NPL and higher normal specific provision qualify realization.','reserves','migration'),
  oneOffs:{...note('Keep recovery income distinct from reserve utilization and recognize neither as recurring core operating realization.','reserves','mix'),material:true,resolved:true},
  workingCapital:{...note('Core bank credit/recognition bridge substitutes for industrial cash conversion.','reserves'),material:false,resolved:true},
  capex:{...note('Industrial maintenance capex split is outside this BANK recognition route.','reserves'),material:false,resolved:true,splitAvailable:false},
  exceptional:note('Strong recurring realization is unsupported.','reserves','migration'),
  proposed:{band:band('BQ-CASH',3),points:3,strongerEvidence:false,maximumPrerequisitesMet:false,exceptionalJustification:''},
  counter:{...note('FY/H1 reserve additions exceeded utilization; unpaid interest and Q3 migration prevent the upper adequate or strong bands.','reserves','migration'),resolved:true}};
const cash=scoreCashRealization(cashInput,'BANK',usable);
const growthTopics={
  runway:note('FY net fee growth 9.07%, main-bank adoption approximately 25% to 28%, and 9M net fees 8,444 to 11,823bn.','mix'),
  reinvestment:note('Established payment distribution and reported technology spend; deploying more assets requires capital and funding.','mix','deployment'),
  funding:note('CASA declined 2.8pp sequentially and NIM LTM dropped 3.8% to 3.5%.','mix'),
  execution:note('Retail net fees 3,156 to 3,787bn and CIBG fees 5,047 to 7,318bn; corroborates monetization beyond adoption alone.','mix'),
  multi_year_opportunity:note('FY and comparable interim evidence supports a multi-year but constrained fee runway, not a high conviction lending extrapolation.','mix','migration')};
const growthScenarios=val.assessment.map(c=>{
  const operatingIncome=(openLoans,endLoans)=>(openLoans+endLoans)/2/c.operating.loanShareOfEarningAssets*
    c.operating.nim*(1+c.operating.nonInterestShareOfNII);
  const first=c.years[0], fourth=c.years[3], fifth=c.years[4];
  const revenue=operatingIncome(val.current.startLoans,first.loans);
  const terminal=operatingIncome(fourth.loans,fifth.loans);
  const retained=first.equity-first.open;
  return {name:c.name,revenue,years:5,growth:(terminal/revenue)**.25-1,
    margin:first.earnings/revenue,reinvestment:retained/revenue,
    workingCapital:'BANK illustration retains the underlying loan and deposit forecast; generic cash columns are inapplicable.',
    funding:'Growth follows the retained WP5 capital-constrained operating paths.',
    rationale:'Income is projected NII plus modeled noninterest income. Margin is common earnings/income. Reinvestment is retained common earnings/income. Generic industrial EBIT/cash proxy outputs are excluded.',refs:['mix','valuation']};
});
const growthInput={id:'GQ-FWD',normalization:'BANK',scopeAligned:true,
  direct:{proposal:null,evidence:growthTopics,detailGap:'DETAILED_CONVERSION_AND_FUNDING_UNAVAILABLE',knownAdverse:false},
  profile:{proposal:{band:'MODERATE_GROWTH_OUTLOOK_WITH_MATERIAL_CONSTRAINTS',points:3,
    rationale:growthTopics.multi_year_opportunity.rationale,higher:'CIBG concentration, credit and funding weaken visibility.',
    lower:'Both retail and CIBG fees grew on a like-for-like basis alongside repeated adoption.'},evidence:growthTopics,reason:limits.growth},
  counter:[counter(limits.growth,'Restricts score to moderate; observed revenue and adoption gains remain.','mix','migration')],
  limitations:[limits.growth],assumptions:['Forward path is a sensitivity; loan growth and industrial cash measures are not direct proxies for bank income.'],scenarios:growthScenarios};
const growth=scoreGrowth(growthInput,'BANK',usable);
const cycleTopics={
  demand:note('YTD same-presentation credit growth remained positive, 16.8% versus 16.3%.','mix'),
  comparable_trends:note('LTM NIM 3.8% to 3.5%; net fee growth 40.0% in comparable nine-month windows.','mix'),
  normalization:note('Separate bank spreads and credit migration from secular payments adoption and formal capital.','mix','migration'),
  forward_risk:note('Lower CASA and higher normal specific provision limit favorable cycle asymmetry.','mix','migration'),
  vulnerability:note('NPL increased sequentially, and collections/write-offs are combined in migration.','migration'),
  mixed_exposure:note(limits.cycle,'mix','migration'),
  cycle_upside:note('Credit volumes and transaction fee demand support the positive side.','mix'),
  cycle_downside:note('NIM, CASA, provision and migration point to downside.','mix','migration')};
const industryInput={id:'IC-CYCLE',normalization:'BANK',
  scope:{issuer:'TCB',industry:'Vietnam commercial banking',segment:'Consolidated bank and reported fee segments',
    product:'Credit, funding and transactions',geography:'Vietnam',customers:'Retail and corporate',
    comparators:'TCB same-presentation comparisons',period:'FY2025 foundation, Q3/9M2026 vs comparable periods',
    consolidation:'Issuer consolidated metrics; fees on disclosed segment scopes',associates:'No look-through inference',
    representativeness:'TCB exposure rather than system-wide cycle forecast'},
  evidenceFamilies:{cycle:{origin:'ISSUER',ref:'mix'}},
  ownership:[{family:'cycle',refs:['mix','migration'],primary:'IC-CYCLE',channel:'Demand/repricing versus cyclical asset deterioration',
    secondary:['IC-CYCLE'],commonDependency:'Consolidated operating comparison',independence:'Distinct from platform adoption and stress solvency',
    duplication:'No capital buffer credit or incremental allocation attribution',counterevidence:'Margin and credit deteriorated',
    admission:'Retained issuer disclosure, retrospective research use'}],
  direct:{proposal:null,evidence:{},gap:'NORMALIZED_ASYMMETRY_OR_SURVIVABILITY_UNAVAILABLE',knownAdverse:false},
  profile:{proposal:{band:'MIXED_OR_BALANCED_CYCLE_EXPOSURE',points:1,rationale:limits.cycle,
    higher:'No demonstrated normalized favorable forward asymmetry.',lower:'Same-scope demand and fee activity remain positive.'},
    evidence:cycleTopics,reason:limits.cycle},
  assumptions:['No decomposition claims an exact cyclical contribution.'],limitations:[limits.cycle],
  counter:[counter('Credit cost and funding conditions deteriorated despite demand.','Prevents favorable cycle conclusion.','mix','migration')]};
const cycle=scoreIndustry(industryInput,'BANK',usable);
const evidence=(kind,statement,...refs)=>({kind,statement,refs});
const facts=[
  ['mix','OBSERVED_VARIABILITY','Market-sensitive NIM, fee mix and credit data in comparable issuer windows','2026-11-30'],
  ['migration','OBSERVED_VARIABILITY','Normal specific provision 282 to 755bn sequentially and migration evidence','2026-11-30'],
  ['rpt','RELATED_PARTY_DECISION','Board approved TCBS bond depository role','2026-11-13'],
  ['distribution','DISTRIBUTION','2025 observed issuer entitlement reconciles to parent accounting movement','2026-11-30'],
  ['parentRetention','CAPITAL','FY and H1 accounting and prudential evidence use different scopes','2026-11-30'],
  ['deployment','DEPLOYMENT','Issuer technology spend and subsidiary outcome observations on distinct scopes','2026-11-30'],
  ['esop','ACTION','November issuer ESOP announcement and December subscription window','2026-11-20'],
  ['esopEconomics','ACTION','Historical cohort terms and sensitivity record','2026-11-30'],
  ['psv','PER_SHARE','FY action-restated reported EPS and Q3 book bridge','2026-11-30'],
].map(([id,kind,detail,publicBy])=>({id,kind,detail,publicBy,classification:'FACT',state:'OBSERVED',
  topic:kind,evidence:'RETAINED_REVIEW',source:pins[id].path,pointer:pins[id].pointer}));
const freeze={ticker:'TCB',sector:'BANK',cutoff,informationCutoff:cutoff,sha256:digest(pins),facts};
const sourceUsable=(source,pointer)=>Object.values(pins).some(row=>row.path===source&&row.pointer===pointer);
const scenarios={downside:val.assessment[0].projection,base:val.assessment[1].projection,upside:val.assessment[2].projection};
const sensitivity=thesisSensitivity(val.market.price,scenarios);
const uncDef=RUBRICS.find(r=>r.id==='RG-UNC');
const reviewDimensions=(findings,refs)=>findings.map((finding,i)=>({id:'RV0'+(i+1),challenge:
  ['Historical comparability','External check where relevant','Operating economics','Calculation scope','Adverse evidence','Band sensitivity'][i],
  finding,refs:i===1?[]:refs}));
const riskFindings=['FY and Q3 support credit and fee variability.', 'Independent probability forecast is optional.',
  'Valuation scenarios jointly pair credit, book growth and terminal assumptions.',
  'EPS and terminal proceeds are bound to post-bonus shares; zero distribution credit is explicit.',
  'Wider return outcomes follow from both reported variability and uncertain normalization.',
  'No claim that downside and upside are statistical limits.'];
const riskReviewFor=(id,limit,findings,refs,blockers=[])=>({disposition:blockers.length?'REJECTED':'ACCEPTED_WITH_LIMITATIONS',
  limits:limit,dimensions:reviewDimensions(findings,refs),blockers});
const riskInitial={ticker:'TCB',cutoff,freeze:freeze.sha256,revision:0,candidates:{'RG-UNC':{A:{
  route:'A',points:0,band:band('RG-UNC',0),topics:Object.fromEntries(uncDef.topics.map(t=>[t,['mix','migration']])),
  rationale:'Observed variability and coherent WP5 paths produce material directional uncertainty.',
  higher:'Manageable uncertainty is unsupported given the sign-changing range and dependence on terminal normalization.',
  lower:'High uncertainty is the floor. The finite scenarios are descriptive research sensitivities.',
  counterevidence:'Historically profitable bank with growing fees and reported capital; these do not narrow return sensitivity.',
  limits:limits.unc,confidence:[2,1,1,1,1],confidenceRationale:'Reported variability and executed scenarios; low precision on terminal values.',
  materialContradiction:false,thesis:{classification:'HIGH',
    observedVariability:'Normal specific provision increased 2.68× sequentially while trailing NIM contracted 30 bp.',
    refs:['mix','migration'],shared:['credit and funding trajectory','sustainable common return and terminal valuation'],
    scenarioCoherence:'Use three retained capital-constrained WP5 paths with the same cutoff/share entitlement.',
    rangeJustification:'Observed 2026 divergence and model-dependent terminal ROE generate downside and upside cases.',
    artificialRange:false}
}}}};
const riskReview={proposal:digest(riskInitial),freeze:freeze.sha256,revision:0,rubrics:{
  'RG-UNC':riskReviewFor('RG-UNC',limits.unc,riskFindings,['mix','migration']),
  'RG-RISK':riskReviewFor('RG-RISK',limits.risk,[
    'Reviewed the observed TCBS transaction.', 'Independent fee/margin evidence absent.',
    'A decision and a loss channel are distinct.', 'Avoid scoring FH credit or RG-GOV a second time.',
    'Approval gives some process evidence but no priced economic loss.', 'Fees and effectiveness could change the band.'],['rpt'],
    [{code:'RB03',dependency:'Independent residual exposure and controls',reason:limits.risk}])}};
const riskPacket={initial:riskInitial,initialReview:riskReview,finalReview:riskReview};
const riskRows=evaluateRiskGovernance(freeze,riskPacket,sensitivity,digest,sourceUsable);
const uncert=riskRows.find(r=>r.id==='RG-UNC');
const standardRisk=riskRows.find(r=>r.id==='RG-RISK');
const capitalDescriptions={
  'CA-REINV':{limit:limits.reinv,refs:['deployment'],known:['identifiedDecisions','maAndDisposalsReviewed']},
  'CA-DIST':{limit:limits.dist,refs:['distribution','parentRetention'],known:['paidVsAnnounced']},
  'CA-DIL':{limit:limits.dil,refs:['esop','esopEconomics'],known:['authoritativeTerms','entitlementAligned','actionsComparable']},
  'CA-PSV':{limit:limits.psv,refs:['psv','mix'],known:['actionsComparable','scopeComparable']},
};
const makeCapitalModel=(id,route)=>{
  const {limit,refs,known}=capitalDescriptions[id];
  return {route,points:null,band:null,topics:Object.fromEntries(RUBRICS.find(r=>r.id===id).topics.map(topic=>[topic,refs])),
    rationale:limit,counterevidence:limit,limitation:limit,reopening:limit,confidence:[2,1,1,0,1],
    criteria:Object.fromEntries(known.map(key=>[key,true])),overlapResolved:true};
};
const caInitial={ticker:'TCB',cutoff,freeze:freeze.sha256,revision:0,models:Object.fromEntries(
  Object.keys(capitalDescriptions).map(id=>[id,{B:makeCapitalModel(id,'B'),A:makeCapitalModel(id,'A'),
    ...(['CA-REINV','CA-DIL'].includes(id)?{PROXY:makeCapitalModel(id,'PROXY')}:{})}]))};
const caReview={freeze:freeze.sha256,proposal:digest(caInitial),revision:0,rows:Object.fromEntries(
  Object.entries(capitalDescriptions).map(([id,{limit,refs}])=>[id,{disposition:'RETAIN_NR',
    dimensions:reviewDimensions([
      'Verified retained issuer data and dates on the reported basis.',
      'No supplementary evidence used.',
      limit,
      'Observed quantities and calculated sensitivities are kept separate.',
      'Favorable and unfavorable outcomes remain consistent with the reviewed evidence.',
      'Both numeric directions were evaluated; the noted dependency can change the outcome.',
    ],refs),blockers:[{code:'RB03',finding:limit}]}]))};
const caPacket={initial:caInitial,initialReview:caReview,finalReview:caReview};
const caRows=assessCapitalAllocation(freeze,caPacket,digest,sourceUsable);
const caById=Object.fromEntries(caRows.map(row=>[row.id,row]));
function reasoned(id,detailed,methodA,limit,fact,calc,against){
  const refs=fact.refs;
  const initial={rubric:id,ticker:'TCB',cutoff,sector:'BANK',freeze:freeze.sha256,revision:0,points:null,band:null,
    support:calc?[fact,calc]:[fact],counterevidence:[against],
    uncertainties:[{evidence:evidence('UNKNOWN',limit,...refs),materiality:'COULD_REVERSE',reasoning:limit}],
    ...(id==='RG-RISK'?{exposedControl:{state:'DISCLOSED',evidence:fact}}:{actualDistribution:fact}),
    rationale:limit,higher:'A positive band needs a defensible scope-aligned basis.',
    lower:'A low numeric band needs affirmative support for weak economics or genuine exposure.',confidence:[2,1,1,0,1]};
  const checks=reviewDimensions(['Verify the retained event and dates.', 'Independent economics absent.',limit,
    'Separate corporate disclosure scope, booked cash and confirmed loss.',
    'Uncertainty can move the band in either direction.', 'Reopen only if the material discriminator is resolved.'],refs);
  const finalReview={proposal:digest(initial),freeze:freeze.sha256,revision:0,disposition:'RETAIN_NR',checks,
    blockers:[{code:'RB03',reason:limit}]};
  const packet={initial,initialReview:finalReview,finalReview};
  return {packet,result:assessReasonedRiskDistribution({ticker:'TCB',sector:'BANK',cutoff,freeze:freeze.sha256,rubric:id,
    purpose:'ISOLATED_RESEARCH',approvedPredecessor:false,authorizedResearchScope:true},detailed,methodA,packet,digest,usable)};
}
const reasonedRisk=reasoned('RG-RISK',standardRisk.routes.B,standardRisk.routes.A,limits.risk,
  evidence('FACT','November resolution identifies the related-party appointment, with a board process.','rpt'),null,
  evidence('FACT','The disclosed resolution identifies the appointment and approval; it establishes no adverse fee or reported failure.','rpt'));
const reasonedDist=reasoned('CA-DIST',caById['CA-DIST'].routes.B,caById['CA-DIST'].routes.A,limits.dist,
  evidence('FACT','Issuer common cash entitlement and parent equity movement reconcile.','distribution'),
  evidence('CALCULATED','VND 4,960.368bn equals 19.61% of audited common-owner earnings as a group-scope reference.','distribution'),
  evidence('FACT','Observed capital relates to the consolidated regulatory group; parent cash availability after requirements remains unbounded.','parentRetention'));
function rej(id,fact,calculation,against,refs) {
  const limit=capitalDescriptions[id].limit;
  const asEvidence=statement=>({statement,refs});
  const input={methodology:REJ,rubric:id,band:null,judgment:limit,facts:[asEvidence(fact)],
    calculations:[asEvidence(calculation)],estimates:[],support:[],counterevidence:[asEvidence(against)],
    limitations:limit,dependency:limit,whyNoBand:limit,confidence:[2,1,1,0,1]};
  const review={disposition:'RETAIN_NR',checks:Object.fromEntries(reviewDimensions([
    fact,'External exact confirmation is optional.',limit,calculation,against,'Materially different outcomes remain unbounded.'
  ],refs).map(({id,finding})=>[id,asEvidence(finding)])),blockers:[{code:'RB03',challenge:'Separate realized economics from observed activity.',
    requirement:limit,defect:limit,effectOnBand:'Either numeric direction can change.',
    alternative:'Detailed and applicable public proxy routes tested before REJ.'}]};
  return {input,review,result:validateRej(input,review,new Set(refs.filter(usable)))};
}
const reinv=rej('CA-REINV','Technology and infrastructure expenditure and TCBS execution are recorded.',
  'Reported expense grew from VND 2,900bn to VND 3,800bn (+31.03%).',
  'Expense and TCBS activity are on different scopes and show no attributable deployment/operating outcome.',['deployment']);
const dilution=rej('CA-DIL','October 2026 bonus issuance is pro rata and November 20 ESOP subscription begins after cutoff.',
  'Retained historical restricted-value sensitivity implies approximately VND 314–541bn transfer before benefits; these are scenario estimates.',
  'Actual compensation offsets could change historical cohort economics. The proportional bonus alone cannot determine the broader discipline band.',
  ['esop','esopEconomics']);
const annualGrowthImpact={
  status:'MATERIAL_IMPACT_UNRESOLVED',refs:['mix','migration'],
  reasoning:'Lower trailing NIM, weaker CASA and adverse provision migration can change the normalized common spread. The positive accepted FY spread is still the latest valid comparable baseline, with no verified reversal.'};
const bqBaseline=annual.acceptances.find(row=>row.rubric==='BQ-EQ');
const stressBaseline=annual.acceptances.find(row=>row.rubric==='FH-STRESS');
const bqEffective=resolveEconomicQualityEffectiveScore({
  latestValidAssessment:{points:bqBaseline.points,financialPeriod:'FY2025'},updateStatus:'MATERIAL_REVIEW_PENDING',
  current:{validity:'NOT_RATED',points:null,updateStatus:'MATERIAL_REVIEW_PENDING',inheritanceGaps:[],
    review:{cutoff,financialPeriod:'Q3/9M2026',changes:[annualGrowthImpact],reassessmentTriggers:[
      'Comparable interim normalized common ROE and funding/credit incidence'],limitations:[annualGrowthImpact.reasoning]}}
});
assert.deepEqual([bqEffective.points,bqEffective.validity,bqEffective.currentReassessmentPoints],[3,'PROVISIONAL',null]);
const currentStressLimit='The three-month 10% haircut changes signed funding headroom from +VND 25,474.916bn to −VND 13,763.569bn. The current funding need and stress-loss bridge have not established continued applicability of the FY vulnerability band. Existing WP2 Method A retention requires qualified carry-forward and suppresses generic provisional fallback on a failed applicability review.';
const numeric=(points,band,route,basis,refs,limitation,validator,confidence)=>({
  points,band,route,basis,refs,limitations:[limitation],validator,confidence,validity:'CONFIRMED_CURRENT',
  evidenceClassification:['FACT','CALCULATED','ANALYST_JUDGMENT']});
const nr=(route,refs,limit,validator,confidence)=>({
  points:null,band:null,route,basis:'FY2025_PLUS_ELIGIBLE_2026_REVIEW',refs,limitations:[limit],validator,confidence,validity:'N/R',
  evidenceClassification:['FACT','CALCULATED','ANALYST_JUDGMENT','MATERIAL_UNKNOWN']});
const replacements={
  'BQ-EQ':{...numeric(bqEffective.points,bqBaseline.band,'BANK_ROUTE_B_LATEST_VALID','FY2025_APPROVED_PROVISIONAL_AT_CUTOFF',
    ['annualReceipt','mix','migration'],annualGrowthImpact.reasoning,{status:'RETAINED_FY_VALIDATOR_PASS_EFFECTIVE_SCORE_CHECK',result:bqEffective},null),
    validity:'PROVISIONAL',historicalPoints:bqBaseline.points,directCurrentPoints:null},
  'FH-STRESS':{...nr('BANK_METHOD_A_ANNUAL_ONLY',['annualReceipt','annualStress','c3','valuation'],currentStressLimit,
    {status:'ANNUAL_PASS_CURRENT_APPLICABILITY_UNESTABLISHED',gaps:['QUALIFIED_CONTINUED_APPLICABILITY_REQUIRED']},null),
    historicalPoints:stressBaseline.points,directCurrentPoints:null,formalLiquidityAdequacy:'NOT_ASSESSED',formalStressSurvivability:'NOT_ASSESSED'},
  'BQ-CASH':numeric(cash.points,cash.band,cash.route,'FY2025_PLUS_H1_Q3_2026',['reserves','mix','migration'],limits.cash,cash,6),
  'GQ-FWD':numeric(growth.points,growth.band,growth.route,'FY2025_PLUS_Q3_2026',['mix','migration','valuation'],limits.growth,growth,6),
  'IC-CYCLE':numeric(cycle.points,cycle.band,cycle.route,'FY2025_PLUS_Q3_2026',['mix','migration'],limits.cycle,cycle,6),
  'RG-UNC':numeric(uncert.points,band('RG-UNC',0),'WP6_METHOD_A','FY2025_PLUS_Q3_AND_NOVEMBER_WP5',
    ['mix','migration','valuation'],limits.unc,uncert,6),
  'RG-RISK':nr('WP6_B_THEN_A_THEN_REASONED',['rpt'],limits.risk,{standard:standardRisk,reasoned:reasonedRisk.result},5),
  'CA-DIST':nr('WP7_B_THEN_A_THEN_REASONED',['distribution','parentRetention'],limits.dist,{standard:caById['CA-DIST'],reasoned:reasonedDist.result},5),
  'CA-REINV':nr('WP7_B_PX04_A_REJ',['deployment'],limits.reinv,{standard:caById['CA-REINV'],rej:reinv.result},5),
  'CA-DIL':nr('WP7_B_PX05_A_REJ',['esop','esopEconomics'],limits.dil,{standard:caById['CA-DIL'],rej:dilution.result},5),
  'CA-PSV':nr('WP7_B_THEN_A',['psv','perShare','mix','valuation'],limits.psv,caById['CA-PSV'],5),
};
for(const result of val.validation) {
  replacements[result.id]=numeric(result.points,result.routes.A.band,'WP5_V2_ROUTE_A','NOVEMBER_REASSESSMENT',
    ['valuation'],result.routes.A.proposal.higher,{status:'PRESERVED_EXECUTED_VALIDATOR',result},result.confidence.total);
}
assert.deepEqual([cash.points,growth.points,cycle.points,uncert.points],[3,3,1,0]);
assert.deepEqual([reasonedRisk.result.fallback.points,reasonedDist.result.fallback.points,reinv.result.points,dilution.result.points],Array(4).fill(null));
const rows=RUBRICS.map(({id,max,category})=>{
  const previous=prior.rubrics.find(r=>r.id===id);
  assert.equal(previous.max,max);
  if(replacements[id]) return {id,max,category,...replacements[id]};
  assert(previous.effectivePoints!==null && previous.assessmentCutoff===cutoff && previous.status==='CONFIRMED_CURRENT');
  const judgment=previous.proposal.current.judgment;
  assert.equal(previous.review.current.disposition,'ACCEPTED_WITH_LIMITATIONS');
  assert.equal(previous.review.current.blockers.length,0);
  const dependencies=prior.dependencies[id];
  for(const ref of Object.values(dependencies)) assert(/^[0-9a-f]{64}$/.test(ref));
  return {id,max,category,points:previous.effectivePoints,band:judgment.band,route:previous.proposal.current.route,
    basis:'ACCEPTED_WR01_SAME_CUTOFF_REFERENCE',validity:previous.status,refs:['wr01','wr01Freeze','wr01Acceptance'],
    evidencePins:dependencies,limitations:[judgment.limitations],confidence:judgment.confidence.reduce((total,n)=>total+n,0),
    validator:{status:'PRESERVED_ACCEPTED_WR01',review:previous.review.current},
    evidenceClassification:['ACCEPTED_WR01_BOUND_EVIDENCE']};
});
const comparable=rows.filter(r=>r.points!==null&&r.id!=='BQ-EQ').map(r=>({id:r.id,points:r.points,evidenceReference:r.refs[0]}));
const totals=aggregateResearchEffectiveScores(bqEffective,comparable);
assert.equal(totals.ratedWeight,rows.filter(r=>r.points!==null).reduce((n,r)=>n+r.max,0));
assert.equal(totals.assessedPoints,rows.reduce((n,r)=>n+(r.points??0),0));
const updated={scope:'ISOLATED_RESEARCH_ONLY',mode:'full-research-assessment',status:'PREPARED_FOR_CIO_REVIEW',
  identity:prior.identity,executionId:scope.executionId,predecessor:pins.wr01,predecessorExecution:prior.executionId,
  authority:{registered:false,formalScore:null,publicationAuthorized:false,investmentActionability:'BLOCKED'},
  methodologyPins:pins,annualBaselines:annual.acceptances,selectedKe:val.assessment[1].ke,sandboxKe:val.keSensitivity.ke,
  limitations:['Retrospective evidence and current knowledge; historical PIT is unqualified.',
    'Same-cutoff full successor only. Existing worker incremental mode requires a strictly earlier predecessor.',
    'Valuation and current standalone validators ran in isolated research; accepted WR01 rows are source-bound references.',
    'BQ-EQ is provisional. FH-STRESS 2/5 remains approved annually and is outside November coverage.'],
  rubrics:rows,totals,inputs:{cashInput,growthInput,growthScenarioCheck:growthScenarios.map(row=>({name:row.name,incomePath:projectGrowth(row).years.map(year=>year.revenue)})),industryInput,
    freeze,riskPacket,thesisSensitivity:sensitivity,caPacket,reasonedRisk:reasonedRisk.packet,reasonedDist:reasonedDist.packet,reinv,dilution},
  retainedArithmetic:{reserves:c3.reserves,earningsMix:c3.earningsMix,migration:c3.migration,
    psv:c3.shareEconomics,reinvestment:c3.deployment,distribution:c2.distribution.result,esopSensitivity:c2.esop.result,currentStress:stress.scenarios.currentThreeMonthSensitivity}};
assert.equal(originalFreeze.identity.ticker,'TCB');
console.log(JSON.stringify({candidateHash:digest(updated),candidate:updated},null,2));
