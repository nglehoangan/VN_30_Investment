import assert from 'node:assert/strict';
import { createHash } from 'node:crypto';
import { existsSync, readFileSync, realpathSync, writeFileSync } from 'node:fs';
import { createRequire } from 'node:module';
import { resolve } from 'node:path';
import { fileURLToPath, pathToFileURL } from 'node:url';

const folder = fileURLToPath(new URL('.', import.meta.url));
const root = 'docs/fundamental-data-engine/';
const prior = root + 'acb-wp5-wp6-wp7/2026-11-30/';
const growth = root + 'acb-wp3-growth-quality/2026-11-30/ACB_WP3_GROWTH_QUALITY_';
const closure = prior + 'targeted-v1.1/';
const policy = 'docs/03 SCORING/';
const read = path => JSON.parse(readFileSync(path));
const sha = bytes => createHash('sha256').update(bytes).digest('hex');
const digest = item => sha(JSON.stringify(item));
const pin = path => ({ path, sha256: sha(readFileSync(path)) });
function retain(name, value) {
  const path = folder + name + '.json';
  const bytes = JSON.stringify(value, null, 2) + '\n';
  if (existsSync(path)) assert.equal(readFileSync(path, 'utf8'), bytes, path);
  else writeFileSync(path, bytes, { flag: 'wx' });
}
const require = createRequire(realpathSync(resolve('node_modules/vitest/package.json')));
const vite = createRequire(require.resolve('vite/package.json'));
const { createJiti } = await import(pathToFileURL(vite.resolve('jiti')).href);
const jiti = createJiti(import.meta.url, { alias: { '@': resolve('src') }, fsCache: false });
const load = name => jiti.import(resolve('src/domain/current-scoring/' + name + '.ts'));
const { RUBRICS } = await jiti.import(resolve('src/domain/scoring/methodology.ts'));
const { scoreEconomicQuality } = await load('bq-eq-research');
const { scoreIncrementalEconomicQuality } = await load('bq-eq-incremental');
const { retainLatestValidEconomicQuality } = await load('bq-eq-retention');
const { resolveEconomicQualityEffectiveScore } = await load('research-effective-score');
const { scoreCashRealization, scoreBusinessResilience } = await load('bq-cash-res-research');
const { scoreIncrementalCashRealization, scoreIncrementalBusinessResilience } = await load('bq-cash-res-incremental');
const { scoreIndustry, scoreIncrementalIndustry, reviewIndustryOwnership, profiles } = await load('ic-research');
const { assessReasonedRiskDistribution, REASONED_RISK_DISTRIBUTION } = await load('reasoned-risk-distribution');
const {evaluateRiskGovernance,resolveRiskEffectiveScore} = await load('risk-governance-research');
const {assessCapitalAllocation,resolveCapitalEffective} = await load('capital-allocation-research');
const {PUBLIC_PROXY_REVIEW_OBSERVATION} = await load('public-proxy-review');
const old = read(closure + 'result.json');
const wp3 = read(growth + 'INPUT.json');
const wp3Evidence = read(growth + 'EVIDENCE_REGISTER.json');
const moatPeerPath=root+'acb-bq-moat/2026-11-30/ACB_BQ_MOAT_EVIDENCE_REGISTER.json';
const sourceData = {...wp3Evidence.evidence,bankPeers:read(moatPeerPath).evidence.peers};
for (const row of [...Object.values(sourceData), wp3.input, ...old.retainedPredecessors.map(x => x.source)].filter(Boolean))
  assert.equal(pin(row.path).sha256, row.sha256);
const amendment = policy + 'REASONED_RESIDUAL_RISK_DISTRIBUTION_DISCIPLINE_AMENDMENT_v1.0.json';
assert.equal(read(amendment).id, REASONED_RISK_DISTRIBUTION);
const approvedMethods = ['BQ_EQ_EVIDENCE_SUFFICIENCY_v1.0.json','BQ_EQ_INCREMENTAL_ASSESSMENT_v1.2.json',
  'BQ_EQ_EFFECTIVE_SCORE_ADDENDUM_v1.2.json','BUSINESS_QUALITY_CASH_RES_AMENDMENTS_v1.0.json',
  'WP4_INDUSTRY_COMPETITIVE_POSITION_AMENDMENT_v1.0.json'].map(name => pin(policy + name));
const executables = ['bq-eq-research','bq-eq-incremental','bq-eq-retention','research-effective-score',
  'bq-cash-res-research','bq-cash-res-incremental','ic-research','public-proxy-review','reasoned-risk-distribution']
  .map(name => pin('src/domain/current-scoring/' + name + '.ts'));
const external = read(folder + 'ACB_INDUSTRY_EXTERNAL_EVIDENCE.json');
const evidence = Object.fromEntries(Object.entries({...sourceData,...external.sources}).map(([id, item]) => [id,
  { periodEnd: item.periodEnd, publicBy: item.publicBy, ...(item.kind ? {kind:item.kind} : {}) }]));
