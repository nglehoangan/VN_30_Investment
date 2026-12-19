import assert from 'node:assert/strict';
import {readFileSync,writeFileSync,realpathSync} from 'node:fs';
import {createHash} from 'node:crypto';
import {createRequire} from 'node:module';
import {resolve} from 'node:path';
import {pathToFileURL} from 'node:url';
const path='docs/fundamental-data-engine/acb-wp2-financial-health/2026-11-30/ACB_WP2_FINANCIAL_HEALTH_';
const hash=buffer=>createHash('sha256').update(buffer).digest('hex');
const pin=path=>({path,sha256:hash(readFileSync(path))});
const read=path=>JSON.parse(readFileSync(path));
const check=p=>assert.equal(pin(p.path).sha256,p.sha256,p.path);
const packet=read(path+'INPUT.json');
assert.deepEqual([packet.ticker,packet.identity.request.ticker,packet.sector,packet.cutoff],['ACB','ACB','BANK','2026-11-30']);
check(packet.evidence);
const reg=read(packet.evidence.path);
[...Object.values(reg.evidence),...reg.methodology,reg.fptAcceptance,...reg.protected].forEach(check);
for (const m of reg.methodology) assert.equal(read(m.path).status,'APPROVED_BASELINE');
const vr=createRequire(realpathSync(resolve('node_modules/vitest/package.json')));
const vite=createRequire(vr.resolve('vite/package.json'));
const {createJiti}=await import(pathToFileURL(vite.resolve('jiti')).href);
const jiti=createJiti(import.meta.url,{alias:{'@':resolve('src')},fsCache:false});
const load=name=>jiti.import(resolve('src/domain/current-scoring',name+'.ts'));
const {scoreIncrementalFinancialHealth}=await load('fh-incremental');
const {scoreAnalystRisk,scoreIncrementalAnalystRisk,FH_ANALYST_RISK,FH_RISK_METHODOLOGY}=await load('fh-analyst-risk');
const {scoreFinancialHealth,FH_RESEARCH}=await load('fh-research');
const evidence=Object.fromEntries(Object.entries(reg.evidence).map(([k,b])=>[k,{periodEnd:b.periodEnd,publicBy:b.publicBy,...(b.kind?{kind:b.kind}:{})}]));
const round=x=>Number(x.toFixed(6));
function calculate(x,s) {
 const baseGap=x.liabilitiesMonth-x.assetsMonth;
 const residualGap=baseGap-x.clientBucket*s.clientRetention-(x.interbankBucket+x.paperBucket)*s.wholesaleRetention;
 const premium=Math.max(0,residualGap)*s.replacementAnnualPremium*30/365;
 const credit=x.creditBase*s.creditLossRate;
 const earnings=x.earningsPressureBase*s.earningsPressureRate;
 // No tax benefit or pre-shock earnings credit. Premium remains a shadow cost conditional on obtaining funds.
 const capitalShock=credit+earnings+premium;
 const capital=Object.fromEntries(Object.entries(x.capital).map(([key,[total,tier1,cet1,rwa]])=>{
   const stressedRwa=rwa*(1+s.rwaGrowth);
   return [key,{startingCAR:round(total/rwa),startingTier1:round(tier1/rwa),startingCET1:round(cet1/rwa),
    stressedRwa:round(stressedRwa),stressedCAR:round((total-capitalShock)/stressedRwa),
    stressedTier1:round((tier1-capitalShock)/stressedRwa),stressedCET1:round((cet1-capitalShock)/stressedRwa),
    carHeadroomAt925:round(total-capitalShock-stressedRwa*.0925),
    carHeadroomAt1025:round(total-capitalShock-stressedRwa*.1025)}];
 }));
 return {scenario:s.name,capitalDate:x.capitalDate,baseGap:round(baseGap),residualGap:round(residualGap),
  incrementalUnverifiedResourcesCredited:0,conditionalFundingPremium:round(premium),modeledCreditLoss:round(credit),
  earningsPressure:round(earnings),capitalShock:round(capitalShock),capital};
}
const scenarios=Object.fromEntries(Object.entries(packet.observed).map(([k,x])=>[k,packet.scenarioAssumptions.map(s=>calculate(x,s))]));
assert.equal(scenarios['2026'][0].baseGap,183105.209);
assert.equal(scenarios.FY2025[0].baseGap,219112.917);
const execute=()=>Object.fromEntries(Object.entries(packet.cases).map(([id,c])=>{
 const bs=id==='FH-BS';
 for(const ref of [c.baseline,c.reassessment]) assert.equal(ref.implementation,bs?FH_RESEARCH:FH_ANALYST_RISK);
 if(!bs) assert.equal(c.reassessment.methodology,FH_RISK_METHODOLOGY);
 const engine=bs?scoreIncrementalFinancialHealth:scoreIncrementalAnalystRisk;
 const direct=bs?scoreFinancialHealth:scoreAnalystRisk;
 const lifecycle=engine({...c,evidence},packet.applicability);
 const directAt=row=>direct(row.assessment,'BANK',ref=>!!evidence[ref]&&evidence[ref].periodEnd<=evidence[ref].publicBy&&evidence[ref].publicBy<=row.economicCutoff);
 return [id,{historicalDirect:directAt(c.baseline),currentDirect:directAt(c.reassessment),lifecycle}];
}));
const rows=execute();
assert.deepEqual(rows,execute());
const scores=Object.values(rows).map(row=>row.lifecycle.effectiveScore);
assert.deepEqual(scores.map(row=>row.points),[3,2,2]);
assert(scores.every(row=>row.validity==='CONFIRMED_CURRENT'));
for(const id of ['FH-LIQ','FH-STRESS']){
 for(const d of [rows[id].currentDirect,rows[id].historicalDirect]){
  assert.equal(d.assessmentMethod,'A_ANALYST_RISK');
  assert.equal(d.routes.B.points,null);
  assert.equal(d.routes.A.maximumEligiblePoints,id==='FH-LIQ'?3:4);
 }
}
writeFileSync(path+'RESULT.json',JSON.stringify({ticker:'ACB',scope:'WP2_RESEARCH_ONLY',input:pin(path+'INPUT.json'),
 deterministicReplay:true,cases:rows,scenarios,scenarioUnit:'VND billion, ratios as fractions',
 coverage:{confirmedCurrent:3,provisional:0,genuineNR:0},categoryResearchSubtotal:{points:7,weight:15,comparability:'MIXED_DIRECT_AND_ANALYST_RISK'},
 formalLiquidityAdequacy:'NOT_ASSESSED',formalStressSurvivability:'NOT_ASSESSED',formalScore:null,M1:'PENDING',investmentActionability:'BLOCKED',publicationAuthorized:false},null,2)+'\n');
console.log(scores.map(s=>[s.id,s.points,s.validity]));
