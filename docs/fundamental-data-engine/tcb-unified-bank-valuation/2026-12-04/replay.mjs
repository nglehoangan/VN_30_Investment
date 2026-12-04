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
const out='outputs/vn30-rollout/acceptance/tcb-2026-11-30/';
const wp1=docs+'tcb-fy2025-bq-eq/2026-12-03/';
const annual=docs+'tcb-fh-stress/2026-12-04/';
const hash=bytes=>createHash('sha256').update(bytes).digest('hex');
const canonical=value=>Array.isArray(value)?value.map(canonical):value && typeof value==='object'
  ?Object.fromEntries(Object.keys(value).sort().map(key=>[key,canonical(value[key])])):value;
const digest=value=>hash(JSON.stringify(canonical(value)));
const sources={};
function read(id,path,date) {
  const bytes=readFileSync(path);
  sources[id]={path,date,sha256:hash(bytes)};
  return JSON.parse(bytes);
}
const receiptPath=annual+'TCB_FY2025_ANNUAL_RESEARCH_ACCEPTANCE_RECEIPT.json';
const receipt=read('annualAcceptance',receiptPath);
assert.equal(sources.annualAcceptance.sha256,'7db4bd03f43ea52b94b439e17bcc31f86adf0fd05bb048ee0e24d43a339d5f4d');
assert.deepEqual([receipt.ticker,receipt.period,receipt.status,receipt.purpose,receipt.officialMutationAuthorized],
  ['TCB','FY2025','APPROVED_RESEARCH_BASELINE','RETROSPECTIVE_RESEARCH',false]);
assert.deepEqual(receipt.acceptances.map(({rubric,points})=>[rubric,points]),[['BQ-EQ',3],['FH-STRESS',2]]);
const approvals=receipt.acceptances.map(entry=>{
  const raw=readFileSync(entry.proposal.path);
  const {payload,payloadHash,proposedOwnerStatement}=JSON.parse(raw);
  assert.equal(hash(raw),entry.proposal.sha256);
  assert.equal(digest(payload),payloadHash);
  assert.equal(payloadHash,entry.proposal.payloadHash);
  assert.equal(proposedOwnerStatement,entry.ownerStatement);
  assert.deepEqual([payload.ticker,payload.rubric,payload.points,payload.purpose],
    ['TCB',entry.rubric,entry.points,'RETROSPECTIVE_RESEARCH_ONLY']);
  for (const ref of [payload.scope,...payload.references]) assert.equal(hash(readFileSync(ref.path)),ref.sha256);
  return {...entry,status:receipt.status};
});
const cutoff='2026-11-30';
const {financials}=read('fy',docs+'dfr-05/p2-6-tcb-78d7069d/evidence-ledger.json','2025-12-31');
const normalization=read('roe',wp1+'TCB_FY2025_EXECUTED_RESULT.json','2025-12-31').roe;
const returns=read('ke',wp1+'TCB_FY2025_RETURNS_RESOLUTION.json','2025-12-31');
const researchKe=Number(returns.input.cost.low)/100;
assert.equal(researchKe,.11164538);
const {scenarios:settings}=read('sandbox',docs+'dfr-05/tcb-sandbox-v1-cf987271/scenario-inputs.json','2025-12-31');
read('stress',annual+'TCB_FY2025_FH_STRESS_RESULT.json','2025-12-31');
const admission=read('dataset',out+'bank-dataset-admission/TCB_BANK_ADMISSION_AND_READBACK.json',cutoff);
assert.equal(admission.status,'ADMITTED_AND_READ_BACK');
const share=read('shares',admission.manifest.share.path,cutoff);
assert.equal(sources.shares.sha256,admission.manifest.share.sha256);
const marketReceipt=read('close',out+'trusted-host-admission/TCB_CAFEF_V2_ADMISSION_RECEIPT.json',cutoff);
const {observation,link,market:marketBinding}=marketReceipt.independentReadback;
assert.equal(link.marketId,admission.manifest.market.id);
assert.equal(admission.manifest.grantsScoring,false);
assert.equal(admission.manifest.historicalPitGranted,false);
assert.equal(link.revoked,false);
assert.equal(observation.source.hash,admission.manifest.market.rawHash);
assert.equal(observation.securityId,admission.manifest.identity.securityId);
assert.deepEqual([observation.ticker,observation.exchange,observation.tradingDate,observation.field,
  observation.adjustment,observation.unit],['TCB','HOSE',cutoff,'CLOSE','RAW','VND_PER_SHARE']);
