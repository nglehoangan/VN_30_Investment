import assert from 'node:assert/strict';
import {readFileSync,realpathSync,writeFileSync} from 'node:fs';
import {createHash} from 'node:crypto';
import {createRequire} from 'node:module';
import {resolve} from 'node:path';
import {pathToFileURL} from 'node:url';
const prefix='docs/fundamental-data-engine/acb-wp3-growth-quality/2026-11-30/ACB_WP3_GROWTH_QUALITY_';
const read=p=>JSON.parse(readFileSync(p));
const pin=p=>({path:p,sha256:createHash('sha256').update(readFileSync(p)).digest('hex')});
const check=p=>assert.equal(pin(p.path).sha256,p.sha256,p.path);
const input=read(prefix+'INPUT.json');
assert.deepEqual([input.ticker,input.identity.request.ticker,input.identity.request.sector,input.cutoff],['ACB','ACB','BANK','2026-11-30']);
check(input.evidence);
const reg=read(input.evidence.path);
for(const p of [reg.policy,...reg.protected,...reg.fptReferences,...reg.diagnostics,...reg.supportingPins,...Object.values(reg.evidence)])check(p);
const policy=read(reg.policy.path);
assert.equal(policy.status,'APPROVED_BASELINE');
for(const p of reg.protected){
 const approved=read(p.path);
 for(const q of [approved.input,approved.approvedResult,...(approved.executables??[])]) if(q)check(q);
}
const vr=createRequire(realpathSync(resolve('node_modules/vitest/package.json')));
const vite=createRequire(vr.resolve('vite/package.json'));
const {createJiti}=await import(pathToFileURL(vite.resolve('jiti')).href);
const jiti=createJiti(import.meta.url,{alias:{'@':resolve('src')},fsCache:false});
const root='src/domain/current-scoring/';
const {scoreGrowth,scoreIncrementalGrowth,pairedGrowth,incrementalReturn,GQ_METHODOLOGY,GQ_EXECUTABLE}=await jiti.import(resolve(root+'gq-research.ts'));
const {evaluatePublicProxy}=await jiti.import(resolve(root+'public-proxy-review.ts'));
const {RUBRICS}=await jiti.import(resolve('src/domain/scoring/methodology.ts'));
assert.equal(policy.methodology,GQ_METHODOLOGY);
assert.equal(policy.implementation,GQ_EXECUTABLE);
const evidence=Object.fromEntries(Object.entries(reg.evidence).map(([k,{periodEnd,publicBy,kind}])=>[k,{periodEnd,publicBy,...(kind?{kind}:{})}]));
const usable=(id,at)=>!!evidence[id]&&evidence[id].periodEnd<=evidence[id].publicBy&&evidence[id].publicBy<=at;
const execute=()=>Object.fromEntries(Object.entries(input.cases).map(([id,packet])=>{
 const direct=row=>scoreGrowth(row.assessment,'BANK',ref=>usable(ref,row.economicCutoff));
 const px02=row=>{
  const proxy=row.assessment.proxy;
  if(!proxy)return null;
  const declaration=proxy.input.evidence[0].id;
  return evaluatePublicProxy(proxy.assessment,proxy.input,ref=>ref===declaration||usable(ref,row.economicCutoff));
 };
 return [id,{historicalDirect:direct(packet.baseline),currentDirect:direct(packet.reassessment),
  px02Attempt:{historical:px02(packet.baseline),current:px02(packet.reassessment)},
  lifecycle:scoreIncrementalGrowth({...packet,evidence},input.historicalEligibility)}];
}));
const rows=execute();assert.deepEqual(rows,execute());
assert.deepEqual(Object.values(rows).map(x=>x.lifecycle.effectiveScore.validity),['CONFIRMED_CURRENT','CONFIRMED_CURRENT','PROVISIONAL']);
assert.deepEqual(Object.values(rows).map(x=>x.lifecycle.effectiveScore.points),[2,2,2]);
assert.equal(rows['GQ-INC'].currentDirect.points,null);
assert.equal(rows['GQ-INC'].px02Attempt.historical.eligible,false);
assert.equal(rows['GQ-INC'].px02Attempt.current.eligible,false);

const series=input.historicalSeries;
const derived=series.map((x,i)=>({...x,nonInterestIncome:x.ppop+x.opex-x.nii,
 creditCost:i?x.provision/((series[i-1].grossLoans+x.grossLoans)/2):null,
 reportedBVPS:x.endingEquity*1e9/x.shares,
 normalizedCommonEarningsApprox:x.normalizedEarningsPerFixedShare65bp*5.804421957}));