const historicalAt = '2026-10-19', cutoff = '2026-11-30';
const registerPath=root+'vn30-research-consolidation/fa01-fa05-v1.0/VN30_RESEARCH_METHODOLOGY_REGISTRY_v1.1.json';
const methodRegistry=read(registerPath);
const registryEntry=methodRegistry.methods.find(x=>x.id===REASONED_RISK_DISTRIBUTION);
for (const row of [methodRegistry.predecessorRegistry,...registryEntry.approvalAndSources,...registryEntry.executables])
  assert.deepEqual(pin(row.path),row);
const approvedPaths=[
  root+'acb-bq-moat/2026-11-30/ACB_BQ_MOAT_APPROVED_RESEARCH_BASELINE_v1.0.json',
  root+'acb-wp2-financial-health/2026-11-30/ACB_WP2_FINANCIAL_HEALTH_APPROVED_RESEARCH_BASELINE_v1.0.json',
  growth+'APPROVED_RESEARCH_BASELINE_v1.0.json'];
const accepted=approvedPaths.map(read);
for(const approval of accepted) {
  assert.equal(approval.economicResearchLifecycle,'CLOSED');
  for(const row of [approval.input,approval.approvedResult,...(approval.executables??[])].filter(row=>row?.path))
    assert.deepEqual(pin(row.path),row);
}
const sourceManifest = { ticker:'ACB',exchange:'HOSE',sector:'BANK',cutoff, historicalAt,
  sources:sourceData, external: { sha256: sha(readFileSync(folder+'ACB_INDUSTRY_EXTERNAL_EVIDENCE.json')), ...external },
  methods:[...approvedMethods,pin(amendment)],methodRegistry:pin(registerPath),executables,
  canonical:['docs/01 SYSTEM/INVESTMENT_POLICY.md','docs/01 SYSTEM/RISK_POLICY_v1.0.md',
    'docs/01 SYSTEM/DECISION_FRAMEWORK_v1.0.md',policy+'METRIC_DEFINITIONS.md',policy+'SECTOR_NORMALIZATION.md',
    'src/domain/scoring/methodology.ts'].map(pin),
  windowFreezes:['FY2025','CURRENT'].map(w=>pin(prior+'ACB_SHARED_FREEZE_'+w+'.json')),
  exactBankOperands:sha(readFileSync(folder+'ACB_BANK_OPERANDS.json')),
  ownerApprovedBaselines:approvedPaths.map(pin), approvedPredecessors: [...new Map(old.retainedPredecessors.map(row=>[row.source.path,row.source])).values()],
  candidatePredecessor:pin(closure+'result.json'), inheritedClosureFreezes:['FY2025','CURRENT'].map(w=>pin(closure+'freeze-'+w+'.json')) };
retain('ACB_FINAL_EVIDENCE_MANIFEST',sourceManifest);
const formula = wp3.historicalSeries.map(r => ({year:r.year,reportedRoe:r.roePercent/100,
  normalizedEndEquityRoe:r.normalizedEarningsPerFixedShare65bp*wp3.forecastAnchors['2026'].shares/1e9/r.endingEquity}));
for (const row of formula) row.roeSpreadAt14To17=[row.normalizedEndEquityRoe-.17,row.normalizedEndEquityRoe-.14];
const val = read(prior+'ACB_WP5_VALUATION_RESULT.json');
const actual = read(folder+'ACB_BANK_OPERANDS.json');
const calc = {classification:'CALCULATED', roe:formula,wp5SustainableRepresentativeRoe:val.calculations[1].cases[1].terminalRoe,
  fyIndividualShareOfLoans:actual.annual.retailIndividualLoans/actual.annual.grossLoans,
  fyCommercialIndustryShareOfLoans:actual.annual.commercialIndustryLoans/actual.annual.grossLoans,
  fixedShareNormalization:'65 bp provision and removal of written-off recoveries from retained WP3; end book equity denominator sensitivity',
  fyInterestCashToAccrual:actual.annual.interestReceived/actual.annual.interestAccrued,
  fyServiceCashToAccrual:actual.annual.serviceReceived/actual.annual.serviceAccrued,
  q3InterestCashToAccrual:actual.interim.interestReceived/actual.interim.interestAccrued,
  q3ServiceCashToAccrual:actual.interim.serviceReceived/actual.interim.serviceAccrued,
  q3CreditGrowthFromYearEnd:wp3.forecastAnchors['2026'].startLoans/wp3.forecastAnchors.FY2025.startLoans-1,
  q3DepositGrowthFromYearEnd:wp3.forecastAnchors['2026'].startDeposits/wp3.forecastAnchors.FY2025.startDeposits-1};
const has = (id, asOf) => !!evidence[id] && evidence[id].periodEnd <= evidence[id].publicBy && evidence[id].publicBy <= asOf;
const rubric = id => RUBRICS.find(row=>row.id===id);
const band = (id,p) => rubric(id).bands.find(b=>b.min<=p&&p<=b.max).label;
const note = (refs,rationale) => ({refs,rationale});
const topic = (required,rationale) => ({required,supporting:[],rationale});
const proposal = (id,points) => ({points,band:band(id,points),strongerEvidence:false,maximumPrerequisitesMet:false,exceptionalJustification:''});
const confidence = (n=6) => ({dimensions:n===7?[2,1,2,1,1]:[2,1,1,1,1],
  rationale:'Dated evidence with independently retained uncertainty in material proxies and normalization.'});
