import {readFileSync,writeFileSync} from 'node:fs';
import {createHash} from 'node:crypto';
import {pathToFileURL} from 'node:url';
const {loadProjectModule,verifyRef}=await import(pathToFileURL(process.cwd()+'/skills/vn30-market-price-corporate-actions/scripts/runtime.mjs'));
const {decimal:D}=await loadProjectModule('src/domain/portfolio/values.ts');
const {bankNpl,bankRatio,reportedBankCapital}=await loadProjectModule('src/domain/fundamentals/bank-contract.ts');
const {normalizeCommonEarningsReading}=await loadProjectModule('src/domain/scoring/review-analysis.ts');
const {parentCashBridge}=await loadProjectModule('src/domain/current-scoring/capital-allocation-research.ts');
const {pairedGrowth}=await loadProjectModule('src/domain/current-scoring/gq-research.ts');
const base='outputs/vn30-rollout/acceptance/mbb-2026-11-30/';
const read=path=>JSON.parse(readFileSync(path));
const pin=path=>({path,sha256:createHash('sha256').update(readFileSync(path)).digest('hex')});
const report=read(base+'MBB_PRE_WR01_DEPENDENCY_DISPOSITIONS.json');
verifyRef(report.checkpoint);
const checkpoint=read(report.checkpoint.path);
verifyRef(checkpoint.mappingReview.input);
const m=read(checkpoint.mappingReview.input.path);
verifyRef(m.financialSource.pin);
verifyRef(report.s4);
const s4=read(report.s4.path);
const cells=m.financialMapping;
const cutoff='2026-11-30';
if(checkpoint.context.request.ticker!=='MBB'||checkpoint.context.request.referenceDate!==cutoff||
  checkpoint.freezeReview.status!=='DEPENDENCIES_MAPPED_QUALIFICATION_PENDING'||Object.keys(cells).length!==55)throw Error('CHECKPOINT_SCOPE');
const acceptPath='docs/fundamental-data-engine/scoring-dataset-acceptance/2026-11-04/fy2025-item-acceptance-v1/issuers/MBB.json';
const acceptance=read(acceptPath);
const acceptedScenario=acceptance.items.find(x=>x.item==='adjusted_earnings');
const acceptedReading=acceptance.items.find(x=>x.item==='reported_numerator');
verifyRef(acceptedScenario.evidence);
verifyRef(acceptedReading.evidence);
const annual=read(acceptedScenario.evidence.path);
const reading=normalizeCommonEarningsReading(annual.reportedNumeratorEvidence);
if(reading.ticker!=='MBB'||reading.accountingCommonProfitVnd!==annual.reportedCommonReferenceVnd||
  acceptedScenario.acceptedValueVnd!==annual.prudentialWorkingCaseVnd||
  acceptedScenario.status!=='ACCEPTED_CONDITIONAL_FY2025_ANALYSIS')throw Error('ANNUAL_REPLAY');
const sources={
 Q3:{pin:m.financialSource.pin,mapping:checkpoint.mappingReview.input,sourceDate:m.financialSource.disclosureDate,qualification:'SCOPED_TRANSCRIPTION_WITH_ISSUER_DISCLOSURE_DATE; INDEPENDENT_REVIEW_PENDING'},
 FY:{pin:acceptedScenario.evidence,acceptance:pin(acceptPath),sourceDate:'2026-11-04',dateBasis:'Dated retained item acceptance already in repository',qualification:'ACCEPTED_SCOPED_FY2025_ANALYSIS'},
 S4:{pin:report.s4,sourceDate:s4.price.originalReceipt,qualification:'RETROSPECTIVE_CLOSE; CUTOFF AVAILABILITY OPEN'},
};
const notesPath='data/manual-extracted-pdf/notes/MBB.json';
const notes=read(notesPath);
function note(id,index,pages,date,scope,expectedHash,checks){
 const doc=notes.documents[index];
 if(doc.sourceHash!==expectedHash||!checks.every(([page,token])=>doc.pages[page-1].text.includes(token)))
   throw Error('NOTES_SOURCE_DRIFT:'+id);
 sources[id]={pin:pin(notesPath),sourceDate:date,scope,originalPdfHash:doc.sourceHash,
   locators:pages.map(page=>'/documents/'+index+'/pages/'+(page-1)),qualification:'RETAINED_PAGE_READING_INDEPENDENT_REVIEW_PENDING'};
}
note('FY_PARENT',0,[1,14,15],'2026-03-10','STANDALONE','04da1365db69c671006c9b793e8d9e41f9975a80f0a1aaa62a71c7f6c28e642f',
 [[1,'10 March 2026'],[14,'131.957.477'],[15,'1.830.682'],[15,'652.178'],[15,'1.197.521']]);