assert(observation.pointer.endsWith('/GiaDongCua'));
const matrix=read('q3',out+'c3-final-bounded-remediation/TCB_C3_FINAL_EVIDENCE_AND_DISPOSITION_MATRIX.json',cutoff);
const priorityPath=out+'TCB_PRIORITY_FIVE_ACB_METHOD_REUSE_REPORT.md';
const priority=readFileSync(priorityPath,'utf8');
sources.incremental={path:priorityPath,date:cutoff,sha256:hash(priority)};
assert(priority.includes('187,086.971bn') && priority.includes('1,327,186bn'));
const val=(key,year=2025)=>Number(financials[key+':'+year].value)/1e9;
const fy={startEquity:val('PARENT_EQUITY'),startLoans:val('GROUP_GROSS_LOANS'),startDeposits:val('CUSTOMER_DEPOSITS'),
  startRwa:val('TOTAL_RWA'),startRegCapital:val('REGULATORY_CAPITAL'),shares:matrix.calculations.shares.old,capitalAsOf:'2025-12-31'};
const current={startEquity:Number(matrix.calculations.shareEconomics.q3ParentBookVnd)/1e9,startLoans:868473.392,startDeposits:661390.195,startRwa:1327186,
  startRegCapital:1327186*.15,shares:Number(share.value),capitalAsOf:'2026-09-30'};
assert.equal(current.shares,matrix.calculations.shares.result);
const price=Number(observation.value);
const modelPath=docs+'acb-wp5-wp6-wp7/2026-11-30/ACB_RESEARCH_REPLAY.mjs';
const source=readFileSync(modelPath,'utf8');
sources.model={path:modelPath,sha256:hash(source)};
const modelCode=source.slice(source.indexOf('function model('),source.indexOf('function cashFlowIrr('))
  .replace(/const settings = \[[\s\S]*?\n  \];/,'const settings = caseSettings;')
  .replace('const internalBuffer = .105;','const internalBuffer = capital.buffer;')
  .replaceAll('.5 *','capital.recognition *').replace('/ .5','/ capital.recognition');