const decisionNotes = {
  'BQ-EQ':{assessment:'Returns compress toward the equity hurdle; reported ROE and normalized economics diverge.',
    higher:'Current sustainable ROE and retained capital productivity do not establish durable supernormal returns.',lower:'Longer audited return history and positive operating earnings remain affirmative counterevidence.',
    trigger:'New audited normalized common earnings, equity cost or impaired capital productivity.'},
  'BQ-CASH':{assessment:'Gross-interest receipts broadly corroborate accrual earnings; the fee cash bridge and provisions qualify realization.',
    higher:'Fee and interest bridges, provision shifts and insurance deferrals do not demonstrate consistently strong realization.',
    lower:'Gross interest cash receipts near accrual provide affirmative support despite weak gross-fee comparability.',
    trigger:'Material divergence between gross accrual and collection, classification change, or surge in past-due interest.'},
  'BQ-RES':{assessment:'Retained lending and deposit breadth supports continued operations, with credit/funding sensitivities.',
    higher:'Severe-stress franchise protection, borrower concentration and pricing pass-through are unproven.',
    lower:'Retained retail/SME distribution and repeated profitable operation support a balanced conclusion.',
    trigger:'Large borrower/sector concentration, loss of deposit franchise or material cyclicality deterioration.'},
  'IC-IND':{assessment:'High intermediation demand and entry constraints coexist with rivalry, funding pressure and capital needs.',
    higher:'Independent reports show material funding competition and asset quality risk.',
    lower:'Demand, existing industry earnings and entry barriers support more than structural distress.',
    trigger:'New comparable system profitability, entry/regulation or funding and credit data.'},
  'IC-POS':{assessment:'Firm scale and active distribution support capability but lack independent matched segment or operating economics evidence.',
    higher:'An independently comparable peer or segment indicator is required to choose the established capability band.',
    lower:'An arbitrary weak band cannot stand in for missing corroboration.',
    trigger:'Independent comparable retail/SME activity, market reach and unit economics.'},
  'IC-CYCLE':{assessment:'Normalized industry demand and plausible expansion coexist with more expensive funding and rising loss sensitivity.',
    higher:'The detailed route requires favorable normalized asymmetry and financing survivability evidence.',
    lower:'Observed lending continuity and positive operating leverage support mixed exposure.',
    trigger:'Reassess on a material credit, funding, policy or demand phase transition.'}
};
function wp1Input(window) {
  const current = window==='CURRENT';
  const latest = current?'q3':'fy2025';
  const series = ['fy2022','fy2023','fy2024','fy2025'];
  const evidenceRefs = current?['q3','h1Capital','credit']:['fy2025','fyCapital'];
  const off = rationale => ({refs:[],rationale,material:false,resolved:true});
  const modeled = {material:true,resolved:true};
  const cashReady = current ? actual.interim.interestReceived !== null && actual.interim.serviceReceived !== null : true;
  return {
    'BQ-EQ':{
      attempts:[{route:'A',status:'UNAVAILABLE',rationale:'Headline returns do not isolate normalized common earnings by comparable scope.'},
        {route:'B',status:'SUPPORTED',rationale:'BANK sector-equivalent normalized common equity returns and equity hurdle.'}],
      returns:{...topic([...series,...(current?['q3','h1Capital']:['fyCapital'])],
        current?'Current common earnings, reserve pressure and WP5 sustainable equity-return trajectory were reviewed.':'FY2022–25 normalized common return series and range against Ke.'),
        measure:'ROE_ROTE',hurdle:'COST_OF_EQUITY',comparable:true,leverageReviewed:true,relativeToHurdleEstablished:true},
      persistence:{...topic(series,'Four comparable annual periods with common equity sensitivity.'),fiscalYears:[2022,2023,2024,2025],comparable:true},
      cost:{...topic(evidenceRefs,'WP3/WP5 retained cost-of-equity scenarios.'),low:.14,high:.17,
        method:'BANK equity cost analyst range',assumptions:'VND equity and issuer business-risk range',sensitivity:'Relative to 14–17% hurdle',
        limitations:'No observed issuer equity cost or ROTE normalization'},
      margins:{...topic([latest],'Credit costs and NIM pressures bound economics.'),material:true,contradictionResolved:true},
      counter:topic(current?['q3','credit','fy2025']:['fy2025','fy2022'],
        'Reported growth and historical above-hurdle economics coexist with deteriorating normalized spread.'),
      proposed:{...proposal('BQ-EQ',current?3:5),strongerEvidence:'',durableSuperior:false}},
    'BQ-CASH':{
      realization:{...note(cashReady?[latest]:[],'Matched direct consolidated gross interest and service cash receipts to accrual categories; no industrial cashflow ratio.'),
        comparable:cashReady,route:'BANK_RECOGNITION'},
      recognition:note([latest,'fy2025'],'Accrual, overdue interest reversal, service delivery and bancassurance support fee deferrals.'),
      oneOffs:{...note([latest,'fy2025'],'Separate recovery of written-off loans and compare credit provisions; no assumption of repeatable recoveries.'),...modeled},
      workingCapital:off('Industrial working-capital conversion is not used; bank financing balances treated separately.'),
      capex:{...off('No industrial FCF test in the recognition route.'),splitAvailable:false},
      exceptional:note([],'No maximum proposed.'),
      counter:{...note([latest,'fy2025'],'Cash timing, higher provisions and recoveries qualify recurring earnings. No inference of cash receipt from reported profit.'),resolved:true},
      proposed:cashReady?proposal('BQ-CASH',3):null},
    'BQ-RES':{
      concentration:{...note([latest,'annualIR'],'Retail/SME credit and deposit access give sector-equivalent mix evidence; individual borrower concentration not measured.'),
        basis:'QUALIFIED_ALTERNATIVE',customerShare:null,mitigation:note([latest],'Depositor and borrower franchise across multiple customer segments.')},
      cyclicality:note([...series,latest],'Recurring profitable delivery across changing rates and credit costs.'),
      pricing:{...note([latest,'fy2025'],'NIM, income and pricing pressure assessed through retained interest spread and operating sensitivity.'),...modeled},
      stress:{...note(evidenceRefs,'Compare franchise continuity against credit and funding stresses; formal survivability excluded.'),
        basis:'SUPPORTED_SCENARIO',severePlausible:true,franchiseProtected:false,noDistressedCapital:false},
      counter:{...note([latest,'fy2025'],'Funding lag, wholesale reliance and provision growth may erode customer continuity if sustained.'),resolved:true},
      proposed:proposal('BQ-RES',3)}
  };
}
function industryInput(window,id) {
  const current=window==='CURRENT';
  const latest=current?'q3':'fy2025';
  const macro=current?'worldBank':'imf';
  const poss=id==='IC-POS';
  const key=id==='IC-IND'?['barriers','competition','demand','disruption','mixed_structure']:
    poss?['participation','commercial','delivery','access','economics','established_capability']:
      ['demand','comparable_trends','normalization','forward_risk','vulnerability','mixed_exposure','cycle_upside','cycle_downside'];
  const findings=id==='IC-IND'?[
    'Bank licensing and prudential capital restrict scaled entry.', 'High system credit demand coexists with funding rivalry.',
    'Independent system data support sustained intermediation demand.', 'Digital delivery broadens access and also raises competitive investment needs.',
    'Structural demand and entry costs coexist with cyclical losses and low aggregate capital relative to peers.'
  ]:poss?[
    'ACB participates at scale in domestic banking.','Loan and deposits have increased in retained comparative statements.',
    'Issuer reports branch and digital services.','Retail and SME access is visible, retention and cross-bank outcomes are less clear.',
    'Cost base and margin sensitivity are issuer-only.','Independent sector benchmarks lack matched ACB segment outcomes.'
  ]:[
    'Independent credit context supports underlying demand.','ACB volumes and credit provision dynamics move in different directions.',
    'Use observed annual operating history and credit costs; exclude market momentum.','Funding repricing and capital costs affect the next part of the cycle.',
    'Property and borrower credit exposure and deposit competition can constrain expansion.','Positive activity and material downside support a mixed cycle profile.',
    'Lending and service activity remain positive.','Higher credit cost and tighter funding constrain economic upside.'
  ];
  const points=poss?null:id==='IC-IND'?2:1;
  const refs=poss?[latest,'annualIR',...(current?['bankPeers']:[])]:[latest,macro];
  if(poss&&current) findings[4]='ACB 5.16%, TCB 4.67% and VIB 5.44% funding-cost proxies bracket ACB, but two peers do not establish population, product mix or independently matched distribution economics.';
  const notes=Object.fromEntries(key.map((k,i)=>[k,note(refs,findings[i])]));
  const pxRef='PX03-ACB-COMPARABILITY-REVIEW';
  const proxy=poss?{assessment:{subcategory:id,sector:'BANK',selectedPoints:2,assessment:band(id,2),
    evidence:rubric(id).topics.map(topic=>({topic,refs:[pxRef,latest]})),disconfirmingEvidence:[]},
    input:{metrics:[],evidence:[{id:pxRef,observation:PUBLIC_PROXY_REVIEW_OBSERVATION,classification:'ESTIMATE',unit:'TEXT',
      value:JSON.stringify({proxy:'PX03',mode:'CONSERVATIVE',economicScope:'CONSOLIDATED_OUTCOMES',
        materialDependency:'UNRESOLVED',counterReview:'Matched independent population and position unavailable.',checks:['DISTRIBUTION']})}]}}:null;
  const families=Object.fromEntries(refs.map(ref=>[ref,{origin:ref===macro||ref==='bankPeers'?'EXTERNAL':'ISSUER',ref}]));
  const ownership=refs.map(ref=>({family:ref,refs:[ref],primary:id,channel:id+': '+decisionNotes[id].assessment,
    secondary:[id],commonDependency:'Vietnamese BANK commercial cycle and sector context',independence:ref===macro?'External published research':ref==='bankPeers'?'Two retained peer observations with limited comparability':'Issuer reporting',
    duplication:'Distinct from already scored financial liquidity, franchise moat, or valuation consequences',
    counterevidence:'Retain normalized upside and comparable scope limitations',admission:'Isolated public research only'}));
  return {id,normalization:'BANK',scope:{issuer:'ACB',industry:'Vietnam domestic commercial banks',segment:'Retail and SME banking and domestic funding',
    product:'Household and SME deposits, loans and transaction services',geography:'Vietnam',customers:'Retail and SME',
    comparators:'Commercial banking system; matched private-sector market shares unavailable',period:current?'9M2026':'FY2025',
    consolidation:'ACB consolidated; regulator/IMF/World Bank sector series use separate scope',
    associates:'Sector comparison does not attribute securities or insurer results to core bank',
    representativeness:'Issuer core franchise and reported national banking context'},evidenceFamilies:families,ownership,
    direct:{proposal:null,evidence:{},knownAdverse:false,gap:id==='IC-IND'?'INDUSTRY_ECONOMICS_DETAIL_UNAVAILABLE':
      poss?'RELATIVE_MARKET_EVIDENCE_UNAVAILABLE':'NORMALIZED_ASYMMETRY_OR_SURVIVABILITY_UNAVAILABLE'},
    profile:{proposal:points===null?null:{points,band:profiles[id][points],rationale:decisionNotes[id].assessment,
      higher:decisionNotes[id].higher,lower:decisionNotes[id].lower},evidence:notes,
      reason:poss?'INDEPENDENT_MATCHED_CAPABILITY_CORROBORATION_ABSENT':'Public banking industry evidence'},
    ...(poss?{proxy,proxyGap:'PX03_NO_QUALIFIED_COMPARABLE_MARKET_SHARE_POPULATION'}:{}),
    counter:[{...note(refs,'Credit and deposit growth ease demand uncertainty but do not eliminate credit-cycle and funding drag.'),
      disposition:'BOUNDED_LIMITATION',effectOnBand:decisionNotes[id].higher}],
    assumptions:['Sector evidence supplies context, not an ACB share estimate.'],
    limitations:[decisionNotes[id].higher]};
}
const heads=wp3.cases['GQ-HIST'];
function incremental(id,historical,current) {
  const bq = id.startsWith('BQ-');
  const methodology=bq?(id==='BQ-EQ'?'bq-eq-evidence-sufficiency-research-v1.0.0':'bq-cash-res-evidence-sufficiency-research-v1.0.0'):
    'wp4-industry-competitive-position-v1.0.0';
  const implementation=id==='BQ-EQ'?'bq-eq-incremental-research-v1.1.0':
    bq?'bq-cash-res-evidence-sufficiency-research-v1.0.0':'ic-route-research-v1.0.0';
  const context=(base,assessment)=>({...base,id:base.id.replace('GQ-HIST',id),methodology,implementation,
    confidence:confidence(id==='BQ-EQ'?7:6),assessment});
  const review={...heads.review,reviewedRefs:[...heads.review.reviewedRefs,'imf','worldBank','bankPeers'],
    continuedApplicability:{refs:['q3','worldBank'],rationale:'Review observed new information independently before allowing a historical carry.',established:false},
    inheritanceRationale:'Do not roll mechanically. Integrate the new dated evidence.',
    limitations:[decisionNotes[id].higher],reassessmentTriggers:[decisionNotes[id].trigger],
    confidence:confidence(6),
    transition:{rationale:'Reassess current public and normalized evidence on same BANK scope.',
      implications:'Preserve historical separate from current eligibility.',refs:['q3','worldBank']},
    changes:heads.review.changes.map(({topic})=>({topic,status:'MATERIAL_BUT_BOUNDED',
      refs:['q3',...(bq?[]:['worldBank'])],impact:{
        activities:'Expansion in retained lending, deposit and transaction operations.',
        profitability:'Operating earnings and gross-interest cash increased with greater provision burden.',
        returns:'Normalized spread and sustainable return remain sensitive to credit, NIM and Ke.',
        capitalStructure:'Accounting equity and separately dated lawful capital inputs have distinct scopes.',
        leverage:'Loan growth outpaced customer deposit growth; wholesale funding is a material sensitivity.',
        segmentMix:'Retail and SME statements are usable; comparability of independent market populations incomplete.',
        consolidation:'Core BANK risk and capital effects separated from affiliate economics.',
        acquisitionsDivestments:'No unsupported incremental return or independent position attributed to subsidiaries.',
        accounting:'Gross interest, accrual and net realization timing retain separate meanings.',
        costOfCapital:'Equity hurdle is an analyst range, with reported capital separately dated.',
        adverseEvents:'Retained credit deterioration and stronger funding competition are counterevidence.'
      }[topic]}))};
  return {sector:'BANK',baseline:context(heads.baseline,historical),reassessment:context(heads.reassessment,current),
    evidence:id==='IC-POS'?{...evidence,'PX03-ACB-COMPARABILITY-REVIEW':{periodEnd:'2025-12-31',publicBy:historicalAt}}:evidence,review,updateRefs:[...heads.updateRefs,...(bq?[]:['worldBank']),...(id==='IC-POS'?['bankPeers']:[])]};
}
const ids=['BQ-EQ','BQ-CASH','BQ-RES','IC-IND','IC-POS','IC-CYCLE'];
const histories=wp1Input('FY2025'),currents=wp1Input('CURRENT');
for(const id of ids.filter(x=>x.startsWith('IC-'))) {
  histories[id]=industryInput('FY2025',id);
  currents[id]=industryInput('CURRENT',id);
}
assert(reviewIndustryOwnership(Object.values(histories).slice(3)));
assert(reviewIndustryOwnership(Object.values(currents).slice(3)));
const bqScorers={'BQ-EQ':scoreEconomicQuality,'BQ-CASH':scoreCashRealization,'BQ-RES':scoreBusinessResilience};
const results=ids.map(id=>{
  const h=histories[id],c=currents[id], packet=incremental(id,h,c);
  const scorer=bqScorers[id]??scoreIndustry;
  const historical=scorer(h,'BANK',ref=>has(ref,historicalAt) || id==='IC-POS'&&ref==='PX03-ACB-COMPARABILITY-REVIEW');
  const current=scorer(c,'BANK',ref=>has(ref,cutoff) || id==='IC-POS'&&ref==='PX03-ACB-COMPARABILITY-REVIEW');
  if(id==='IC-POS') for(const x of [historical,current]) assert(x.routes.PX03.gaps.includes('PX03_EXISTING_CONTRACT_REJECTED'));
  const qualification={eligible:false,reviewReason:'No provisional carry when independent current coverage is materially uncertain.',usableThrough:null};
  const life=id==='BQ-EQ'?scoreIncrementalEconomicQuality(packet):id==='BQ-CASH'?scoreIncrementalCashRealization(packet):
    id==='BQ-RES'?scoreIncrementalBusinessResilience(packet):scoreIncrementalIndustry(packet,qualification);
  const effective=id==='BQ-EQ'?resolveEconomicQualityEffectiveScore(retainLatestValidEconomicQuality(life,packet.baseline,packet.reassessment)):
    life.effectiveScore;
  const analyst={historical:h,current:c,reasoning:decisionNotes[id]};
  const checks=['Historical consistency','Independent corroboration','Economic consistency','Scope and ownership','Conservatism and sensitivity','Counterevidence'];
  const review={analystSha256:digest(analyst),dimensions:checks.map((check,i)=>({id:'RV0'+(i+1),check,
    finding:[decisionNotes[id].assessment,id==='IC-POS'?'No qualifying independent comparison':'Scope-specific sources disclosed',
      decisionNotes[id].lower,'BANK normalization and unique rubric ownership',decisionNotes[id].higher,decisionNotes[id].trigger][i]})),
    revision:0,disposition:current.points===null?'RETAIN_NR':'ACCEPTED_WITH_LIMITATIONS'};
  retain('ACB_'+id+'_PROPOSAL',analyst);
  retain('ACB_'+id+'_REVIEW',review);
  retain('ACB_'+id+'_ASSESSMENT',{proposalSha256:digest(analyst),reviewSha256:digest(review),incremental:packet});
  return {id,historical,current,latestValid:current.points??historical.points,effective:{...effective,id},
    reasoning:decisionNotes[id],methodology:packet.reassessment.methodology,implementation:packet.reassessment.implementation,lifecycle:life};
});
const riskRefs=['parentRPT','annualControls','operations'];
const capitalRefs=['parentCash','parentShares','parentCapital'];
const targetResults=[];
for(const id of ['RG-RISK','CA-DIST']){
  const risk=id==='RG-RISK';
  const windows=['FY2025','CURRENT'].map(w=>{
    const current=w==='CURRENT';
    const freeze=read(closure+'freeze-'+w+'.json');
    const packets=read(closure+'packets-'+w+'.json');
    const known=(source,pointer)=>freeze.facts.some(f=>f.source===source&&f.pointer===pointer);
    const riskPrior=read(prior+'ACB_WP6_RISK_GOVERNANCE_RESULT.json').calculations.find(x=>x.name===w).sensitivity;
    const existing=risk ? evaluateRiskGovernance(freeze,{initial:packets.riskProposal,initialReview:packets.riskReview,
      finalReview:packets.riskReview},riskPrior,digest,known).find(row=>row.id===id) :
      assessCapitalAllocation(freeze,{initial:packets.distProposal,initialReview:packets.distReview,finalReview:packets.distReview},
      digest,known).find(row=>row.id===id);
    assert.deepEqual(existing,old[current?'current':'historical'][risk?'risk':'dist']);
    const refs=risk?(current?[...riskRefs,'approval','q3Parent']:riskRefs):
      (current?[...capitalRefs,'q3Parent','reviewedActions']:capitalRefs);
    const fact=(refs,statement)=>({kind:'FACT',refs,statement});
    const actualPaid=fact(capitalRefs,'Parent cash actually paid and treasury/share movement reconciled through the dated statement population.');
    const unknown=risk?{
      evidence:{kind:'UNKNOWN',refs:[current?'approval':'parentRPT'],
        statement:current?'Executed ACBI gross and net exposure, pricing, fees and tested supervision unavailable.':'Aggregate related balances do not identify terms or pricing controls.'},
      materiality:'COULD_REVERSE',reasoning:'No transaction base or adverse loss to establish a bounded enterprise effect; approval threshold is not a contract value.'
    }:{
      evidence:{kind:'UNKNOWN',refs:current?['reviewedActions','parentCapital']:['parentCapital'],
        statement:'Capital trajectory and treasury coverage remain incomplete for the new period.'},
      materiality:'COULD_REVERSE',reasoning:'Actual paid cash and positive observed capital allow both a disciplined payout path and a challenged retention/expansion path; current turnover and buffers could reverse the band.'
    };
    const reasoning=risk?'Related pricing transfer and operational losses remain distinct. The implemented 24/7 monitoring and supervision cannot bound ACBI pricing or validate loss outcomes.':
      'Parent cash reconciliation is observed. Reported prudential capital and modeled post-distribution sensitivities bracket different economic outcomes without confirming an independently supported current discipline band.';
    const initial={rubric:id,ticker:'ACB',cutoff:freeze.cutoff,sector:'BANK',freeze:freeze.sha256,revision:0,
      points:null,band:null, support:[fact(refs,risk?'Dated aggregate related-party exposure, documented approval processes and separately observed operating controls.':'Cash and stock distributions reconcile to the parent share base.')],
      counterevidence:[fact(refs,risk?'Documented implementation supports mitigation but realized related-party pricing and recovery evidence are absent.':'Actual cash payment and positive standalone CAR counter an automatic poor-discipline band.')],
      uncertainties:[unknown],rationale:reasoning,
      higher:risk?'Measured mitigation and bounded exposure required.':'Qualified current retention economics and treasury coverage required.',
      lower:risk?'Affirmative economic harm or adverse transmission required.':'Affirmative weak distribution/retention decision economics required.',confidence:[2,1,1,1,1],
      ...(risk?{exposedControl:{state:'IMPLEMENTED',evidence:fact(['operations'],'Security monitoring and recovery exercises implemented; effectiveness unverified.')}}
        :{actualDistribution:actualPaid,estimatedCapital:{kind:'ANALYST_ESTIMATE',refs:['parentCapital'],statement:'Stand-alone recognized-retention and RWA sensitivities; reported CAR is separate.'}})};
    const finalReview={proposal:digest(initial),freeze:freeze.sha256,revision:0,disposition:'RETAIN_NR',
      checks:['Dated foundation verified','No qualifying additional source','Observed versus estimated risks and cash separated','No duplicate WP2 consequences',
        'Potential band reversal reviewed','Adjacent bands rejected without affirmative evidence'].map((finding,i)=>({id:'RV0'+(i+1),finding,refs:i===1?[]:refs})),
      blockers:[{code:'RB03',reason:unknown.reasoning}]};
    const route=assessReasonedRiskDistribution({ticker:'ACB',sector:'BANK',cutoff:freeze.cutoff,freeze:freeze.sha256,rubric:id,
      purpose:'ISOLATED_RESEARCH',approvedPredecessor:false,authorizedResearchScope:true},
      existing.routes.B,existing.routes.A,{initial,initialReview:finalReview,finalReview},digest,ref=>freeze.facts.some(f=>f.id===ref));
    if(!risk&&!current) assert.equal(route.selected,existing.routes.A);
    else assert(route.fallback?.gaps.includes('MATERIAL_UNCERTAINTY_COULD_REVERSE'));
    retain('ACB_'+id+'_'+w+'_REASONED_PACKET',{freeze:pin(closure+'freeze-'+w+'.json'),initial,finalReview});
    return {name:w,existing,route,points:route.selected?.points??null};
  });
  const [historical,current]=windows;
  // The existing targeted lifecycle already binds the awaited applicability review.
  const retainedEffective=old.effective[risk?'risk':'dist'];
  assert.equal(retainedEffective.points,null);
  assert.equal(current.points,null);
  const eligibility=risk?resolveRiskEffectiveScore(current.existing,historical.existing):
    resolveCapitalEffective(current.existing,historical.existing);
  assert.deepEqual(eligibility,retainedEffective);
  const effective={...eligibility,id};
  const row={id,methodology:REASONED_RISK_DISTRIBUTION,historical,current,latestValid:current.points??historical.points,effective,
    applicability:risk?'No valid historical score to retain.':'Existing FY2025 Method A 0/1 preserved; changed payout, deployment and prudential position plus band-reversing uncertainty defeat carry.',
    counterevidence:current.route.fallback?.gaps,reassessmentTriggers:risk?['Dated ACBI gross and net exposure, contract pricing and supervision evidence']:
      ['Qualified treasury activity coverage and same-scope distribution, deployment and CAR/RWA decision evidence']};
  targetResults.push(row);
  retain(risk?'ACB_RG_RISK_REASONED_ASSESSMENT_RESULT':'ACB_CA_DIST_REASONED_ASSESSMENT_RESULT',row);
}
const wp1=results.slice(0,3),wp4=results.slice(3);
const consolidated=read(prior+'ACB_CONSOLIDATED_RESEARCH_RESULT.json');
const earlier=[
  ...old.retainedPredecessors.map(r=>({id:r.score.id,score:r.score,source:r.source,metadata:r})),
  ...['WP5_VALUATION','WP6_RISK_GOVERNANCE','WP7_CAPITAL_ALLOCATION'].flatMap(n=>{
    const source=pin(prior+'ACB_'+n+'_RESULT.json');
    return read(source.path).rows.filter(r=>old.retainedEight.some(kept=>kept.id===r.id))
      .map(r=>({id:r.id,score:r.effective,source,metadata:r}));
  })
];
assert.equal(earlier.length,15);
for (const item of earlier) {
  const previous=old.retainedEight.find(row=>row.id===item.id);
  if(previous) assert.deepEqual([item.score.points,item.score.validity],[previous.effective,previous.validity]);
}
assert.equal(consolidated.officialTotal,null);
const ledger=RUBRICS.map(def=>{
  const prior=earlier.find(x=>x.id===def.id);
  const newRow=[...results,...targetResults].find(x=>x.id===def.id);
  assert(!!prior!==!!newRow,def.id);
  const score=prior?.score??newRow.effective;
  const original=prior?.metadata;
  const approvedHistory=def.id==='BQ-MOAT'?accepted[0].historicalBaseline.points:
    (accepted[1].rubrics[def.id]?.historicalFY2025??accepted[2].rubrics[def.id]?.historicalFY2025)?.points;
  const historicalPoints=newRow?newRow.historical.points:original?.historical?.points??approvedHistory??null;
  const directCurrentPoints=newRow?newRow.current.points:original?.current?.points??score.currentReassessmentPoints??
    (score.validity==='CONFIRMED_CURRENT'?score.points:null);
  const route=(def.id==='BQ-MOAT'?'Approved historical carry':def.id==='CA-DIL'||def.id==='CA-REINV'?'REJ v1':null)??
    score.routeQualification?.assessmentMethod??score.routeQualification?.route??original?.selectedRoute??
    score.route??(newRow?.current.route && typeof newRow.current.route==='string'?newRow.current.route:null);
  return {id:def.id,maximum:def.max,historicalPoints,directCurrentPoints,route:score.points===null?null:route,
    confidence:score.confidence?.total??(typeof score.confidence==='number'?score.confidence:null)??newRow?.current.route?.fallback?.confidence?.total??null,
    latestValidPoints:newRow?newRow.latestValid:score.latestValidPoints??score.points,
    score,prior:prior??null,assessment:newRow??null};
});
assert.equal(ledger.length,23);
const aggregate=rows=>Object.fromEntries(['CONFIRMED_CURRENT','PROVISIONAL','N/R'].map(status=>{
  const items=rows.filter(x=>x.score.validity===status);
  return [status,{count:items.length,points:status==='N/R'?null:items.reduce((sum,x)=>sum+x.score.points,0),
    weight:items.reduce((sum,x)=>sum+x.maximum,0)}];
}));
const byPackage={WP1:['BQ'],WP2:['FH'],WP3:['GQ'],WP4:['IC'],WP5:['VAL'],WP6:['RG'],WP7:['CA']};
const subtotals=Object.fromEntries(Object.entries(byPackage).map(([key,prefix])=>[key,aggregate(ledger.filter(x=>prefix.includes(x.id.split('-')[0])))]));
const totals=aggregate(ledger);
assert.equal(Object.values(totals).reduce((sum,x)=>sum+x.count,0),23);
assert.equal(Object.values(totals).reduce((sum,x)=>sum+x.weight,0),100);
const effectiveCount=totals.CONFIRMED_CURRENT.count+totals.PROVISIONAL.count;
const assessedPoints=totals.CONFIRMED_CURRENT.points+totals.PROVISIONAL.points;
const assessedWeight=totals.CONFIRMED_CURRENT.weight+totals.PROVISIONAL.weight;
const summary={completed:23,effectiveCount,assessedPoints,assessedWeight,fullResearchScore:effectiveCount===23?assessedPoints:null,
  formalCompanyAssessmentTotal:null,totals,subtotals};
retain('ACB_WP1_BUSINESS_QUALITY_RESULT',{scope:'ISOLATED_RESEARCH',retainedMoat:earlier.find(x=>x.id==='BQ-MOAT'),calculations:calc,
  rows:wp1,subtotal:subtotals.WP1});
retain('ACB_WP4_INDUSTRY_COMPETITIVE_POSITION_RESULT',{scope:'ISOLATED_RESEARCH',external,rows:wp4,subtotal:subtotals.WP4});
retain('ACB_FINAL_23_RUBRIC_RESEARCH_RESULT',{ticker:'ACB',sector:'BANK',cutoff,researchStatus:'CANDIDATE_PENDING_OWNER_ACCEPTANCE',
  summary,ledger,evidenceManifestSha256:digest(sourceManifest),m1:'PENDING',investmentActionability:'BLOCKED',
  formalLiquidityAdequacy:'NOT_ASSESSED',formalStressSurvivability:'NOT_ASSESSED',formalResidualRisk:'NOT_RATED',
  rankingAuthorized:false,publicationAuthorized:false});
console.log(JSON.stringify({summary,rows:ledger.map(x=>[x.id,x.score.points,x.score.validity])}));
