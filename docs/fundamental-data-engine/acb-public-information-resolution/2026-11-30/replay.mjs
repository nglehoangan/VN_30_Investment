import assert from 'node:assert/strict';
import {createHash} from 'node:crypto';
import {existsSync,readFileSync,realpathSync,writeFileSync} from 'node:fs';
import {createRequire} from 'node:module';
import {resolve} from 'node:path';
import {fileURLToPath,pathToFileURL} from 'node:url';
const dir=fileURLToPath(new URL('.',import.meta.url));
const root='docs/fundamental-data-engine/';
const earlier=root+'acb-three-rubric-evidence/2026-11-30/';
const closure=root+'acb-wp5-wp6-wp7/2026-11-30/targeted-v1.1/';
const sha=raw=>createHash('sha256').update(raw).digest('hex');
const digest=value=>sha(JSON.stringify(value));
const read=path=>JSON.parse(readFileSync(path));
const require=createRequire(realpathSync(resolve('node_modules/vitest/package.json')));
const vite=createRequire(require.resolve('vite/package.json'));
const {createJiti}=await import(pathToFileURL(vite.resolve('jiti')).href);
const jiti=createJiti(import.meta.url,{alias:{'@':resolve('src')},fsCache:false});
const load=n=>jiti.import(resolve('src/domain/current-scoring/'+n+'.ts'));
const {assessPublicInformation,classifyPublicEventReview,PUBLIC_INFORMATION_METHOD}=await load('public-information-assessment');
const {resolveCapitalEffective}=await load('capital-allocation-research');
const base=read(earlier+'ACB_THREE_RUBRIC_VALIDATION_RESULT.json');
const capital=read(earlier+'ACB_CA_DIST_PRUDENTIAL_CAPITAL_BRIDGE.json');
const receipt=read(dir+'treasury-receipt.json');
const notes=read(dir+'source-notes.json');
const h='2025-12-31', hc='2026-10-19', c='2026-11-30';
const treasury={disposition:classifyPublicEventReview({eventConfirmed:false,qualifiedCoverage:false,contradiction:false,explicitNoEvent:false}),archiveObservation:'NO_ROWS_RETURNED_IN_TARGETED_CATEGORY',
  receipt,coverage:{completeTransferPopulation:false,completeCancellationArchive:false},
  outstandingQ3:5804421957,registeredNov27:5804421957,
  reason:'Valid empty JSON array supplies category evidence without a filtered total or cancellation coverage.'};
assert.equal(receipt.transferTypeID,5);
assert.equal(receipt.status,'EMPTY_ARRAY_WITHOUT_FILTERED_TOTAL');
assert(!receipt.coverageComplete);
assert.deepEqual(receipt.events,[]);
assert.equal(capital.distributions.incrementalCashPaidQ3,0);
assert(capital.scenarios[0].modeledCar < capital.scenarios[1].modeledCar &&
       capital.scenarios[1].modeledCar < capital.scenarios[2].modeledCar);
const materiality=base.riskMateriality;
const triggers=['First eligible ACBI standalone financial statements','FY2026 ACB consolidated reporting',
  'Material related-party transactions','New guarantees or contingencies','Material additional capital contribution',
  'Regulatory or operational incidents','Adverse transaction economics'];
const annualFreeze=read(closure+'freeze-FY2025.json');
const currentFreeze=read(closure+'freeze-CURRENT.json');
const refs=Object.fromEntries([...annualFreeze.facts,...currentFreeze.facts].map(f=>[f.id,f.publicBy]));
for(const f of annualFreeze.facts) refs[f.id+'-fy']=f.publicBy;
const external = Object.fromEntries(Object.entries(notes).map(([key,item])=>[key,item.publicBy]));
const usable=(r,at)=>Boolean((external[r]??refs[r]) && (external[r]??refs[r])<=at);
const fact=(ref,finding)=>({ref,finding});
const preserved = r => ({detailed:r.existing.routes.B,methodA:r.existing.routes.A,
  reasoned:r.reasoned.selected??{points:null}});