const annualEPS=pairedGrowth(input.annualEPSPairs);
const interimEPS=pairedGrowth([input.interimEPSPair]);
const windows=[[0,2],[1,3],[0,3],[2,3]].map(([a,b])=>{
 const start=derived[a],end=derived[b];
 const deltaEquity=end.endingEquity-start.endingEquity;
 const deltaReported=end.epsNumerator-start.epsNumerator;
 const deltaNormalized=end.normalizedCommonEarningsApprox-start.normalizedCommonEarningsApprox;
 return {from:start.year,to:end.year,deltaEquity,deltaReported,deltaNormalized,
  reportedProxy:incrementalReturn(deltaReported,deltaEquity,1000),normalizedProxy:incrementalReturn(deltaNormalized,deltaEquity,1000)};
});
function model(start,a){
 let loans=start.startLoans,deposits=start.startDeposits,equity=start.startEquity,rwa=start.startRwa,
  recognized=start.startRegCapital;
 return Array.from({length:input.forecastYears},(_,i)=>{
  const endLoans=loans*(1+a.loanGrowth),endDeposits=deposits*(1+a.depositGrowth);
  const avgLoans=(loans+endLoans)/2,avgIEA=avgLoans/a.loanShareOfEarningAssets;
  const nii=avgIEA*a.nim,nonInterest=nii*a.nonInterestShareOfNII,opex=(nii+nonInterest)*a.cir;
  const creditProvision=avgLoans*a.creditCost,pbt=nii+nonInterest-opex-creditProvision,tax=Math.max(pbt,0)*input.forecastConstants.taxRate;
  // Illustrative 1% charge for common earnings bridges consolidated earnings and EPS numerator.
  const common=pbt-tax-Math.max(0,pbt-tax)*input.forecastConstants.commonEarningsAdjustment;
  const payout=Math.max(0,common)*a.payout,retained=common-payout;
  equity+=retained;rwa*=1+a.rwaGrowth;recognized+=Math.min(retained,0)+Math.max(retained,0)*input.forecastConstants.positiveRetentionCapitalRecognition;
  const incrementalLoanFundingGap=endLoans-loans-(endDeposits-deposits);
  loans=endLoans;deposits=endDeposits;
  return {year:i+1,loans,deposits,avgLoans,avgIEA,nii,nonInterest,opex,creditProvision,pbt,tax,common,payout,retained,equity,rwa,
    incrementalLoanFundingGap,eps:common*1e9/start.shares,bvps:equity*1e9/start.shares,
    carStaticCapital:start.startRegCapital/rwa,carIllustrativeRecognition:recognized/rwa,carAnchorDate:start.capitalAsOf};
 });
}
const forecasts=Object.fromEntries(Object.entries(input.forecastAnchors).map(([k,start])=>[k,Object.fromEntries(input.forecastAssumptions.map(a=>[a.name,model(start,a)]))]));
const moat=read(reg.protected[1].path);
const wp2=read(reg.protected[0].path);
const all=[
 {score:moat.effectiveScore,source:reg.protected[1]},
 ...Object.values(wp2.rubrics).map(x=>({score:x.effectiveScore,selectedRoute:x.selectedRoute,source:reg.protected[0]})),
 ...Object.values(rows).map(x=>({score:x.lifecycle.effectiveScore,source:pin(prefix+'INPUT.json')}))
];
const weight=id=>RUBRICS.find(x=>x.id===id).max;
assert.equal(new Set(all.map(x=>x.score.id)).size,7);
const group=arr=>({count:arr.length,points:arr.reduce((v,x)=>v+(x.score.points??0),0),weight:arr.reduce((v,x)=>v+weight(x.score.id),0)});
const coverage={
 confirmed:group(all.filter(x=>x.score.validity==='CONFIRMED_CURRENT')),
 provisional:group(all.filter(x=>x.score.validity==='PROVISIONAL')),
 genuineNR:group(all.filter(x=>x.score.points===null)),
 outside:RUBRICS.filter(x=>!all.some(y=>y.score.id===x.id)).map(x=>({id:x.id,weight:x.max}))
};
assert.deepEqual([coverage.confirmed.count,coverage.provisional.count,coverage.outside.length],[5,2,16]);
const v4=read(reg.supportingPins.find(x=>x.path.endsWith('V4_RESEARCH_CLOSURE.json')).path);
const v4Outside=coverage.outside.filter(x=>v4.rubrics.some(r=>r.rubric===x.id&&r.points!==null));
const conditionalCoverageIfRemainingV4Qualifies={count:all.length+v4Outside.length,weight:36+v4Outside.reduce((n,x)=>n+x.weight,0),points:null};
assert.deepEqual(conditionalCoverageIfRemainingV4Qualifies,{count:18,weight:78,points:null});
const report={ticker:'ACB',sector:'BANK',cutoff:input.cutoff,scope:'WP3_RESEARCH_ONLY',input:pin(prefix+'INPUT.json'),
 executables:['gq-research','public-proxy-review','research-incremental','bq-eq-retention','research-effective-score'].map(n=>pin(root+n+'.ts')),
 validatorReplay:'DETERMINISTIC',cases:rows,calculations:{unit:'VND billion except ratios and per-share VND',derived,annualEPS,interimEPS,windows,
 normalizedFY2023To25Sensitivity:[-.0078,-.035],currentScreen:{changeInReported9mPAT:input.interim.pat-input.interim.previousPat,
  changeInPPOP:input.interim.ppop-input.interim.previousPpop,changeInProvision:input.interim.provision-input.interim.previousProvision,
  equityChangeFromFY2025:input.forecastAnchors['2026'].startEquity-input.forecastAnchors.FY2025.startEquity,
  incrementalNormalizedReturn:null,reason:'YTD earnings and FY-to-Q3 capital change are mismatched windows; opening and average deployed capital not qualified.'},forecasts},
 wp3:{points:6,ratedWeight:15,confirmedCurrent:2,provisional:1,genuineNR:0,includesProvisional:true},
 cumulative:{effectiveScores:all,coverage,score:16,ratedWeight:36,confirmedAndProvisionalOnly:true,conditionalCoverageIfRemainingV4Qualifies,companyAssessmentTotal:null},
 M1:'PENDING',formalLiquidityAdequacy:'NOT_ASSESSED',formalStressSurvivability:'NOT_ASSESSED',formalScoring:'BLOCKED_EXACT_BANK_BINDING',
 investmentActionability:'BLOCKED',publicationAuthorized:false};
assert.equal(coverage.confirmed.points+coverage.provisional.points,report.cumulative.score);
assert.equal(coverage.confirmed.weight+coverage.provisional.weight,36);
writeFileSync(prefix+'RESULT.json',JSON.stringify(report,null,2)+'\n');
