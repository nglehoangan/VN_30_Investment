import assert from 'node:assert/strict';
import { execFileSync } from 'node:child_process';
import {createRequire} from 'node:module';
import {createHash} from 'node:crypto';
import {readFileSync,realpathSync} from 'node:fs';
import {resolve} from 'node:path';
import {pathToFileURL} from 'node:url';
const vr=createRequire(realpathSync(resolve('node_modules/vitest/package.json')));
const vite=createRequire(vr.resolve('vite/package.json'));
const {createJiti}=await import(pathToFileURL(vite.resolve('jiti')).href);
const jiti=createJiti(import.meta.url,{alias:{'@':resolve('src')},fsCache:false});
const load=p=>jiti.import(resolve('src',p+'.ts'));
const {resolveRubric}=await load('domain/current-scoring/rubric-resolution');
const {snapshotHash:digest}=await load('infrastructure/fundamentals/snapshot-hash');
const {RUBRICS}=await load('domain/scoring/methodology');
const read=p=>JSON.parse(readFileSync(p,'utf8'));
const sha=p=>createHash('sha256').update(readFileSync(p)).digest('hex');
const docs='docs/fundamental-data-engine/';
const acbApproval=read(docs+'acb-public-information-resolution/2026-11-30/ACB_FINAL_RESEARCH_APPROVED_BASELINE_v1.0.json');
assert.equal(sha(acbApproval.approvedResult.path),acbApproval.approvedResult.sha256);
assert.equal(sha(acbApproval.ownerAcceptance.source.path),acbApproval.ownerAcceptance.source.sha256);
const acb=read(acbApproval.approvedResult.path);
const compareNative = (path, ...args) => JSON.parse(execFileSync(process.execPath, [path, ...args],
  { encoding: "utf8", maxBuffer: 4 * 1024 * 1024 }));
