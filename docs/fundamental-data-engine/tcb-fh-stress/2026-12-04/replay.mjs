import assert from 'node:assert/strict';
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
const {scoreAnalystRisk}=await load('fh-analyst-risk');
const {timedLiquidity}=await load('fh-research');
const ledgerPath='docs/fundamental-data-engine/dfr-05/p2-6-tcb-78d7069d/evidence-ledger.json';
const reportPath='outputs/vn30-rollout/acceptance/tcb-2026-11-30/TCB_PRIORITY_FIVE_ACB_METHOD_REUSE_REPORT.md';
const annualPath='outputs/vn30-rollout/acceptance/tcb-2026-11-30/TCB_FY2025_BQ_EQ_ANNUAL_BASELINE.md';
const methodPath='docs/03 SCORING/WP2_FINANCIAL_HEALTH_ANALYST_RISK_v1.2.json';
const facts=Object.values(JSON.parse(readFileSync(ledgerPath)).financials);
const evidenceRefs=new Set();
function fact(name, scale=1e9) {
 const id=`TCB:P26:${name}:2025`;
 const row=facts.find(row=>row.id===id);
 assert(row && row.periodEnd==='2025-12-31' && row.value!==null,id);
 evidenceRefs.add(id);
 return Number(row.value)/scale;
}
const capital=fact('REGULATORY_CAPITAL'), rwa=fact('TOTAL_RWA'), tier1=fact('TIER1');
const reportedCAR=fact('REPORTED_CAR',1), floor=fact('REPORTED_MIN_CAR',1);
const firstGap=-fact('LIQ_GAP_LT1M'), nextGap=-fact('LIQ_GAP_1_3M');
const coreLoans=fact('BANK_CORE_LOANS'), realEstate=fact('REAL_ESTATE_BUSINESS_LOANS');
const pbt=32538.066;
const observed={capital,rwa,tier1,reportedCAR,floor,firstGap,nextGap,coreLoans,realEstate,pbt,
 realEstateShare:realEstate/coreLoans,coreCreditCharge:fact('CUSTOMER_PROVISION_FLOW'),
 coreCreditCost:fact('CUSTOMER_CREDIT_COST_REPORTED',1),npl:fact('NPL_BANK_CORE_RATIO',1),
 coverage:fact('NPL_COVERAGE_BANK_CORE',1),customerDeposits:fact('CUSTOMER_DEPOSITS'),
 demandShare:fact('DEMAND_DEPOSIT_SHARE',1),depositInterest:fact('DEPOSIT_INTEREST_EXPENSE')};
const gap= -timedLiquidity([{id:'short-net-need',month:1,amount:firstGap},
 {id:'following-net-need',month:3,amount:nextGap}],[]).at(-1).surplus;