note('H1_PARENT',13,[1,14,15],'2026-08-06','STANDALONE','d2bf5bb59764a5881c06a5cda914f7706b9e0d6cc6be413ec7dc29e172c35436',
 [[1,'6 August 2026'],[14,'44.604.890'],[15,'2.248.913']]);
note('H1_GROUP',7,[1,14],'2026-08-06','CONSOLIDATED','60fd7aa5843a692a270c7a5fb56608d40cdfd5976592781912743ab6d13806fb',
 [[1,'6 August 2026'],[14,'23.267.772'],[14,'53.201.811']]);
note('FY_CAPITAL',16,[1,5,13,14],'2026-05-26','REGULATORY_CONSOLIDATED','96c0eb8fae45cdf12fb060ad247519bf759042921bae614bbcd7db1c6ed39d8a',
 [[1,'31/12/2025'],[5,'11.02%'],[13,'excluded from the consolidated CAR']]);
note('FY_AUDIT',11,[1,8,9],'2026-03-10','CONSOLIDATED','9853cc4909dc73ddea9907465b09d7ecdb96cf6c1627f56943f3a20d14b49f80',
 [[1,'10 March 2026'],[9,'Ý kiến của kiểm toán viên']]);
const params={};
const add=(id,value,unit,formula,refs,uses,note,source='Q3',kind='CALCULATION',method=null)=>{
 params[id]={value:typeof value==='object'?value:String(value),unit,kind,formula,refs,source,sourceDate:sources[source].sourceDate,
  economicCutoff:cutoff,informationCutoff:cutoff,qualification:'REVIEW_CANDIDATE',sourceQualification:sources[source].qualification,
  independentReviewRequired:true,uses,methods:method??Object.fromEntries(uses.map(x=>[x,checkpoint.rubrics[x].nativeOrder])),limitations:note};
};
function v(id,unit='MILLION_VND'){
 const cell=cells[id];
 if(cell.unit!==unit||!cell.period)throw Error('CELL_UNIT:'+id);
 return D(cell.value);
}
const money='MILLION_VND';
const reported='Reported figures are inputs, with economic normalization and independent review pending.';
const eq=['BQ-EQ','GQ-INC','VAL-PRIMARY','VAL-MOS','CA-PSV'];
const q='2026Q3', f='2025FY', y='2026YTD3', p='2025YTD3';
const e=period=>v('totalEquity.'+period).sub(v('minorityEquity.'+period));
for(const period of [q,f])add('parentBook.'+period,e(period).toString(),money,'total equity minus non-controlling equity',['totalEquity.'+period,'minorityEquity.'+period],eq,'Common-owner book candidate. Preferred or otherwise unavailable common capital still requires review.');
const avg=e(f).add(e(q)).div(D('2'));
add('averageParentBook9M',avg.toString(),money,'(opening parent book + September parent book)/2',['parentBook.'+f,'parentBook.'+q],eq,'Two-point average, sensitive to intra-period capital issuance.');
const earnings=v('parentNetIncome.'+y);
const yprior=v('parentNetIncome.'+p);
const fy=D(reading.accountingCommonProfitVnd).div(D('1000000'));
const adjusted=D(acceptedScenario.acceptedValueVnd).div(D('1000000'));
add('reportedParentEarnings9M',earnings.toString(),money,'Reported attributed result',['parentNetIncome.'+y],eq,reported,'Q3','FACT');
add('reportedParentProfitFY2025',fy.toString(),money,'FY2025 reported common-owner numerator, native reviewer calculation replay',['/reportedNumeratorEvidence'],eq,'FY2025 reported basis and weighted shares only. Funds were unestimated.','FY','FACT');
add('conditionalFY2025AdjustedEarnings',adjusted.toString(),money,'Reported common profit plus named retained pre-tax adjustments at full common incidence and zero tax',['/selectedPretaxAdjustments','/prudentialWorkingCaseVnd'],eq,'Accepted conditional FY2025 analysis. Full-cycle and additional funds remain unresolved.','FY','ESTIMATE');
if(!fy.add(annual.selectedPretaxAdjustments.reduce((a,x)=>a.add(D(x.pretaxVnd).div(D('1000000'))),D('0'))).eq(adjusted))throw Error('FY_ADJUSTMENT_ARITHMETIC');
add('reportedParentEarningsTTM',fy.add(earnings).sub(yprior).toString(),money,'FY2025 reported common profit + 9M26 reported parent earnings − comparative 9M25 parent earnings',['reportedParentProfitFY2025','parentNetIncome.'+y,'parentNetIncome.'+p],eq,'Calendar bridge only. Cross-document common-owner numerator policy and any distributions or fund deductions need review.');
add('reportedROE9M',earnings.div(avg).toString(),'RATIO','9M reported attributable earnings / opening-to-September average parent book',['reportedParentEarnings9M','averageParentBook9M'],eq,'Nine-month reported ratio. No annualization or sustainable-ROE claim.');
add('incrementalParentProfitYoY',earnings.sub(yprior).toString(),money,'9M26 minus 9M25 reported attributable earnings',['parentNetIncome.'+y,'parentNetIncome.'+p],['GQ-INC','CA-REINV'],'No aligned deployed capital or attribution.');
add('parentBookChange9M',e(q).sub(e(f)).toString(),money,'September minus opening parent book',['parentBook.'+q,'parentBook.'+f],['GQ-INC','CA-REINV'],'Equity movement includes multiple sources. No incremental return calculated.');
const changes=[
 ['reportedParentEarningsYoY','parentNetIncome',y,p,['BQ-RES','GQ-HIST','GQ-FWD']],
 ['reportedBasicEpsYoY','basicEPS',y,p,['GQ-HIST','CA-PSV']],
 ['netInterestIncomeYoY','netInterestIncome',y,p,['GQ-HIST','GQ-FWD','IC-CYCLE']],
 ['operatingIncomeYoY','totalOperatingIncome',y,p,['GQ-HIST','GQ-FWD']],
 ['grossLoansChangeSinceFY','grossCustomerLoans',q,f,['FH-BS','GQ-FWD','IC-POS','IC-CYCLE']],
 ['depositsChangeSinceFY','customerDeposits',q,f,['FH-LIQ','GQ-FWD','IC-POS']],
 ['issuedDebtChangeSinceFY','issuedDebtSecurities',q,f,['FH-LIQ','FH-STRESS','RG-RISK']],
 ['endingSharesChangeSinceFY','endingShares',q,f,['CA-DIL','CA-PSV']]];