assert(modelCode.includes('const settings = caseSettings;') && !modelCode.includes(' / .5'));
const cashFlowIrr=runInNewContext('('+source.slice(source.indexOf('function cashFlowIrr('),source.indexOf('const valRuns ='))+')');
const {shareholderIrr,returnBand,marginOfSafety}=await load('valuation-research');
const {evaluateAnalystValuation}=await load('valuation-research-v20');
const {RUBRICS}=await jiti.import(resolve('src/domain/scoring/methodology.ts'));
function cases(anchors, centralKe, centralTerminalRoe) {
  return settings.map((scenario,index)=>{
    const x=Object.fromEntries(Object.entries(scenario.inputs).map(([k,v])=>[k,Number(v.value)]));
    const caseSettings=[{name:scenario.name,ke:index===1 && centralKe ? centralKe:x.ke,g:x.terminalGrowth,terminalRoe:index===1 && centralTerminalRoe ? centralTerminalRoe:x.terminalRoe}];
    const capital={buffer:x.regulatoryTarget+x.managementBuffer,recognition:x.eligibleRetentionFraction};
    const input={forecastConstants:{taxRate:x.taxRate,commonEarningsAdjustment:1-x.commonIncidence},
      forecastAssumptions:[{loanGrowth:x.rwaGrowth,depositGrowth:x.rwaGrowth,loanShareOfEarningAssets:1,
        nim:.035,nonInterestShareOfNII:4210/11700,cir:.319,creditCost:x.forwardCreditCost,
        payout:x.payout,rwaGrowth:x.rwaGrowth}]};
    const [result]=runInNewContext('('+modelCode+')',{input,assert,caseSettings,capital})({anchors});
    return {...result,capital,constants:input.forecastConstants, ...{
      zeroCashIrr:shareholderIrr(price,result.projection),
      modeledCashIrr:cashFlowIrr(price,result.cashWithDistributions,result.terminalShareProceeds),
      mos:marginOfSafety(price,result.intrinsic)}};
  });
}
const annualSandbox=read('annualSandbox',docs+'dfr-05/tcb-sandbox-v1-cf987271/scenario-outputs.json','2025-12-31').scenarios;
const retained=read('retainedValuation',out+'TCB_PRIORITY_FIVE_CALCULATION_OUTPUTS.json',cutoff);
const priorAssessment=cases(current);
for (const [i,scenario] of priorAssessment.entries()) {
  const prior=retained.tcb.cases[i].model;
  assert.equal(scenario.intrinsic,prior.intrinsic);
  assert.equal(JSON.stringify(scenario.years),JSON.stringify(prior.years));
}
const assessment=cases(current,researchKe);
const keSensitivity=priorAssessment[1];
const grossYieldSensitivity=cases(current,(4.11+1.1826*8.13)/100)[1];
assert.equal(Number((4.11-2.56+1.1826*8.13).toFixed(6)),returns.input.cost.low);
assert.equal(JSON.stringify(assessment[1].years.map(({residual,...row})=>row)),
  JSON.stringify(keSensitivity.years.map(({residual,...row})=>row)));
const [bear,base,bull]=assessment;
const noTerminalRecovery=cases(current,base.ke,base.years.at(-1).roe)[1];
const ids=['VAL-PRIMARY','VAL-RET','VAL-MOS'];
const market={ticker:'TCB',exchange:'HOSE',date:cutoff,price,shares:current.shares,
  evidence:'RETAINED_RAW_CLOSE',rawField:'GiaDongCua',verifiedPrice:true,verifiedShares:true,
  shareBasis:'Post-October ordinary shares; pro-rata bonus reconciled'};
