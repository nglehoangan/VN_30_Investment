import assert from 'node:assert/strict';
import { createHash } from 'node:crypto';
import { existsSync,readFileSync,realpathSync,writeFileSync } from 'node:fs';
import { createRequire } from 'node:module';
import { resolve } from 'node:path';
import { fileURLToPath,pathToFileURL } from 'node:url';

const out=fileURLToPath(new URL('.',import.meta.url));
const root=fileURLToPath(new URL('../',import.meta.url));
const read=path=>JSON.parse(readFileSync(path));
const old=name=>read(root+'ACB_'+name+'.json');
const sha=bytes=>createHash('sha256').update(bytes).digest('hex');
const digest=value=>sha(JSON.stringify(value));
const pin=path=>({path,sha256:sha(readFileSync(path))});
function retain(name,value){
  const file=out+name+'.json';
  const bytes=JSON.stringify(value,null,2)+'\n';
  if(existsSync(file)) assert.equal(readFileSync(file,'utf8'),bytes,file);
  else writeFileSync(file,bytes,{flag:'wx'});
}
const require=createRequire(realpathSync(resolve('node_modules/vitest/package.json')));
const vite=createRequire(require.resolve('vite/package.json'));
const {createJiti}=await import(pathToFileURL(vite.resolve('jiti')).href);
const jiti=createJiti(import.meta.url,{alias:{'@':resolve('src')},fsCache:false});
const load=name=>jiti.import(resolve('src/domain/current-scoring/'+name+'.ts'));
const {evaluateBoundedReturn}=await load('valuation-research-v12');
const {evaluateRiskGovernance,resolveRiskEffectiveScore}=await load('risk-governance-research');
const {assessCapitalAllocation,resolveCapitalEffective}=await load('capital-allocation-research');
const {RUBRICS}=await jiti.import(resolve('src/domain/scoring/methodology.ts'));

const id='VAL-RET';
const proposal=old('WP5_VALUATION_PROPOSAL_CURRENT');
const review=old('WP5_VALUATION_REVIEW_CURRENT');
assert.equal(digest(proposal),review.proposal);
const originalFreeze=old('SHARED_FREEZE_CURRENT');
const usable=ref=>Object.hasOwn(originalFreeze.sources,ref);
const ordinary=proposal.models[id];
const assumptions=proposal.estimates.filter(x=>x.rubrics.includes(id)).map(x=>({...x,
  classification:'ESTIMATE',qualification:typeof x.value==='number'?'QUALIFIED_ESTIMATE':'BOUNDED_ESTIMATE'}));
function boundedOnlyInput(input){
  // The pinned v1.2 wrapper always materializes a VAL-RET key in routes.B.
  // Represent an unavailable detailed route as explicitly ineligible and without any adverse finding.
  const detailedUnavailable={id:'UNAVAILABLE_DETAILED_RETURN',method:'UNAVAILABLE',route:'B',rubric:id,
    cutoff:input.cutoff,dependencies:[],qualifiedScope:false,impairmentReviewed:false,maximumSupported:false,
    crossCheck:{rubric:id,model:'UNAVAILABLE_DETAILED_RETURN',status:'NOT_MATERIAL',refs:[],reason:'No eligible detailed route'},
    counterevidence:{refs:[],disposition:'BOUNDED_LIMITATION',rationale:'No detailed-route economic finding'}};
  return {...input,routes:{...input.routes,B:{...input.routes.B,[id]:input.routes.B[id]??detailedUnavailable}}};
}
const baseline={ticker:'ACB',exchange:'HOSE',sector:'BANK',cutoff:proposal.cutoff,market:proposal.market,
  assumptions,confidence:proposal.confidence,modelFresh:true,financialChange:false,corporateAction:false,
  routes:{A:{[id]:ordinary},B:{}}};