for(const [id,key,a,b,uses] of changes){
 const ids=[key+'.'+a,key+'.'+b];
 const nums=ids.map(id=>v(id,cells[id].unit));
 const native=pairedGrowth([nums.map(x=>Number(x.toString()))]);
 const exact=nums[0].div(nums[1]).sub(D('1')).toString();
 if(!native||Math.abs(native.cumulative-Number(exact))>1e-10)throw Error('GROWTH_REPLAY');
 add(id,exact,'RATIO','current / matched comparator − 1, cross-checked with WP3 pairedGrowth',ids,uses,
    key==='basicEPS'?'Reported EPS on issuer comparative basis. Independent action-adjusted series still pending.':'Period comparison only. Forecast, structural attribution and persistence remain open.');
}
const qp=(id,concept)=>({id,ticker:'MBB',end:'2026-09-30',scope:'CONSOLIDATED',population:'CUSTOMER_LOANS',concept,
 value:cells[id]?.value??null,sourceHash:m.financialSource.pin.sha256,locator:cells[id]?.caption??'Q3 Note 6'});
const gross=qp('grossCustomerLoans.'+q,'GROSS_CUSTOMER_LOANS');
const npl=bankNpl([3,4,5].map(i=>qp('loanGroup'+i+'.'+q,'GROUP_'+i)),gross);
if(npl.status!=='AVAILABLE')throw Error(npl.reason);
const rr=['reserveGeneral.'+q,'reserveSpecific.'+q];
const reserve=v(rr[0]).add(v(rr[1]));
if(!reserve.eq(v('loanAllowance.'+q).neg()))throw Error('RESERVE_RECONCILIATION');
const cover=bankRatio('LLR',{...qp('reserves','CUSTOMER_LOAN_ALLOWANCE_GENERAL_PLUS_SPECIFIC'),value:reserve.toString()},
 {...qp('npl','NPL_CUSTOMER_LOANS'),value:npl.value});