const findings=[
  ['regulatory','MATERIAL_RISK_OBSERVED','ACBS disclosed a securities disclosure breach and SSC sanction.',
    'Regulatory penalty, process recurrence and franchise cost','ACBS decision 267; group financial loss not measured',
    'Localized affiliate breach with actual supervisory action','Issuer corrective explanation and parent oversight',
    'Independent compliance effectiveness unverified','No evidence in the retained notice of a bank-wide adverse loss','RG-RISK','Repeat sanctions or material remediation failure'],
  ['operational','BOUNDED_RISK','Annual disclosure describes recovery drills and operational risk review.',
    'Service interruption and recovery cost','Enterprise loss not quantified','Service-wide interruption could be material',
    'Reported recovery planning and drills','Drill results and downtime unknown','Operational mitigation is described and ongoing','RG-RISK','Material outage or failed recovery'],
  ['cybersecurity','BOUNDED_RISK','Issuer reports 24/7 security operations and testing.',
    'Attack causes data-loss expense and customer restitution','No qualified loss estimate','Digital footprint creates concentrated operational exposure',
    'Issuer-reported monitoring, patching and testing','Independent effectiveness and incident completeness unknown',
    'Mitigation implementation is affirmative but does not prove safety','RG-RISK','Unauthorized access or material outage'],
  ['legal','NO_MATERIAL_ADVERSE_EVIDENCE_OBSERVED','Reviewed audited disclosures, commitments and legal risk context.',
    'Judgment, fine or remediation outside credit recoveries','No case-specific estimate supported',
    'Material if litigation or penalties crystallize','Reported supervisory and governance process','Case register not public',
    'Reviewed evidence does not support a distinct material legal loss','RG-RISK','New proceeding or material contingent provision'],
  ['relatedParty','BOUNDED_RISK','Related-party notes provide dated group relationships and balances.',
    'Off-market terms could transfer value','Aggregate disclosed balances; no separate unsupported bound',
    'Requires executed adverse terms or material volume','Approval and monitoring mechanisms disclosed',
    'Actual pricing and conflicts controls are not independently verified','Historic notes contain no eligible 2026 insurer facts','RG-RISK','Material non-arm’s-length transaction'],
  ['fx','BOUNDED_RISK','Audited accounts identify currency exposure and risk processes.',
    'Open foreign-currency positions may cause earnings loss','No new residual exposure quantified',
    'Funding and balance-sheet impacts already reflected in WP2','Issuer reports currency risk monitoring',
    'Monitoring is not independent control testing','No distinct new material FX channel identified','WP2 for funding; RG-RISK for incremental trading or control loss','Material unhedged position or FX loss'],
  ['fraud','NO_MATERIAL_ADVERSE_EVIDENCE_OBSERVED','Annual operational and governance disclosures describe oversight.',
    'Internal or external fraud can cause restitution and loss','No eligible major quantified case located',
    'Material if repeated controls failures or large realized losses emerge','Reported internal oversight and detection processes',
    'Absence of public disclosures does not prove absence of fraud','Reviewed disclosures support no claim of verified safety','RG-RISK','Material fraud or repeated process breach'],
  ['other','NO_MATERIAL_ADVERSE_EVIDENCE_OBSERVED','Reviewed parent and subsidiary operating scope.',
    'Conduct and reputation losses can affect retention and franchise economics','No distinct incremental loss estimate',
    'Credit and ordinary business execution are not double counted','Reported process oversight',
    'Unquantified reputational exposure','No distinct adverse transmission identified from retained evidence','RG-RISK only for distinct residual loss','New adverse conduct event or measurable enterprise loss']
];
const makeRisk=current=>findings.map(([channel,disposition,observation,lossMechanism,exposure,materiality,mitigation,controlLimitation,counterevidence,owner,trigger])=>{
  const ref=channel==='regulatory'?'acbs2025':channel==='relatedParty'?current?'approval':'parentRPT-fy':
    channel==='operational'||channel==='cybersecurity'?'operations-fy':'annualControls-fy';
  if(current&&channel==='relatedParty') return {channel,disposition:'EMERGING_RISK_MONITOR',
    evidence:fact('acbiNotice','Licensed insurance affiliate; scheduled start was subsequently reported as Q1/2027.'),
    lossMechanism,exposure:'VND 500bn charter capital is 0.48% of group book equity. Transaction and contingent amounts unknown.',
    materiality:'No identified realized loss, executed adverse pricing or support of enterprise scale. ACBI remains separately monitored.',
    mitigation:'Resolution 4490 documents approval, with no independent effectiveness conclusion.',controlLimitation,
    counterevidence:'Approval does not establish execution. Charter capital is not a transaction exposure ceiling.',owner,
    freshness:c,trigger:triggers.join('; ')};
  return {channel,disposition,evidence:fact(ref,observation),lossMechanism,exposure,materiality,mitigation,controlLimitation,counterevidence,owner,
    freshness:channel==='relatedParty'?(current?'2026-10-07':h):h,trigger};
});
const make=(rubric,cutoff,detail)=>{
  const proposal={purpose:'ISOLATED_RESEARCH',sector:'BANK',cutoff,rubric,exactResearchScope:true,approvedPredecessor:false,...detail};
  return {...proposal,review:{proposalSha256:digest(proposal),checks:['Dated evidence and scope','Independent evidence reviewed',
    'Loss and distribution mechanism','No duplicated loss or cash','Alternative and sensitivity','Counterevidence and reconsideration trigger']}};
};
const oldRisk=base.outcomes['RG-RISK'], oldDist=base.outcomes['CA-DIST'];
const risks={};
for(const [window,cutoff] of [['FY2025',hc],['CURRENT',c]]){
  const current=window==='CURRENT', channels=makeRisk(current);
  const packet=make('RG-RISK',cutoff,{candidate:2,channels,
    support:[fact('acbs2025','Observed affiliate sanction warrants an elevated profile'),fact('operations-fy','Reported preventive operations and recovery drills support mitigation')],
    counterevidence:[fact(current?'acbiNotice':'parentRPT-fy','Unknown controls and obligations remain bounded to monitoring without affirmative enterprise-scale loss evidence')],
    mitigationEvidence:fact('acbs2025','Issuer responded to the disclosure discrepancy and communicated corrected information. Broader operating mitigations and their independence limits are documented separately.'),
    rationale:'Observed affiliate regulatory failure plus scoped implementation of mitigations support elevated controlled research classification.',
    higher:'Affirmative securities affiliate enforcement prevents a moderate conclusion.',
    lower:'The scoped conduct issue and implemented processes do not support severe unmitigated enterprise losses.',
    confidence:[2,1,1,1,1]});
  const result=assessPublicInformation(preserved(oldRisk[window]),packet,usable,digest);
  assert.equal(result.selected?.points,2);
  risks[window]={packet,result};
}
const history=assessPublicInformation(preserved(oldDist.FY2025),make('CA-DIST',hc,{}),usable,digest);
assert.equal(history.selected,oldDist.FY2025.existing.routes.A);
const distPacket=make('CA-DIST',c,{candidate:null,
  support:[fact('parentCash','H1 and Q3 paid cash agree, per-share cash lowered from VND 1,000 to 700 and no additional Q3 cash paid'),
    fact('parentCapital','H1 capital is the latest reported parent prudential anchor')],
  counterevidence:[fact('q3Parent','Cash conservation and positive earnings support potential improvement; medium-term deployment returns are not shown above the hurdle.')],
  distributionEvidence:fact('parentCash','Paid dividends reconciled to issuer approved terms.'),
  latestCapitalEvidence:fact('parentCapital','H1 reported CAR plus Q3 eligible profits and retained RWA sensitivity.'),
  rationale:'Evidence supports maintaining the historical lower conclusion provisionally, with current direct discipline not established.',
  higher:'Lower payout retains more capital, but no observed high-return allocation or demonstrably stronger capital margin supports a 1.',
  lower:'Binary lower historical band already applies. Incomplete treasury coverage is a confidence limit, not affirmative poor discipline.',
  confidence:[2,1,1,1,1],
  continuity:{latestValidEligible:true,noBandReversingChange:true,
    review:fact('q3Parent','Cash savings, retained earnings and ordinary share reconciliation do not demonstrate a return advantage. No observed extraordinary buyback or disposal could change the premise.')}});