const bounded=evaluateBoundedReturn(boundedOnlyInput(baseline),proposal.boundedReturn,usable);
assert(bounded.boundedReturn.gaps.includes('BOUNDED_DEPENDENCY_UNQUALIFIED:funding_downside'));
assert(bounded.boundedReturn.gaps.includes('ECONOMIC_UNCERTAINTY_SET_UNQUALIFIED'));
assert.equal(bounded.boundedReturn.qualifiedRange,null);
assert.equal(bounded.points,2);
assert.equal(bounded.routes.B.points,null);
assert.equal(bounded.routes.A.points,2);
assert.equal(bounded.boundedReturn.qualification,'SENSITIVITY_ONLY_RANGE');
const adverse={...ordinary,route:'B',counterevidence:{disposition:'MATERIAL_CONTRADICTION',
  refs:['q3'],rationale:'Negative control: an incoming material contradiction must remain visible',commonDependency:'growth'}};
const adverseResult=evaluateBoundedReturn(boundedOnlyInput({...baseline,routes:{...baseline.routes,B:{[id]:adverse}}}),
  proposal.boundedReturn,usable);
assert(adverseResult.boundedReturn.gaps.includes('MATERIAL_COMMON_DEPENDENCY_ADVERSE_VETO'));
const retained=old('CONSOLIDATED_RESEARCH_RESULT');
const financialNotes='data/manual-extracted-pdf/notes/ACB.json';
const methodologyDir='docs/fundamental-data-engine/vn30-research-consolidation/fa01-fa05-v1.0/';
const registry=read(methodologyDir+'VN30_RESEARCH_METHODOLOGY_REGISTRY.json');
const methods=registry.methods.filter(m=>['WP5_2.0','WP5_1.2','WP6_1.0','WP7_1.0','WP7_1.1','PUBLIC_PROXY','reasoned-economic-judgment-v1.0'].includes(m.id));
assert.equal(methods.length,7);
for(const method of methods) for(const source of method.approvalAndSources) assert.deepEqual(pin(source.path),source);
const windows=['FY2025','CURRENT'];
const factsByWindow=read(out+'evidence.json');
const assess=(w)=>{
  const current=w==='CURRENT';
  const original=old('SHARED_FREEZE_'+w);
  const originalPin=pin(root+'ACB_SHARED_FREEZE_'+w+'.json');
  const evidence=factsByWindow[w];
  const docs=new Map(read(financialNotes).documents.map(d=>[d.pdfPath,d]));
  const facts=evidence.records.map(({id,path,pointer,detail,kind,publicBy,periodEnd,evidence:quality})=>{
    const source=pin(path);
    const doc=docs.get(path);
    if(doc) assert.equal(source.sha256,doc.sourceHash);
    assert(periodEnd<=publicBy && publicBy<=original.informationCutoff,id);
    return {id,source:path,pointer,detail,kind,topic:kind,publicBy,periodEnd,evidence:quality??'PRIMARY',
      state:'OBSERVED',classification:'FACT',sha256:source.sha256};
  });
  const freeze={ticker:'ACB',sector:'BANK',cutoff:original.economicCutoff,informationCutoff:original.informationCutoff,
    originalFreeze:{file:'ACB_SHARED_FREEZE_'+w+'.json',sha256:originalPin.sha256},facts,operands:evidence.operands,
    assessments:['RG-RISK','CA-DIST']};
  const o=evidence.operands;
  assert(Math.abs(o.declaredDps*o.startingEntitledShares/1e6-o.paid)<1);
  assert(Math.abs((o.issuedAndOutstanding-o.startingEntitledShares)*10000/1e6-o.stockDividendNominalTransfer)<1);
  freeze.calculations={cashDeclarationMillions:o.declaredDps*o.startingEntitledShares/1e6,
    standaloneCAR:o.capital/o.rwa,netCashDistributionAndDeployment:o.paid+o.capitalDeploymentCash-o.investmentDistributionsReceived};
  freeze.sha256=digest(freeze);
  const sourceKnown=(source,pointer)=>facts.some(f=>f.source===source&&f.pointer===pointer);
  const rowById=(rows,id)=>rows.find(row=>row.id===id);
  const riskKept=old('WP6_RISK_GOVERNANCE_PROPOSAL_'+w).candidates['RG-RISK'].A;
  const riskRefs=current?['parentRPT','approval','supervision','annualControls','operations','q3Parent']:
    ['parentRPT','annualControls','operations'];
  const riskModel={...riskKept,topics:{residual_risks:riskRefs,mitigation:riskRefs,distinct_channels:riskRefs},
    rationale:'Test the controlled-risk class using reported aggregate exposures and the documented control mechanism.',
    counterevidence:'Related balances and board approval do not bound contract-level pricing or actual safeguard operation.',
    channels:[{...riskKept.channels[0],refs:riskRefs,
      control:{...riskKept.channels[0].control,stage:'IMPLEMENTED',refs:current?['approval','supervision']:['annualControls'],
        detail:current?'Board authorization and general supervisory activity documented':'Parent note documents the three-lines framework and periodic processes',
        effectiveness:'Transaction-specific testing, overrides and outcomes unverified'}},{
        id:'SERVICE_DISRUPTION',exposure:'Digital banking operations and customer relationships',
        trigger:'Material interruption or compromise of a critical service',
        transmission:'Outage, unauthorized access or recovery failure interrupts service and raises remediation cost',
        loss:'Operational disruption and recovery expense',owner:'RG-RISK',
        priorTreatment:'BQ channel activity covers franchise behavior; no duplicate credit or funding loss',
        consequenceType:'OPERATIONAL_SERVICE_LOSS',
        control:{stage:'IMPLEMENTED',refs:['operations'],through:'2025-12-31',
          detail:'Security monitoring, testing and recovery exercises reported in the FY2025 annual report',
          effectiveness:'Loss history, exercise results and cutoff effectiveness unquantified'},
        remaining:'Residual outage and recovery exposure not quantified',severity:'Potentially material',
        plausibility:'Active digital dependency; no material event inferred',horizon:'Operating and recovery window',
        materiality:'Could affect customer continuity and produce direct costs',
        counterevidence:'Issuer disclosed implemented testing and monitoring',
        distinct:true,refs:['operations'],conclusion:'Keep in residual risk register without assigning a separate score',
        reviewerDisposition:'Implemented controls support monitoring; insufficient evidence for outcome credit'
      }]};
  const otherRisks={
    compliance:'Board approval thresholds and governance reporting evidence process; no independently evidenced material issuer sanction or distinct operating loss quantified in the retained scope.',
    concentration:'Parent related-party loan concentrations tracked as exposure context. Loan principal and credit-loss stress remain owned by WP2; no additional independent concentration-loss mechanism quantified.',
    insurance:'ACBI legal ownership is observed. Registration and approval alone do not establish realized ACB–ACBI fees, exposure or claims.'
  };
  const riskProposal={ticker:'ACB',cutoff:freeze.cutoff,freeze:freeze.sha256,revision:0,candidates:{'RG-RISK':{A:riskModel,B:{...riskModel,route:'B',detailedRefs:[]}}}};
  const riskReview={proposal:digest(riskProposal),freeze:freeze.sha256,revision:0,rubrics:{'RG-RISK':{
    disposition:'ACCEPTED_WITH_LIMITATIONS',limits:'Test a controlled-risk candidate; neither material loss nor effective mitigation inferred.',
    dimensions:reviewDimensions(riskRefs,evidence.riskReview),blockers:[]}}};
  const riskSensitivity=old('WP6_RISK_GOVERNANCE_RESULT').calculations.find(x=>x.name===w).sensitivity;
  const risk=rowById(evaluateRiskGovernance(freeze,{initial:riskProposal,initialReview:riskReview,finalReview:riskReview},
    riskSensitivity,digest,sourceKnown),'RG-RISK');
  assert(risk.routes.A.gaps.includes('RESIDUAL_CONTROL_EFFECTIVENESS_UNQUALIFIED'));
  const distRefs=current?['parentCash','parentShares','parentCapital','q3Parent','reviewedActions']:['parentCash','parentShares','parentCapital'];
  const distPoints=evidence.distribution.bandPoints;
  const band=RUBRICS.find(x=>x.id==='CA-DIST').bands.find(x=>x.min===distPoints)?.label??null;
  const topics={retention:['parentCash','parentCapital'],distribution:['parentCash','parentShares'],
    buyback_valuation:current?['parentShares','reviewedActions']:['parentShares','parentCash'],resilience:['parentCapital','parentCash']};
  const distModel={route:'A',points:distPoints,band,topics,
    rationale:evidence.distribution.rationale,counterevidence:evidence.distribution.counterevidence,
    limitation:evidence.distribution.limitation,reopening:'Direct payment reconciliation, dated prudential distribution bridge or material treasury activity',
    confidence:[2,1,1,1,1],overlapResolved:true,criteria:evidence.distribution.criteria};
  const distProposal={ticker:'ACB',cutoff:freeze.cutoff,freeze:freeze.sha256,revision:0,
    models:{'CA-DIST':{B:{...distModel,route:'B',points:null,band:null,criteria:{...distModel.criteria,resilience:false},
      rationale:'No direct matched-date parent prudential distribution decision and after-distribution capacity record'},A:distModel}}};
  const disposition={disposition:distPoints===null?'REJECTED':'ACCEPTED_WITH_LIMITATIONS',
    dimensions:reviewDimensions(distRefs,evidence.distributionReview),
    blockers:distPoints===null?[{code:'RB03',finding:evidence.distribution.limitation}]:[]};
  const distReview={proposal:digest(distProposal),freeze:freeze.sha256,revision:0,rows:Object.fromEntries(
    ['CA-DIST','CA-DIL','CA-PSV','CA-REINV'].map(x=>[x,disposition]))};
  const dist=rowById(assessCapitalAllocation(freeze,{initial:distProposal,initialReview:distReview,finalReview:distReview},
    digest,sourceKnown),'CA-DIST');
  assert.equal(dist.points,distPoints);
  retain('freeze-'+w,freeze);
  retain('packets-'+w,{riskProposal,riskReview,distProposal,distReview,otherRisks});
  return {risk,dist};
};
function reviewDimensions(refs,findings){
  assert.equal(findings.length,6);
  return findings.map((finding,i)=>({id:'RV0'+(i+1),challenge:['Historical evidence','Independent corroboration',
    'Economic interpretation','Scope and overlap','Conservatism','Counterevidence'][i],finding,refs:i===1?[]:refs}));
}
const [historical,current]=windows.map(assess);
const effective={risk:resolveRiskEffectiveScore(current.risk,historical.risk),
  dist:resolveCapitalEffective(current.dist,historical.dist)};