if(cover.status!=='AVAILABLE')throw Error(cover.reason);
const risk=['FH-BS','FH-STRESS','RG-RISK'];
add('reportedNpl',npl.value,money,'sum of Note 5 credit groups 3 through 5',npl.operandIds,risk,'Reported population includes MBS balances within total gross loans.');
add('reportedNplRatio',npl.ratio,'RATIO','bankNpl: groups 3–5 / gross reported loans',npl.operandIds,risk,'Gross denominator includes MBS balances per Note 5. An exclude-MBS scope needs its own matching NPL population.');
add('loanReserveBridge',reserve.toString(),money,'Note 6 closing general + specific reserves',rr,risk,'Reconciles to reported allowance. Review margin-lending scope before formal use.');
add('reportedReserveCoverage',cover.value,'RATIO','bankRatio LLR: total reported allowance / reported NPL',['loanReserveBridge','reportedNpl'],risk,'Reported-population calculation. Formal reserve exclusion perimeter remains pending.');
function ratio(id,n,d,uses,note){
 add(id,v(n).div(v(d)).toString(),'RATIO',n+' / '+d,[n,d],uses,note);
}
ratio('grossLoansToDeposits','grossCustomerLoans.'+q,'customerDeposits.'+q,['FH-BS','FH-LIQ','FH-STRESS'],'Accounting coverage proxy. Regulatory LDR uses its own scope.');
ratio('interbankShareOfLiabilities','interbankFunding.'+q,'totalLiabilities.'+q,['FH-LIQ','FH-STRESS','RG-RISK'],'Reported interbank funding share.');
ratio('securitiesShareOfLiabilities','issuedDebtSecurities.'+q,'totalLiabilities.'+q,['FH-LIQ','FH-STRESS','RG-RISK'],'Reported issued-debt funding share.');
ratio('realEstateShareOfReportedGrossLoans','realEstateBusinessLoanExposure.'+q,'grossCustomerLoans.'+q,['BQ-RES','IC-CYCLE','RG-RISK'],'Issuer Note 5 real-estate business category only. Other property-linked credit can sit in different rows.');
add('cir9M',v('operatingCosts.'+y).neg().div(v('totalOperatingIncome.'+y)).toString(),'RATIO','absolute reported operating costs / operating income',['operatingCosts.'+y,'totalOperatingIncome.'+y],['GQ-FWD','FH-STRESS','IC-POS'],'Reported cost ratio. No forecast calibration.');
add('preProvisionOperatingProfit9M',v('totalOperatingIncome.'+y).add(v('operatingCosts.'+y)).toString(),money,'reported operating income plus signed operating costs',['totalOperatingIncome.'+y,'operatingCosts.'+y],['FH-STRESS','GQ-FWD'],'Pre-provision reported foundation. Provision composition and stressed capital remain open.');
const ids=['upTo1M','1To3M','3To12M'].map(x=>'maturity.'+x+'.gap');
add('netMaturityGapThrough3M',v(ids[0]).add(v(ids[1])).toString(),money,'sum of ≤1 month and 1–3 month buckets',ids.slice(0,2),['FH-LIQ','FH-STRESS','RG-RISK'],'Excludes overdue bucket. No uncommitted refinancing or liquidity survival credit.');
add('netMaturityGapThrough12M',ids.reduce((n,id)=>n.add(v(id)),D('0')).toString(),money,'sum of dated maturity gaps through 12 months',ids,['FH-LIQ','FH-STRESS','RG-RISK'],'Excludes overdue and offsets beyond 12 months. Not a behavioral stress scenario.');
add('retrospectiveRawClose',s4.price.value,'VND_PER_SHARE','Existing CaféF GiaDongCua selector x 1000',['/price'],['VAL-PRIMARY','VAL-RET','VAL-MOS'],'Retrospective receipt only, WR01 availableBy proof remains open.','S4','FACT');
const car=reportedBankCapital({metric:'CAR',value:'0.1102',method:'REPORTED',framework:'TT41_2016_BASEL_II',
 scope:'CONSOLIDATED',end:'2025-12-31',sourceHash:sources.FY_CAPITAL.originalPdfHash,locator:'Pillar 3 Table 2, physical page 5'});