const currentDist=assessPublicInformation(preserved(oldDist.CURRENT),distPacket,usable,digest);
assert.equal(currentDist.selected,null);
assert(currentDist.continuedApplicability);
const dist=resolveCapitalEffective(oldDist.CURRENT.existing,oldDist.FY2025.existing,{reviewed:true,unaffected:true,
  validUntil:c,rationale:distPacket.continuity.review.finding});
assert.deepEqual([dist.points,dist.validity],[0,'PROVISIONAL']);
const mask=x=>!['RG-RISK','CA-DIST'].includes(x.id);
const ledger=base.ledger.map(row=>row.id==='RG-RISK'?{...row,historicalPoints:2,directCurrentPoints:2,latestValidPoints:2,
  route:'PUBLIC_INFORMATION_FALLBACK',confidence:6,score:{...risks.CURRENT.result.selected,validity:'CONFIRMED_CURRENT'}}:
  row.id==='CA-DIST'?{...row,historicalPoints:0,directCurrentPoints:null,latestValidPoints:0,
    route:'Historical Method A via PA05',confidence:6,score:dist}:row);
assert.equal(ledger.filter(mask).length,21);
assert.deepEqual(ledger.filter(mask),base.ledger.filter(mask));
const rated=ledger.filter(row=>row.score.points!==null);
const totals={rated:rated.length,points:rated.reduce((sum,r)=>sum+r.score.points,0),weight:rated.reduce((sum,r)=>sum+r.maximum,0)};
assert.deepEqual(totals,{rated:23,points:40,weight:100});
const coverage=Object.fromEntries(['CONFIRMED_CURRENT','PROVISIONAL'].map(status=>{
  const rows=rated.filter(row=>row.score.validity===status);
  return [status,{count:rows.length,points:rows.reduce((n,row)=>n+row.score.points,0),
    weight:rows.reduce((n,row)=>n+row.maximum,0)}];
}));
const registryPath=root+'vn30-research-consolidation/fa01-fa05-v1.0/VN30_RESEARCH_METHODOLOGY_REGISTRY_v1.2.json';
const registry=read(registryPath);
const methodEntry=registry.methods.find(m=>m.id===PUBLIC_INFORMATION_METHOD);
for(const item of [registry.predecessorRegistry,...methodEntry.approvalAndSources,...methodEntry.executables])
  assert.equal(sha(readFileSync(item.path)),item.sha256,item.path);
const output={method:PUBLIC_INFORMATION_METHOD,treasury,capital,materiality,triggers,risks,
  distribution:{history,currentDist,dist,distPacket},totals,coverage,ledger,
  evidence:{priorLedger:digest(base),treasury:digest(receipt),sourceNotes:digest(notes),methodEntry,acbiNotice:sha(readFileSync(dir+'acbi-notice.html'))},
  formalCompanyAssessment:null,formalResidualRisk:'NOT_RATED',formalLiquidity:'NOT_ASSESSED',formalStress:'NOT_ASSESSED',
  m1:'PENDING',investmentActionability:'BLOCKED',publicationAuthorized:false};
const path=dir+'ACB_PUBLIC_INFORMATION_RESULT.json';
const bytes=JSON.stringify(output,null,2)+'\n';
if(existsSync(path)) assert.equal(readFileSync(path,'utf8'),bytes);
else writeFileSync(path,bytes,{flag:'wx'});
console.log(JSON.stringify(totals));