// Reuse the ACB combined cost/capital bridge. Net maturity gap is never a loss.
function stress({credit,annualPremium,rwaGrowth,netGap=gap,days=90,startCapital=capital,startRwa=rwa}) {
 const fundingCost=Math.max(0,netGap)*annualPremium*days/365;
 const stressedRwa=startRwa*(1+rwaGrowth);
 const shock=credit+fundingCost;
 return {credit,annualPremium,rwaGrowth,netGap,days,fundingCost,shock,stressedRwa,
  stressedCAR:(startCapital-shock)/stressedRwa,
  stressedTier1:startCapital===capital?(tier1-shock)/stressedRwa:null,
  headroomAtFYReportedFloor:startCapital-shock-stressedRwa*floor,
  unverifiedMitigationCredit:0};
}
const scenarios={
 historicalCreditSensitivity:stress({credit:1652.376,annualPremium:.0046,rwaGrowth:.042}),
 severeConcentrationSensitivity:stress({credit:realEstate*.05,annualPremium:.04,rwaGrowth:.153}),
 currentThreeMonthSensitivity:stress({credit:1652.376,annualPremium:.04,rwaGrowth:.153,
  netGap:13763.569,startCapital:199077.9,startRwa:1327186}),
};
assert(scenarios.severeConcentrationSensitivity.stressedCAR>floor);
assert(gap>66000 && scenarios.severeConcentrationSensitivity.shock/pbt>.3);
const references=[ledgerPath,annualPath,reportPath,methodPath];
const note=(rationale,refs=references)=>({rationale,refs});
const band='MATERIAL_STRESS_VULNERABILITY';
const counter='The behavioral maturity gap is not a cash run forecast. Regulatory buffers and earnings are meaningful; available funding, standalone capital and CET1 are unqualified.';
const assessment={
 full:{id:'FH-STRESS',method:'BANK',topics:{
    scenario:note('Bounded annual credit concentration and liquidity cases.'),
    capital_response:note('Reported consolidated capital and RWA permit a static sensitivity.')},
    materialFunding:true,covenant:'UNRESOLVED',timedCoverageEstablished:false,
    capitalConclusionEstablished:false,maximumSupported:false,exceptionalJustification:'',
    counter:{...note(counter),resolved:true},proposed:null},
 fullDisposition:'INSUFFICIENT_DETAIL',
 basic:{topics:{
   severeScenario:note('Large documented real-estate concentration and 90-day net gap motivate bounded joint sensitivity.'),
   earningsAndInterest:note('FY2025 PBT scale and conditional time-matched repricing cost.'),
   cashAndCapex:note('Gross behavioral bank maturity notes; use reported net gap without extra cash credit.'),
   bufferAndMaturity:note('Separate one-month and three-month gaps with reported regulatory capital.'),
   fundingAndCapital:note('Stressed regulatory capital after losses and conditional premium. No unverified rescue.')},
  cashBasis:'BOOK_PROXY_REVIEWED',restrictedCashExcluded:true,unsupportedFundingExcluded:true,
  obligationsPreserved:true,materialAdverseEvidenceUnresolved:false,conclusion:'UNRESOLVED',
  demonstratedIndependentOfUnsupportedAssumptions:false,counter:{...note(counter),resolved:true},proposed:null},
 analyst:{proposed:{band,points:2},conclusion:band,
  economicRationale:'Observed multi-bucket funding need and concentrated credit leave meaningful vulnerability in a documented simultaneous sensitivity, even with material group capital remaining.',
  higherBand:'No independently supported source covers the material modeled funding needs under stress. Group CAR alone cannot demonstrate manageable pressure.',
  lowerBand:'Meaningful reported group regulatory capital, provision reserves and earnings, and modeled CAR above the FY reported floor, do not support severe fragility or failure.',
  findings:{
    materialPressure:{...note('FY2025 reported cumulative three-month behavioral gap is 66,040.081 billion VND. No incremental liquidity credited.'),basis:'QUALIFIED_EVIDENCE'},
    economicVulnerability:{...note('28.60% core loan concentration combines with the audited funding gap and sensitivity to losses and funding pressure.'),basis:'QUALIFIED_EVIDENCE'}},
  counterevidence:[{...note(counter),disposition:'BOUNDED_LIMITATION',effectOnBand:'Supports material vulnerability while limiting upper bands and avoiding formal distress or survivability claims.'}],
  assumptions:['Historic provision uplift and separate 5% loss on real estate exposure are alternative sensitivities.','Funding premium is conditional on replacement funding. RWA shocks of 4.2% and 15.3% reuse TCB sensitivity scales, not FY2025 facts.'],
  limitations:['Maturity ladder contains behavioral assumptions and reported resources include restricted balances; no separate restricted balances are credited.','No tax benefit, newly retained earnings, fresh funding or reserve reuse credited.']},
};
const result=scoreAnalystRisk(assessment,'BANK',ref=>references.includes(ref));
assert.equal(result.points,2);
assert.equal(result.assessmentMethod,'A_ANALYST_RISK');
assert.equal(result.routes.B.points,null);
const pin=path=>({path,sha256:createHash('sha256').update(readFileSync(path)).digest('hex')});
console.log(JSON.stringify({ticker:'TCB',financialPeriod:'FY2025',purpose:'RETROSPECTIVE_RESEARCH',sources:references.map(pin),
 observed,observedLedgerIds:[...evidenceRefs],scenarios,assessment,result,
 incremental:{scope:'2026 Q3 material-change review only',directPoints:null,automaticCarry:false,
 reason:'Three-month positive base flips negative under the retained 10% haircut; verify adverse funding response and representative current exposure before direct assessment.'},
 formalStressSurvivability:'NOT_ASSESSED',publicationAuthorized:false},null,2));