if(car.status!=='AVAILABLE')throw Error(car.reason);
add('fy2025ConsolidatedCAR',car.value,'RATIO','Pillar 3 Table 2, consolidated column',['physicalPage:5'],risk,
 'Year-end historical context only. The June 2026 gate stays open and Tier 1 is not CET1.','FY_CAPITAL','FACT');
add('fy2025RegulatoryRwa','1432712699',money,'Pillar 3 Table 2, consolidated column',['physicalPage:5'],risk,
 'Retained year-end regulatory perimeter differs from accounting consolidation. No current RWA assumption.','FY_CAPITAL','FACT');
add('fy2025AuditOpinion','UNMODIFIED_REPORTED','TEXT','KPMG consolidated audit opinion on physical pages 8–9',['physicalPage:8','physicalPage:9'],
 ['RG-GOV'],'Retained text reading. Audit opinion applies to FY2025 financial statements and does not establish operating control effectiveness.','FY_AUDIT','FACT');
add('fy2025DisclosedCreditControls','THREE_LINES_AND_CREDIT_LIMIT_FRAMEWORK_DESCRIBED','TEXT','Issuer Pillar 3 credit risk disclosures',['physicalPage:5'],
 ['RG-GOV','RG-RISK'],'Described governance design. Independent effectiveness evidence remains open.','FY_CAPITAL','FACT');
const cash={cfo:131957477,capex:1436968,receipts:1197521,paid:1830682,contributions:652178};
const bridge=parentCashBridge(cash);
add('fy2025CashDividendsPaid',cash.paid,money,'Standalone cash-flow statement, cash dividends paid',['physicalPage:15'],['CA-DIST'],
 'FY2025 paid amount, without a current investment entitlement or forecast inference.','FY_PARENT','FACT');
add('fy2025ParentCashBridge',bridge.residual,money,'WP7 parentCashBridge: reported CFO − capex + receipts − paid dividends − contributions',
 ['physicalPage:14','physicalPage:15',cash],['CA-DIST','CA-REINV'],
 'Reported BANK operating cash includes lending and deposit movements. Cash bridge is arithmetic only, with recurring distributable capacity unresolved.','FY_PARENT');
add('h1ParentCashCfo','-44604890',money,'H1 reviewed standalone operating cash flow',['physicalPage:14'],['CA-DIST','BQ-CASH'],
 'Interim reported bank cash flow. A missing payment row cannot be treated as cash dividends of zero.','H1_PARENT','FACT');
add('h1ParentEquityContributions','2248913',money,'H1 reviewed standalone investments and capital contributions cash outflow',['physicalPage:15'],
 ['CA-REINV','GQ-INC'],'Observed deployment outflow. Project attribution and outcomes remain open.','H1_PARENT','FACT');
add('h1GroupOperatingCashBeforeBalanceChanges','23267772',money,'H1 consolidated CFO before operating asset and liability movements',['physicalPage:14'],
 ['BQ-CASH','FH-LIQ'],'Operating cash component only. Reported final CFO is −53,201,811 million VND.','H1_GROUP','FACT');