const fptRunner = "tools/scoring/validate_fpt_bounded_capital_allocation.mjs";
const tcbRunner = docs + "tcb-wp7-economic-judgment/2026-12-04/replay.mjs";
const acbRunner = docs + "acb-public-information-resolution/2026-11-30/replay.mjs";
const fpt=read(docs+'fpt-capital-allocation/v1.1/FPT_CAPITAL_ALLOCATION_RESULT.json');
const tcb=read(docs+'tcb-wp7-economic-judgment/2026-12-04/TCB_WP7_ECONOMIC_JUDGMENT_CANDIDATE.json');
const tcbReceipt=read(docs+'tcb-wp7-economic-judgment/2026-12-04/TCB_WP7_ECONOMIC_JUDGMENT_ACCEPTANCE_RECEIPT.json');
assert.equal(tcbReceipt.candidate.canonicalHash,tcb.candidateHash);
assert.equal(sha(tcbReceipt.candidate.path),tcbReceipt.candidate.sha256);
const fptDirectory=docs+'fpt-capital-allocation/v1.1/';
const fptApproval=fptDirectory+'OWNER_APPROVAL.txt';
const fptResult=fptDirectory+'FPT_CAPITAL_ALLOCATION_RESULT.json';
const fptPins=readFileSync(fptDirectory+'ARTIFACT_SHA256.txt','utf8').split('\n');
for(const file of [fptApproval,fptResult]) assert(fptPins.includes(sha(file)+'  '+file));
const acbSecurity=read(docs+'acb-autonomous-production/2026-11-30/ACB_CA03_PERSISTED_SUBJECT.json').subject.securityId;
const fptSecurity=read(docs+'fpt-consolidated-blocker-resolution/v1.0/FPT_CA03_PUBLICATION_OWNER_APPROVAL.json').subject.securityId;
const tcbSecurity=read(docs+'tcb-rg-risk-final-evidence/2026-12-04/TCB_RG_RISK_FINAL_INDEPENDENT_REVIEW_HANDOFF.json').scope.security;
// Exact retained comparison only. These fixture bindings have no prospective or runtime authority.
const vnm=read(docs+'vnm-publication-blocker-closure/2026-11-18/real-rehearsal/ISOLATED_SCORECARD.json');
const vnmReceipt=read(docs+'vnm-pub04/2026-11-18/PUB04_PUBLICATION_RECEIPT.json');
assert.equal(digest(vnm),vnmReceipt.subject.scorecardHash);
const { calculateScorecard }=await load('domain/current-scoring/scorecard');
const fixture=[
 {ticker:'VNM',security:vnm.securityId,cutoff:'2026-10-30',info:'2026-11-18',sector:vnm.reference.sector,envelope:vnm,
  authority:digest(vnmReceipt.subject),executable:sha('src/domain/current-scoring/scorecard.ts'),
  rows:vnm.subcategories,get:r=>({...r,validity:'CONFIRMED_CURRENT'}),
  invoke:()=>{const actual=calculateScorecard(vnm.input,digest);
   assert.equal(digest(actual),vnmReceipt.subject.scorecardHash);return actual.subcategories;}},
 {ticker:'ACB',security:acbSecurity,cutoff:'2026-11-30',info:'2026-11-30',sector:'BANK', envelope:acb,
  authority:acbApproval.ownerAcceptance.source.sha256,
  executable:sha(docs+'acb-public-information-resolution/2026-11-30/replay.mjs'),
  rows:acb.ledger,get:r=>r.score,invoke:()=>{assert.deepEqual(compareNative(acbRunner),acb.totals);return read(acbApproval.approvedResult.path).ledger;}},
 {ticker:'FPT',security:fptSecurity,cutoff:'2026-11-13',info:'2026-11-13',sector:'TECHNOLOGY',envelope:fpt,
  authority:sha(fptApproval),
  executable:sha('tools/scoring/validate_fpt_bounded_capital_allocation.mjs'),
  rows:fpt.aggregation.effectiveScores,get:r=>r,invoke:()=>{const actual=compareNative(fptRunner,'--ticker','FPT');assert.deepEqual(actual,fpt);return actual.aggregation.effectiveScores;}},
 {ticker:'TCB',security:tcbSecurity,cutoff:'2026-11-30',info:'2026-12-04',sector:'BANK',envelope:tcb,
  authority:sha(docs+'tcb-wp7-economic-judgment/2026-12-04/TCB_WP7_ECONOMIC_JUDGMENT_ACCEPTANCE_RECEIPT.json'),
  executable:sha(docs+'tcb-wp7-economic-judgment/2026-12-04/replay.mjs'),
  rows:tcb.candidate.rubrics,get:r=>r,invoke:()=>{const actual=compareNative(tcbRunner);assert.deepEqual(actual,tcb);return actual.candidate.rubrics;}},
];
const args=process.argv.slice(2);
assert(args.length===2&&args[0]==='--ticker','EXACTLY_ONE_TICKER_REQUIRED');
const f=fixture.find(row=>row.ticker===args[1]);
assert(f,'RETAINED_CONTEXT_UNAVAILABLE');
{
 let evaluated;
 let invocations=0;
 const statuses={};
 let points=0, weight=0;
 assert.equal(f.rows.length,23);
 for (const original of f.rows) {
  const v=f.get(original);const rubric=RUBRICS.find(x=>x.id===original.id);
  const scope={ticker:f.ticker,security:f.security,sector:f.sector,rubric:rubric.id,
   cutoff:f.cutoff,informationCutoff:f.info,purpose:'EXACT_REPLAY',universe:digest({retainedFixture:f.ticker,authority:f.authority}),
   freeze:digest(f.envelope)};
  const route={id:f.authority,rubric:rubric.id,method:'retained native research compound replay',version:f.executable,
   executableHash:f.executable,ceiling:rubric.max,incomingGaps:[]};
  const checked=(s,r)=>digest(s)===digest(scope)&&digest(r)===digest(route)?null:'REPLAY_IDENTITY_MISMATCH';
  const result=resolveRubric(scope,[route],{
   authorizePlan:(s,rs)=>rs.length===1?checked(s,rs[0]):'REPLAY_PLAN',
   authorizeAttempt:checked,
   evaluate:()=>{
    if(!evaluated){evaluated=f.invoke(); invocations++;}
    const actual=evaluated.find(row=>row.id===original.id);
    assert.deepEqual(actual,original);
    const v=f.get(actual);
    return v.validity==='CONFIRMED_CURRENT'&&v.points!==null?{kind:'QUALIFIED',points:v.points,row:original}:
     v.validity==='PROVISIONAL'||v.validity==='N/R'||v.validity==='GENUINE_NR'?{kind:'ECONOMIC_NR',reason:'RETAINED_NATIVE_DISPOSITION',row:original}:
     {kind:'UNRESOLVED',reason:'NATIVE_DISPOSITION_UNCLASSIFIED'};},
   resolveHistory:()=>v.validity==='PROVISIONAL'?{kind:'PROVISIONAL',points:v.points,provenance:original}:
     {kind:'NONE',reason:'NO_RETAINED_CARRY'},
  });
  statuses[result.status]=(statuses[result.status]??0)+1;
  assert.deepEqual(result.native,original,JSON.stringify({id:original.id,status:result.status,validity:v.validity}));
  assert.equal(result.effectivePoints,v.points,original.id);
  if(result.effectivePoints!==null){points+=result.effectivePoints;weight+=rubric.max;}
 }
 assert.equal(invocations,1);
 console.log(JSON.stringify({ticker:f.ticker,cutoff:f.cutoff,invocations,rows:f.rows.length,points,weight,statuses,fixtureDigest:digest(f.envelope)}));
}