const confidence={dimensions:[2,1,1,1,1],rationale:'Audited annual anchors and exact price/share binding; forecast, capital recognition and terminal sensitivity remain material.'};
const range=values=>[Math.min(...values),Math.max(...values)];
const specs={
  cash_basis:[range(assessment.map(c=>c.years[0].earnings)),'VND bn','Q3 operating bridge and forecast credit charges',['roe','incremental','sandbox']],
  discount_rate:[range(assessment.map(c=>c.ke)),'ratio','Central 11.164538% rating-adjusted nominal VND CAPM carried from the accepted annual research; scenario extremes retain sandbox discount sensitivities',['ke','sandbox','stress']],
  terminal_growth:[range(assessment.map(c=>c.g)),'ratio','Retained terminal growth and clean-surplus retention g/ROE',['sandbox','stress']],
  normalized_eps:[range(assessment.map(c=>c.projection.eps)),'VND/share','Year-one modeled operating earnings on the current denominator',['incremental','shares','roe']],
  growth:[range(assessment.map(c=>c.projection.growth)),'ratio','Five-year path implied by year-one and terminal-year forecast EPS',['incremental','sandbox','stress']],
  dilution:[0,'ratio','No incremental dilution credited to base; post-cutoff ESOP sizing retained as sensitivity',['shares','q3']],
  exit_pe:[range(assessment.map(c=>c.projection.exitMultiple)),'multiple','Terminal residual-income proceeds divided by terminal EPS',['sandbox','roe','incremental']],
};
const estimates=Object.entries(specs).map(([id,[value,unit,rationale,refs]])=>({
  id,value,unit,rationale,refs,models:ids,rubrics:ids,cutoff,period:'FY2025 audited / 2026Q3 incremental',
  classification:'ANALYST_ESTIMATE',fresh:true,scope:'TCB consolidated common owners; retrospective November research',
  derivation:rationale,materiality:'Affects book growth, terminal value or investor entitlement through the relevant model term.',
  downside:'Retained lower profitability, higher credit cost and tighter capital buffer in the conservative path.',
  sensitivity:'Bear/base/bull plus the original 13% sandbox and gross-yield CAPM sensitivities.',
  counterevidence:'FY severe capital sensitivity and Q3 three-month funding haircut constrain confidence.',
  limitations:'Capital recognition, terminal economics and forecast distributions are analyst assumptions.',
  commonDependency:id,alternatives:'Retained scenario ranges, 13% illustrative discount and 13.724538% gross-yield CAPM sensitivity.',
  historicalAnchor:'Audited FY2025 common equity and earnings, with separately identified Q3 incremental observations.',
  externalAnchor:null
}));
const ratio=base.intrinsic/price;
const points={'VAL-PRIMARY':ratio<.7?1:ratio<.85?2:ratio<.95?3:ratio<=1.08?4:5,
  'VAL-RET':returnBand(base.zeroCashIrr).min,'VAL-MOS':0};
const rationale={
  'VAL-PRIMARY':'Central residual income is close to the exact entry price. Terminal ROE recovery and the weak conservative case limit the fair-value band.',
  'VAL-RET':'Uses the five-year end-book terminal proceeds with zero cash credit. Modeled-cash and no-rerating results are sensitivities.',
  'VAL-MOS':'Conservative residual income is below entry price; severe capital vulnerability, higher credit costs and lower terminal profitability can impair value.'
};
const refs=['fy','roe','incremental','stress','sandbox','shares','close','ke'];
const models=Object.fromEntries(ids.map(id=>[id,{
  id,rubric:id,route:'A',cutoff,method:'RESIDUAL_INCOME',qualifiedScope:true,dependencies:Object.keys(specs),
  valueRange:assessment.map(c=>c.intrinsic),conservativeValue:bear.intrinsic,impairmentReviewed:true,
  scenarios:{downside:bear.projection,base:base.projection,upside:bull.projection},dividendCredit:'ZERO_CREDIT',
  crossCheck:{rubric:id,model:id,status:'RESOLVED',refs,
    reason:'Opening-book justified P/B uses the same terminal drivers as RIM; cash-flow IRR, normalized earnings, and the historical-return anchor bound interpretation.',
    commonAssumptions:['Ke','terminal ROE','terminal growth']},
  counterevidence:{disposition:'BOUNDED_LIMITATION',rationale:rationale[id],refs:['stress','incremental','roe','ke']},
  proposal:{points:points[id],band:RUBRICS.find(r=>r.id===id).bands.find(b=>points[id]>=b.min&&points[id]<=b.max).label,
    rationale:rationale[id],higher:'Higher bands lack downside support; the return rubric uses zero credited distributions.',
    lower:'The central result and retained evidence support this conservative placement within the applicable rubric.',
    basisPrice:price,basisShares:current.shares,strongerEvidence:false}
}]));
for (const name of ['valuation-research','valuation-research-v11','valuation-research-v12','valuation-research-v20']) {
  const path='src/domain/current-scoring/'+name+'.ts';
  sources[name]={path,sha256:hash(readFileSync(path))};
}
const freeze=digest(sources);
const initial={freeze,revision:0,cutoff,ticker:'TCB',terminal:'2031-11-30',market,confidence,estimates,models,
  returnBasis:{shareBasis:market.shareBasis,proRataNeutral:true,noDoubleDilution:true,
    terminalExtension:'Year-five common book multiplied by terminal justified P/B under stable ROE, retention and Ke.',
    cashTiming:'Year-end cash is modeled in clean surplus; zero cash is credited to scored IRR.',refs:['shares','close','sandbox']}};