const refs=['BQ-EQ','VAL-PRIMARY','VAL-RET','VAL-MOS'];
const unresolved={
 normalizedAttributableEarnings:[eq,'Current one-off, credit recovery and common-owner funds reconciliation. Conditional FY2025 case is not a sustainable input.'],
 sustainableRoe:[eq,'Through-cycle normalized numerator, qualifying equity and leverage review.'],
 costOfEquity:[refs,'MBB beta and date-aligned sovereign yield, spread and Vietnam ERP. TCB coefficients are issuer-specific.'],
 incrementalCapitalReturn:[['GQ-INC','CA-REINV'],'Deployed capital, aligned normalized earnings, deployment timing and attribution.'],
 liquidResources:[['FH-LIQ','FH-STRESS'],'Eligible unencumbered resources and behavioral outflows.'],
 regulatoryCapital:[['FH-BS','FH-STRESS','RG-RISK','VAL-PRIMARY'],'Consolidated CAR/CET1 at June 30 remains unverified. No parent or March substitution.'],
 bankStressCase:[['FH-STRESS'],'Baseline capital and RWA where required, funding/credit shock calibration and executable response.'],
 forwardGrowth:[['GQ-FWD','VAL-PRIMARY','VAL-RET'],'Qualified runway, funding, deployment and adverse cases. WP3 permits 3–5 years, WP5 shareholder return uses five years.'],
 industryAndCustomers:[['IC-IND','IC-POS','IC-CYCLE','BQ-MOAT','BQ-RES'],'Matched industry denominator, customer and distribution evidence, historical cycle and transmission.'],
 governanceAndControls:[['RG-GOV','RG-RISK','RG-UNC'],'Audit, shareholder rights, effective controls, maturity sensitivity and material subsequent events.'],
 cutoffShares:[['VAL-PRIMARY','VAL-RET','VAL-MOS','CA-DIL','CA-PSV'],'Unresolved effective date and completed share count from existing S4 receipt.'],
 cutoffPriceAvailability:[['VAL-PRIMARY','VAL-RET','VAL-MOS'],'Cutoff availability for the retrospective CaféF receipt.'],
 distributionAndTreasury:[['CA-DIST','VAL-RET'],'Parent cash retention, actual paid distributions and verified treasury applicability.'],
 issueAndEntitlements:[['CA-DIL','CA-PSV','VAL-RET'],'Effective issuance, qualifying proceeds and cutoff-specific rights.'],
 forwardValuation:[['VAL-PRIMARY','VAL-RET','VAL-MOS','RG-UNC'],'Qualified common-equity forecast, sustainable ROE, discount and terminal bounds, dilution and investor entitlement.'],
};
for(const [id,[uses,reason]] of Object.entries(unresolved)) add(id,null,null,null,[],uses,reason,
  ['cutoffShares','cutoffPriceAvailability','issueAndEntitlements'].includes(id)?'S4':'Q3','UNRESOLVED');
const rubricBindings={};
for(const [key,row] of Object.entries(checkpoint.rubrics)){
 for(const item of [...row.nativeModulePins,...row.lifecycleModulePins])verifyRef(item);
 const entries=Object.keys(params).filter(id=>params[id].uses.includes(key));
 const prepared=entries.filter(id=>params[id].value!==null);
 rubricBindings[key]={canonicalStatus:row.status,preparationClassification:prepared.length?'BINDING_PREPARED_REVIEW_PENDING':'INPUT_DEPENDENCY_UNRESOLVED',
  nativeOrder:row.nativeOrder,nativeModulePins:row.nativeModulePins,lifecycleModulePins:row.lifecycleModulePins,
  parametersPrepared:prepared,unresolvedParameters:entries.filter(id=>params[id].value===null),retainedGap:report.rubrics[key].missing,
  executionBinding:'UNQUALIFIED',alternateRoutes:{status:'PENDING_SCOPED_AUTHORITY_AND_NATIVE_GAP',qualified:[]},historical:report.rubrics[key].historical};
}
const out={status:'ECONOMIC_INPUT_CANDIDATE_REVIEW_PENDING',scope:checkpoint.context.request,
 predecessor:report.checkpoint,worker:checkpoint.workerCandidate,reviewAssignment:checkpoint.reviewAssignment,sources,parameters:params,rubricBindings,
 freeze:{status:checkpoint.freezeReview.status,qualifiedSources:{},candidateSourceIds:Object.keys(sources).filter(x=>x!=='S4'),excludedSourceIds:['S4'],
 unresolvedInputsAreSources:false,approvalSubjects:[]},workersInvoked:0};
writeFileSync(process.argv[2]??base+'MBB_WR01_ECONOMIC_INPUT_CANDIDATE.json',JSON.stringify(out,null,2)+'\n',{flag:'wx'});
console.log(JSON.stringify({values:Object.fromEntries(Object.entries(params).filter(([,p])=>p.value!==null).map(([id,p])=>[id,p.value])),unresolved:Object.keys(unresolved).length,bindings:Object.values(rubricBindings).filter(r=>r.parametersPrepared.length).length},null,2));