const snapshot=retained.rows.filter(row=>!['RG-RISK','CA-DIST'].includes(row.id));
assert.equal(snapshot.length,8);
assert.equal(retained.predecessorScores.length,7);
for(const source of new Map(retained.predecessorScores.map(x=>[x.source.path,x.source])).values())
  assert.deepEqual(pin(source.path),source);
const originalResultFiles=['CONSOLIDATED_RESEARCH_RESULT','WP5_VALUATION_RESULT','WP6_RISK_GOVERNANCE_RESULT','WP7_CAPITAL_ALLOCATION_RESULT'];
const originalPins=Object.fromEntries(originalResultFiles.map(name=>[name,sha(readFileSync(root+'ACB_'+name+'.json'))]));
const all=[...retained.predecessorScores.map(x=>x.score),...snapshot.map(x=>({...x,points:x.effective})),...Object.values(effective)];
const coverage=Object.fromEntries(['CONFIRMED_CURRENT','PROVISIONAL','N/R'].map(validity=>{
  const rows=all.filter(x=>x.validity===validity);
  return [validity,{count:rows.length,points:rows.reduce((sum,row)=>sum+(row.points??0),0),
    weight:rows.reduce((sum,row)=>sum+(row.points===null?0:RUBRICS.find(x=>x.id===row.id).max),0)}];
}));
retain('result',{bounded,negativeControl:adverseResult.boundedReturn.gaps,historical,current,effective,
  retainedEight:snapshot,retainedPredecessors:retained.predecessorScores,originalPins,coverage,officialTotal:null,
  formalResidualRisk:'NOT_RATED',m1:'PENDING',investmentActionability:'BLOCKED'});
console.log(JSON.stringify({bounded:bounded.boundedReturn.qualification,gaps:bounded.boundedReturn.gaps,
  risk:[historical.risk.points,current.risk.points,effective.risk.points],dist:[historical.dist.points,current.dist.points,effective.dist.points],coverage}));