const dimensions=[
  ['RV01','Compare modeled common earnings against FY normalization','Central operating path is below FY earnings after Q3 margin and credit assumptions.','Risk of overpaying for temporary recovery.',['roe','incremental'],'SUPPORTED'],
  ['RV02','Seek alternative analytical check','Justified P/B and alternate discount sensitivities available; exact independent forecast optional.','Terminal value remains sensitive.',[],'OPTIONAL_ABSENT'],
  ['RV03','Challenge operating drivers','Flat Q3 NIM and projected loan/RWA growth; bear growth throttles when capital binds.','Funding and credit costs could put pressure on earnings.',['incremental','sandbox'],'LIMITATION'],
  ['RV04','Verify residual income and investor entitlement','Common book, regulatory capital and share action modeled separately; Ke exceeds g.','Pre-bonus shares would overstate per-share economics.',['fy','shares','close','sandbox'],'SUPPORTED'],
  ['RV05','Review capital and liquidity downside','FY severe CAR and Q3 funding haircut inform the downside; no assumed refinancing benefit.','Headroom sensitivity can constrain growth and payouts.',['stress','incremental'],'LIMITATION'],
  ['RV06','Review conditions that could change the band','The 13% sandbox discount has no qualified market calibration. Research CAPM replaces it centrally while operating assumptions are preserved.','Central valuation is rate sensitive; conservative value and impairment control margin of safety.',['ke','sandbox','incremental'],'LIMITATION'],
].map(([id,challenge,effect,materiality,refs,verdict])=>({id,challenge,effect,materiality,refs,verdict}));
const review={freeze,proposal:digest(initial),revision:0,assessments:Object.fromEntries(ids.map(id=>[id,{
  disposition:'ACCEPTED_WITH_LIMITATIONS',dimensions,limits:rationale[id],dependencies:models[id].dependencies,blockers:[]
}]))};
const packet={freeze,initial,initialReview:review,finalReview:review};
const baseline={ticker:'TCB',sector:'BANK',exchange:'HOSE',cutoff,market,confidence,
  assumptions:[],routes:{A:{},B:{}},modelFresh:true,financialChange:false,corporateAction:false};
const validation=evaluateAnalystValuation(baseline,packet,digest,(ref,date)=>!!sources[ref]?.date&&sources[ref].date<=date);
assert.deepEqual(validation.map(row=>[row.id,row.points,row.routeQualification.route,row.routes.A.gaps]),
  [['VAL-PRIMARY',4,'A',[]],['VAL-RET',0,'A',[]],['VAL-MOS',0,'A',[]]]);
const noRerating=validation.find(x=>x.id==='VAL-RET').routes.A.noRerating;
console.log(JSON.stringify({scope:'RETROSPECTIVE_RESEARCH',status:'RESEARCH_CLOSED',cutoff,approvals,sources,market,marketBinding,
  annual:{anchors:fy,auditedCommonEarningsBillion:val('COMMON_EPS_NUMERATOR'),openingCommonBookBillion:val('PARENT_EQUITY',2024),
    normalization,researchKe,sandboxReference:sources.annualSandbox,sandboxScenarios:annualSandbox.map(row=>({scenario:row.scenario,normalizedEarningsVnd:row.hypotheticalCommonEarnings,
      valuePerHistoricalShare:row.hypotheticalPerShareModelValue,validationStatus:row.validationStatus}))},
  current,assessment,keSensitivity,grossYieldSensitivity,noTerminalRecovery,noRerating,packet,validation,officialMutationAuthorized:false},null,2));
