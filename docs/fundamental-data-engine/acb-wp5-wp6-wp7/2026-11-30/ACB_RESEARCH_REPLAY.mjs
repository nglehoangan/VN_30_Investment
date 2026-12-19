import assert from 'node:assert/strict';
import { createHash } from 'node:crypto';
import { readFileSync, realpathSync, writeFileSync, existsSync } from 'node:fs';
import { createRequire } from 'node:module';
import { resolve } from 'node:path';
import { pathToFileURL } from 'node:url';

const dir = 'docs/fundamental-data-engine/';
const out = dir + 'acb-wp5-wp6-wp7/2026-11-30/';
const wp3 = dir + 'acb-wp3-growth-quality/2026-11-30/ACB_WP3_GROWTH_QUALITY_';
const retained = dir + 'acb-full-reassessment/2026-11-30/';
const assessment = dir + 'acb-scoring-readiness/2026-11-19/assessment/';
const registry = dir + 'vn30-research-consolidation/fa01-fa05-v1.0/';
const cutoff = '2026-11-30';
const methodIds = new Set(['WP5_1.2','WP5_2.0','WP6_1.0','WP7_1.0','WP7_1.1','PUBLIC_PROXY','reasoned-economic-judgment-v1.0']);
const sha = bytes => createHash('sha256').update(bytes).digest('hex');
const read = path => JSON.parse(readFileSync(path));
const pin = path => ({ path, sha256: sha(readFileSync(path)) });
const digest = value => sha(JSON.stringify(value));
function retain(file, value) {
  const path = out + file + '.json';
  const serialized = JSON.stringify(value, null, 2) + '\n';
  if (existsSync(path)) assert.equal(readFileSync(path, 'utf8'), serialized, path);
  else writeFileSync(path, serialized, { flag: 'wx' });
  return pin(path);
}
const require = createRequire(realpathSync(resolve('node_modules/vitest/package.json')));
const vite = createRequire(require.resolve('vite/package.json'));
const { createJiti } = await import(pathToFileURL(vite.resolve('jiti')).href);
const jiti = createJiti(import.meta.url, { alias: { '@': resolve('src') }, fsCache: false });
const load = name => jiti.import(resolve('src/domain/current-scoring/' + name + '.ts'));
const { RUBRICS } = await jiti.import(resolve('src/domain/scoring/methodology.ts'));
const { evaluateAnalystValuation } = await load('valuation-research-v20');
const { shareholderIrr, returnBand } = await load('valuation-research');
const { evaluateRiskGovernance, thesisSensitivity, resolveRiskEffectiveScore } = await load('risk-governance-research');
const { assessCapitalAllocation, resolveCapitalEffective, compoundRatios } = await load('capital-allocation-research');
const { validateRej, resolveRej, REJ } = await load('reasoned-economic-judgment');

const input = read(wp3 + 'INPUT.json');
const evidence = read(wp3 + 'EVIDENCE_REGISTER.json');
const predecessors = [...evidence.protected, pin(wp3 + 'APPROVED_RESEARCH_BASELINE_v1.0.json')];
for (const p of predecessors) {
  assert.deepEqual(pin(p.path), p);
  const accepted = read(p.path);
  assert.equal(accepted.economicResearchLifecycle, 'CLOSED');
  for (const identity of [accepted.input, accepted.approvedResult, ...(accepted.executables ?? [])].filter(Boolean))
    assert.deepEqual(pin(identity.path), identity);
}
const precedentScores = read(wp3 + 'RESULT.json').cumulative.effectiveScores;
const methodsById=read(registry+'VN30_RESEARCH_METHODOLOGY_REGISTRY.json').methods
  .filter(method=>methodIds.has(method.id));
assert.equal(methodsById.length,methodIds.size);
for(const method of methodsById) for(const source of method.approvalAndSources)
  assert.deepEqual(pin(source.path),source);
const marketPath = retained + 'ACB_CAFEF_RAW_CLOSE_2026-11-30.json';
const manifest=read(retained+'ACB_SUCCESSOR_DATASET_MANIFEST.json');
const priceChange=manifest.changes.find(row=>row.item==='RAW_CLOSE');
assert.deepEqual(pin(marketPath),priceChange.raw);
assert.deepEqual([priceChange.observationDate,priceChange.unit,priceChange.admission,priceChange.originalReceivedDate],
  [cutoff,'VND_PER_SHARE','NOT_ADMITTED','2026-12-01']);
const query=new URL(priceChange.sourceUrl).searchParams;
assert.deepEqual([query.get('ExchangeType'),query.get('Symbol')],['HOSE','ACB']);
const raw = read(marketPath);
assert.equal(raw.Success, true);
assert.equal(raw.Data.Data.length, 1);
assert.deepEqual([raw.Data.Data[0].Symbol, raw.Data.Data[0].Ngay, raw.Data.Data[0].GiaDongCua], ['ACB', '30/11/2026', 19.6]);
const retainedSource = (path, publicBy, periodEnd, detail) => ({ ...pin(path), publicBy, periodEnd, detail });
const sourceSet = { ...evidence.evidence,
  close: retainedSource(marketPath, cutoff, cutoff, 'ACB / HOSE provider query, GiaDongCua in thousand VND'),
  shareReview: retainedSource(retained + 'ACB_INCREMENTAL_DATA_REFRESH_REPORT.md', cutoff, cutoff, 'Reviewed VSDC and effective November actions'),
  capitalFollowup: retainedSource(assessment + 'ACB_CA_REINV_FOLLOWUP_2026-11-21.md', '2026-11-21', '2026-09-30', 'Distinct PBT, PAT and deployment timing'),
  governanceFollowup: retainedSource(assessment + 'ACB_PUBLIC_EVIDENCE_FOLLOWUP_V12.md', '2026-11-22', '2026-09-30', 'ACBI safeguards, related-party terms and scope limits') };
const historicalRefs = ['fy2022', 'fy2023', 'fy2024', 'fy2025', 'fyCapital', 'annualIR'];
const allRefs = [...historicalRefs, 'q3', 'h1Capital', 'ir', 'credit', 'close', 'shareReview', 'capitalFollowup', 'governanceFollowup'];
for (const key of allRefs) assert.equal(pin(sourceSet[key].path).sha256, sourceSet[key].sha256);
const windows = ['FY2025', 'CURRENT'].map(name => {
  const current = name === 'CURRENT';
  const at = current ? cutoff : input.cases['GQ-HIST'].baseline.economicCutoff;
  const info = current ? cutoff : input.historicalEligibility.informationCutoff ?? '2026-10-19';
  const refs = current ? allRefs : historicalRefs;
  const anchors = input.forecastAnchors[current ? '2026' : 'FY2025'];
  const sources = Object.fromEntries(refs.map(key => [key, { ...sourceSet[key], classification: 'FACT',
    scope: key === 'close' ? 'ACB ordinary share' : 'Source-specific; regulatory capital and accounting equity tracked separately',
    units: key === 'close' ? 'thousand VND per share' : 'As specified in source and pinned model inputs' }]));
  for (const [key, source] of Object.entries(sources))
    assert(source.periodEnd <= source.publicBy && source.publicBy <= info, key);
  const freeze = retain('ACB_SHARED_FREEZE_' + name, { ticker: 'ACB', exchange: 'HOSE', sector: 'BANK',
    economicCutoff: at, informationCutoff: info, sources, predecessors,
    market: current ? { price: 19600, field: 'GiaDongCua', pointer: '/Data/Data/0/GiaDongCua', shares: anchors.shares,
      scope: 'ISOLATED_RESEARCH_ONLY', admittedObservation: false } : { price: null, shares: anchors.shares,
      missing: 'Approved historical exact valuation-date raw-close and comparable as-of entitlement bridge' },
    methodology: [pin(registry + 'VN30_METHODOLOGY_PRECEDENCE_AND_CONFLICT_REGISTER.md'),
      pin(registry + 'VN30_RESEARCH_METHODOLOGY_REGISTRY.json')] });
  return { current, name, at, info, refs, sources, anchors, freeze };
});

const pkg = ['ACB_WP5_VALUATION', 'ACB_WP6_RISK_GOVERNANCE', 'ACB_WP7_CAPITAL_ALLOCATION'];
const code = names => names.map(name => pin('src/domain/current-scoring/' + name + '.ts'));
const band = (id, points) => RUBRICS.find(x => x.id === id).bands.find(b => points >= b.min && points <= b.max).label;
const vals = ['VAL-PRIMARY', 'VAL-RET', 'VAL-MOS'];
function model(window) {
  const { anchors: a } = window;
  const bvps = a.startEquity * 1e9 / a.shares;
  const settings = [
    { ke: .17, g: .03, terminalRoe: .10, name: 'Bear' },
    { ke: .15, g: .045, terminalRoe: .14, name: 'Base' },
    { ke: .14, g: .055, terminalRoe: .165, name: 'Bull' },
  ];
  return settings.map((s, i) => {
    const p = input.forecastAssumptions[i];
    let equity = a.startEquity, loans = a.startLoans, deposits = a.startDeposits;
    let rwa = a.startRwa, capitalSensitivity = a.startRegCapital;
    const years = [];
    for (let year = 1; year <= 5; year++) {
      const open = equity;
      const internalBuffer = .105;
      const atScale = scale => {
        const endingLoans = loans * (1 + p.loanGrowth * scale);
        const averageLoans = (loans + endingLoans) / 2;
        const nii = averageLoans / p.loanShareOfEarningAssets * p.nim;
        const earnings = (nii * (1 + p.nonInterestShareOfNII) * (1 - p.cir) -
          averageLoans * p.creditCost) * (1 - input.forecastConstants.taxRate) *
          (1 - input.forecastConstants.commonEarningsAdjustment);
        const endingRwa = rwa * (1 + p.rwaGrowth * scale);
        return {endingLoans,earnings,endingRwa};
      };
      const feasible = row => capitalSensitivity + .5 * row.earnings >= row.endingRwa * internalBuffer;
      let scale=1;
      if (!feasible(atScale(1))) {
        let low=0, high=1;
        assert(feasible(atScale(low)), 'Zero expansion cannot support modeled capital buffer');
        for(let i=0;i<50;i++){
          const mid=(low+high)/2;
          if(feasible(atScale(mid))) low=mid;
          else high=mid;
        }
        scale=low;
      }
      const {endingLoans,earnings,endingRwa}=atScale(scale);
      rwa=endingRwa;
      const cash = Math.max(0, Math.min(earnings * p.payout,
        earnings - Math.max(0, (rwa * internalBuffer - capitalSensitivity) / .5)));
      equity += earnings - cash;
      capitalSensitivity += .5 * (earnings - cash);
      deposits *= 1 + p.depositGrowth;
      loans = endingLoans;
      years.push({ year, modelGrowthScale:scale, open, earnings, roe: earnings / open, equity, bvps: equity * 1e9 / a.shares,
        eps: earnings * 1e9 / a.shares, cashDps: cash * 1e9 / a.shares, rwa, loans, deposits,
        staticCAR: a.startRegCapital / rwa, recognizedRetentionCAR: capitalSensitivity / rwa,
        residual: (earnings - s.ke * open) * 1e9 / a.shares });
    }
    assert(s.ke > s.g && s.terminalRoe > s.g);
    const end = years.at(-1);
    const exitPB = (s.terminalRoe - s.g) / (s.ke - s.g);
    const term = end.bvps * (s.terminalRoe - s.ke) / (s.ke - s.g);
    const intrinsic = bvps + years.reduce((v, y) => v + y.residual / (1+s.ke)**y.year, 0) + term / (1+s.ke)**5;
    const normalizedEps = years[0].eps;
    const projection = { eps: normalizedEps, growth: (end.eps / normalizedEps)**.2 - 1,
      payout: 0, dilution: 0, exitMultiple: end.bvps * exitPB / end.eps };
    return { ...s, operating: p, terminalRetention: s.g / s.terminalRoe, bvps, intrinsic,
      justifiedPBValue: bvps * exitPB, years, terminalShareProceeds: end.bvps * exitPB, projection,
      capitalAnchorDate: a.capitalAsOf, dividendPolicy: 'Zero credit in return; modeled cash sensitivity in clean surplus',
      cashWithDistributions: years.map(y => y.cashDps) };
  });
}
function cashFlowIrr(price, distributions, terminal) {
  let low=-.99999, high=2;
  for(let i=0;i<100;i++){
    const rate=(low+high)/2;
    const pv=distributions.reduce((v,d,index)=>v+(d+(index===4?terminal:0))/(1+rate)**(index+1),0);
    if(pv>price) low=rate;
    else high=rate;
  }
  return (low+high)/2;
}
const valRuns = windows.map(w => {
  const cases = model(w);
  const [bear, base, bull] = cases;
  const refs = w.current ? ['q3','h1Capital','credit','shareReview','close'] : ['fy2025','fyCapital','annualIR'];
  const market = { ticker: 'ACB', exchange: 'HOSE', date: w.at, price: w.current ? 19600 : null,
    shares: w.anchors.shares, evidence: 'RETAINED_RAW_CLOSE', rawField: 'GiaDongCua',
    verifiedPrice: w.current, verifiedShares: true, shareBasis: 'Ordinary shares, existing holder entitlement' };
  const scenarios = { downside: bear.projection, base: base.projection, upside: bull.projection };
  const irr = w.current ? shareholderIrr(market.price, scenarios.base) : null;
  const ratio = base.intrinsic / market.price;
  const mos = w.current ? (bear.intrinsic - market.price) / bear.intrinsic : null;
  const ideas = { 'VAL-PRIMARY': { points: ratio < .7 ? 1 : ratio < .85 ? 2 : ratio < .95 ? 3 : ratio <= 1.08 ? 4 : 5,
      rationale: 'Representative residual income compared with observable price; justified P/B cross-check and wide bear/bull range.' },
    'VAL-RET': { points: irr === null ? 0 : Math.min(returnBand(irr).min, 6),
      rationale: 'Five-year terminal equity proceeds with zero credited distributions using normalized earnings growth.' },
    'VAL-MOS': { points: mos < 0 ? 0 : mos < .1 ? 1 : 2, rationale: 'Adverse credit/funding bridge and capital constraint control conservatism.' } };
  const range = key => [Math.min(...cases.map(c => c.projection[key])), Math.max(...cases.map(c => c.projection[key]))];
  const dependencies = { cash_basis: [base.bvps, 'VND/share'], discount_rate: [[bear.ke,bull.ke].sort((a,b)=>a-b),'ratio'],
    terminal_growth: [[bear.g,bull.g],'ratio'], normalized_eps: [range('eps'),'VND/share'],
    growth: [range('growth'),'ratio'], dilution: [0,'ratio'], exit_pe: [range('exitMultiple'),'multiple'] };
  const estimates = Object.entries(dependencies).map(([id,[value,unit]]) => ({ id, value, unit, refs,
    cutoff: w.at, period: w.current ? '2026-09-30' : '2025-12-31', classification: 'ANALYST_ESTIMATE', fresh: true,
    rubrics: vals, models: vals, scope: 'Consolidated BANK common equity; H1 capital separately dated',
    rationale: 'WP3 operating anchors and credit/capital sensitivities', derivation: 'Five-year scenario bridge',
    materiality: 'Residual earnings and exit multiple change with ROE and Ke', downside: 'Lower NIM and higher credit cost',
    counterevidence: 'Historical ROE dropped and new capital productivity weakened', sensitivity: 'Joint bear/base/bull',
    commonDependency: 'Normalized profitability and capital constraints', limitations: 'Headroom sensitivities are not available capital',
    alternatives: 'Zero distribution credit and static regulatory capital', historicalAnchor: 'FY2022–FY2025 ROE and audited balances', externalAnchor: null }));
  const models = Object.fromEntries(vals.map(id => [id, { id, rubric: id, route: 'A', cutoff: w.at, method: 'RESIDUAL_INCOME',
    dependencies: Object.keys(dependencies), qualifiedScope: true, impairmentReviewed: true, maximumSupported: false,
    valueRange: cases.map(c => c.intrinsic), conservativeValue: bear.intrinsic, scenarios, dividendCredit: 'ZERO_CREDIT',
    crossCheck: { rubric: id, model: id, status: 'RESOLVED', refs, reason: 'Justified P/B uses same terminal ROE, growth and equity cost.' },
    counterevidence: { refs, disposition: 'BOUNDED_LIMITATION', rationale: 'Funding and RWA growth may absorb retention; compare static capital and recognized retention.' },
    proposal: w.current ? { ...ideas[id], band: band(id, ideas[id].points), basisPrice: market.price, basisShares: market.shares,
      higher: 'The conservative case and capital sensitivity preclude credit for favorable outcomes.',
      lower: 'Recognize the independently modeled representative cash economics where supported.', strongerEvidence: false } : undefined }]));
  const initial = { ticker: 'ACB', cutoff: w.at, freeze: w.freeze.sha256, revision: 0, market,
    terminal: (Number(w.at.slice(0,4))+5) + w.at.slice(4), estimates, models,
    confidence: { dimensions: [2,1,1,1,1], rationale: 'Retained financial anchors with analyst market-multiple and prudential assumptions' },
    returnBasis: { shareBasis: market.shareBasis, proRataNeutral: true, noDoubleDilution: true,
      terminalExtension: 'Five-year scenarios extend WP3 under explicitly unchanged operating assumptions.', cashTiming: 'Annual; zero credited.', refs } };
  if (w.current) {
    const support = { status:'QUALIFIED', refs, rationale:'Dated WP2 and WP3 anchors and calculated WP5 scenario assumptions' };
    const factors = cases.map(c=>c.projection.exitMultiple/(market.price/c.projection.eps));
    const boundedDependencies=Object.fromEntries([
      ...Object.keys(dependencies), 'foundation','entitlement','distribution','relative_multiple','terminal_stub','funding_downside'
    ].map(key=>[key,{...support,material:true}]));
    for (const [key,bounds] of Object.entries({
      growth:range('growth'),dilution:[0,0],distribution:[0,0],
      relative_multiple:[Math.min(...factors,1),Math.max(...factors,1)],terminal_stub:[1,1]
    })) boundedDependencies[key].bounds=bounds;
    boundedDependencies.funding_downside={...boundedDependencies.funding_downside,status:'UNBOUNDED',
      rationale:'Independent funding disruption and executable response cannot be bounded by the retained WP2 contract'};
    initial.boundedReturn={issuer:'ACB',cutoff:w.at,informationCutoff:w.info,model:'VAL-RET',terminal:initial.terminal,
      marketPrice:market.price,shares:market.shares,shareBasis:market.shareBasis,distribution:'ZERO_CREDIT',
      dependencies:boundedDependencies,
      uncertainty:{...support,complete:false,boundaryLogic:'Joint projected outcomes and no rerating',
        coherence:'Linked earnings and exit value under the same equity bridge',
        excluded:[{scenario:'severe simultaneous funding interruption',reason:'Executable funding options unverified',material:true}]},
      counter:{...support,materialContradiction:false},
      investorEntitlement:{comparableBasis:true,noDoubleDilution:true,rationale:'Cash and proportional actions separately mapped'},
      paths:[...cases.map((c,i)=>({id:c.name,role:['LOWER','INTERIOR','UPPER'][i],
        years:Array.from({length:5},()=>({growth:c.projection.growth,dilution:0})),
        multipleFactor:factors[i],equivalentDps:[0,0,0,0,0],terminalFactor:1})),
        {id:'No rerating',role:'INTERIOR',years:Array.from({length:5},()=>({growth:base.projection.growth,dilution:0})),
          multipleFactor:1,equivalentDps:[0,0,0,0,0],terminalFactor:1}],
      proposal:null};
  }
  const proposalPin = retain(pkg[0] + '_PROPOSAL_' + w.name, initial);
  const challenges = ['Compare ROE decay and earnings normalization','Independent exact forecast optional','Check deposit and loan growth, NIM and cost',
    'Separate accounting equity and capital recognition; Ke above g','Review credit downside and static CAR','Retain weak incremental productivity and funding pressure'];
  const finalReview = { proposal: digest(initial), freeze: w.freeze.sha256, revision: 0,
    assessments: Object.fromEntries(vals.map(id => [id, { disposition: 'ACCEPTED_WITH_LIMITATIONS', dependencies: models[id].dependencies,
      limits: 'Research model only. Historical price remains unavailable. No regulatory capital or dividend certification.',
      dimensions: challenges.map((challenge,i) => ({id:'RV0'+(i+1),challenge,refs:i===1?[]:refs,
        verdict:i===1?'OPTIONAL_ABSENT':i>=4?'LIMITATION':'SUPPORTED',materiality:'Could change relative valuation or return band',
        effect:['ROE decay embedded','No third-party anchor required','Cost and funding pressures retained','Terminal identities reconciled','Joint uncertainty quantified','No capital certification'][i]})),
      blockers: [] }])) };
  const reviewPin = retain(pkg[0] + '_REVIEW_' + w.name, finalReview);
  const baseline = { ticker:'ACB', exchange:'HOSE', sector:'BANK',cutoff:w.at,market,assumptions:[],routes:{A:{},B:{}},
    modelFresh:true,financialChange:false,corporateAction:false,confidence:initial.confidence };
  const runValuation = (proposal, review) => evaluateAnalystValuation(baseline,
    {freeze:w.freeze.sha256,initial:proposal,initialReview:review,finalReview:review},digest,key=>w.refs.includes(key));
  let rows, boundedAttempt=null;
  try {
    rows=runValuation(initial,finalReview);
  } catch (error) {
    if (!initial.boundedReturn || !(error instanceof TypeError) ||
        !error.message.includes('counterevidence') || !error.stack.includes('evaluateBoundedReturn')) throw error;
    boundedAttempt={status:'IMPLEMENTATION_BLOCKED',predicate:'WP5 v1.1 B-route adverse scan dereferences undefined VAL-RET',
      economicDependency:'Independently defensible severe joint funding downside and response cannot be bounded'};
    const {boundedReturn,...ordinary}=initial;
    const ordinaryReview={...finalReview,proposal:digest(ordinary)};
    retain(pkg[0]+'_ORDINARY_PROPOSAL_'+w.name,ordinary);
    retain(pkg[0]+'_ORDINARY_REVIEW_'+w.name,ordinaryReview);
    rows=runValuation(ordinary,ordinaryReview);
  }
  const irrs = w.current ? cases.map(c => ({ name:c.name,
    zeroDividendIrr:shareholderIrr(market.price,c.projection),
    modeledDpsIrr:cashFlowIrr(market.price,c.cashWithDistributions,c.terminalShareProceeds) })) : null;
  return { name:w.name, cases, scenarios, baseline, rows, proposalPin, reviewPin, irrs,boundedAttempt,
    zeroCreditNoRerating:w.current?shareholderIrr(market.price,{...scenarios.base,exitMultiple:market.price/scenarios.base.eps}):null,
    noReratingPB:w.current?(base.years.at(-1).bvps/base.bvps)**.2-1:null };
});
const riskNames = ['RG-GOV','RG-RISK','RG-UNC'];
const capitalNames = ['CA-REINV','CA-DIST','CA-DIL','CA-PSV'];
const topics = (id, refs) => Object.fromEntries(RUBRICS.find(r=>r.id===id).topics.map(topic=>[topic,refs]));
const known = w => (source,pointer) => Object.values(w.sources).some(f=>f.path===source) && pointer.length>0;
const fact = (w,id,key,pointer,detail,kind,evidence='PRIMARY') => ({
  id,source:w.sources[key].path,pointer,publicBy:w.sources[key].publicBy,detail,kind,evidence,
  classification:'FACT',state:'OBSERVED',topic:kind
});
function linkedReview(initial, rows, key) {
  return {proposal:digest(initial),freeze:initial.freeze,revision:0,[key]:rows};
}
function reviewRows(records) {
  const prompts = ['Historical comparability','Optional external anchor','Economic transmission','Scope and ownership',
    'Conservative range','Counterevidence'];
  return Object.fromEntries(Object.entries(records).map(([id,{findings,refs,blocker}])=>[id,{
    disposition:blocker?'REJECTED':'ACCEPTED_WITH_LIMITATIONS',limits:findings[5],
    dimensions:prompts.map((challenge,i)=>({id:'RV0'+(i+1),challenge,finding:findings[i],refs:i===1?[]:refs})),
    blockers:blocker?[{code:'RB03',dependency:id,reason:blocker,finding:blocker}]:[]
  }]));
}
const riskRuns = windows.map((w,index) => {
  const valuation = valRuns[index];
  const facts = [
    fact(w,'audit','fy2025','Auditor report','FY2025 financial statements audited; opinion relates to reporting scope','AUDITOR'),
    fact(w,'governance','annualIR','Governance and subsidiary sections','Board and supervisory structure and related-party disclosure retained','GOVERNANCE'),
    fact(w,'variability','fy2025','Income statement and EPS note','FY2025 reported EPS 3,022 versus restated 3,191; loss provisions and EPS sensitivity','OBSERVED_VARIABILITY'),
  ];
  if(w.current) facts.push(fact(w,'rpt','governanceFollowup','RG-GOV/RG-RISK rows',
    'Resolution 4490 approved dealings; actual recusal, price review and exposures unverified','RELATED_PARTY','RETAINED_REVIEW'));
  const govRefs=w.current?['audit','governance','rpt']:['audit','governance'];
  const riskRefs=w.current?['rpt','governance']:['governance'];
  const thesisRefs=['variability'];
  const field = (id,points,refs,rationale,counterevidence,limits) => ({
    route:'A',points,band:band(id,points),topics:topics(id,refs),rationale,counterevidence,limits,
    higher:'Transaction-specific control results or tighter independently supported uncertainty would be needed.',
    lower:'Retained affirmative reporting and performance evidence does not establish a severe failure.',
    confidence:[2,1,1,1,1],confidenceRationale:'Dated public sources and explicit limits on implementation or forecast evidence',
    materialContradiction:false
  });
  const gov=field('RG-GOV',2,govRefs,'Mixed governance profile: audited reporting and disclosure mechanisms with bounded minority outcome verification.',
    w.current?'4490 establishes approval mechanism. Price fairness, independent review and operative recusal are unverified.':'Audited reporting and board controls are bounded to the historical scope.',
    'Review assesses disclosure and mechanism; fairness is unverified.');
  gov.topics={disclosure:['audit','governance'],auditor:['audit'],related_parties:['audit','governance'],minority:['governance']};
  if(w.current) gov.topics.related_parties.push('rpt');
  const risk=field('RG-RISK',2,riskRefs,'Test controlled risk class against observable related-party control operation.',
    'Execution and control outcomes are unverified. Missing information does not establish loss.','Separate FH credit and liquidity consequences.');
  risk.researchStatus=risk.band;
  risk.channels=[{id:'CONFLICT_PRICING',exposure:'ACB common shareholders',trigger:'Non-arm’s-length related-party terms',
    transmission:'Pricing or fee transfer to counterparty',loss:'Direct conflict-linked transfer distinct from credit and funding modeled in FH',
    owner:'RG-RISK',priorTreatment:'FH models credit and funding only; governance disclosure credited under RG-GOV',
    consequenceType:'RELATED_PARTY_VALUE_TRANSFER',control:{stage:w.current?'IMPLEMENTED':'UNKNOWN',refs:riskRefs,
      through:w.at,detail:'Observable approval mechanism',effectiveness:'Transaction-specific outcome unverified'},
    remaining:'Gross and net exposure, terms and realized control results unverified',severity:'Unbounded by retained terms',
    plausibility:'Plausible channel; no loss event asserted',horizon:'During transaction and renewal',materiality:'Could change residual classification',
    counterevidence:'Approval and disclosure exist',distinct:true,refs:riskRefs,conclusion:'Do not infer effectiveness',
    reviewerDisposition:'Track exact exposure and safeguards'}];
  const uncertainty=field('RG-UNC',0,thesisRefs,'High scenario dispersion across economically linked earnings, credit and terminal assumptions.',
    'Low IRR by itself is not the classification; joint positive scenario remains viable.',
    'Model uncertainty differs from analyst confidence; assumptions are estimates.');
  uncertainty.thesis={classification:'HIGH',observedVariability:'FY2025 adjusted EPS fell even as equity increased.',
    refs:thesisRefs,shared:['Normalized common earnings','Terminal ROE and capital cost','Credit costs and retention'],
    scenarioCoherence:'Joint NIM, credit, RWA and price-to-book scenarios use the WP5 residual income bridge',
    rangeJustification:'WP3 scenarios with explicit equity cost, terminal economics and prudential sensitivity',artificialRange:false};
  const marketUsable=valuation.rows.some(x=>x.id==='VAL-RET'&&x.points!==null);
  const sensitivity=thesisSensitivity(marketUsable?valuation.baseline.market.price:0,valuation.scenarios);
  const initial={ticker:'ACB',cutoff:w.at,freeze:w.freeze.sha256,revision:0,
    candidates:{'RG-GOV':{A:gov},'RG-RISK':{A:risk},'RG-UNC':{A:uncertainty}}};
  const proposalPin=retain(pkg[1]+'_PROPOSAL_'+w.name,initial);
  const finalReview=linkedReview(initial,reviewRows({
    'RG-GOV':{refs:govRefs,findings:['Audited history anchors scope','No external parity claim','Disclosure supports a bounded band',
      'Related-party terms and minority safeguards separately tracked','Absence of documented events is no clean bill',w.current?'4490 approval does not establish transaction fairness':'Annual governance mechanisms leave minority outcomes uncertain']},
    'RG-RISK':{refs:riskRefs,findings:['No realized transfer verified','Independent loss probability unavailable','Only conflict pricing isolated',
      'No duplicate credit or funding charge','Class cannot be supported by mechanism alone','Control outcome and exposure not established']},
    'RG-UNC':{refs:thesisRefs,findings:['EPS variability observed','External forecast optional','Spread tests investment-thesis sensitivity',
      'Shared WP5 model','Scenario range is coherent','Historical price dependency carried explicitly']}
  }),'rubrics');
  const reviewPin=retain(pkg[1]+'_REVIEW_'+w.name,finalReview);
  const freeze={ticker:'ACB',cutoff:w.at,informationCutoff:w.info,sha256:w.freeze.sha256,facts};
  const rows=evaluateRiskGovernance(freeze,{initial,initialReview:finalReview,finalReview},sensitivity,digest,known(w));
  const excludedChannels = {
    creditAndFunding:'Existing WP2 consequences; excluded from residual-risk scoring',
    compliance:'Separate from transaction approval; no distinct dated loss channel established in retained packet',
    cyberAndOperations:'No distinct operating loss or dated control-effectiveness record established in retained packet',
    concentration:'No independently measured residual issuer-specific exposure outside WP2 in retained packet'
  };
  return {name:w.name,freeze,excludedChannels,sensitivity,proposalPin,reviewPin,rows};
});

const actions=[
  {before:3377435094,after:3884050358,rate:.15,cash:1000},
  {before:3884050358,after:4466657912,rate:.15,cash:1000},
  {before:4466657912,after:5136656599,rate:.15,cash:1000},
  {before:5136656599,after:5804421957,rate:.13,cash:700}
];
const capitalRuns = windows.map(w => {
  const refs=w.current?['annual','current']:['annual'];
  const actionsInWindow=actions.slice(0,w.current?4:3);
  assert.equal(actionsInWindow.at(-1).after,w.anchors.shares);
  for (const a of actionsInWindow) assert(Math.abs(a.after-a.before*(1+a.rate))<1);
  const facts=[
    fact(w,'annual','annualIR','ACBA operating review and FY2025 governance','ACBA 505bn capital and 168bn audited pretax profit; new operating activities reported','DEPLOYMENT'),
    fact(w,'earnings','fy2025','EPS and equity disclosures','Audited earnings, equity and EPS; prior windows paired within reports','PER_SHARE')
  ];
  if(w.current) facts.push(fact(w,'current','capitalFollowup','ACBA and ACBS sections',
    'ACBA 2,505bn H1 balance; ACBS 634bn 9M PAT, down 13.8%; H1 PBT bridge conflict','OUTCOME','RETAINED_REVIEW'));
  const knownRefs=new Set(facts.map(f=>f.id));
  const row=(route,id,points,criteria,rationale,counterevidence,limitation,other={})=>({
    route,points,band:points===null?null:band(id,points),criteria,topics:topics(id,[...refs,'earnings']),
    rationale,counterevidence,limitation,reopening:'New dated deployment, distribution, action or earnings disclosures',
    confidence:[2,1,1,1,1],overlapResolved:true,...other
  });
  const eps=compoundRatios(input.annualEPSPairs.map(([a,b])=>a/b));
  const models={
    'CA-REINV':{
      B:row('B','CA-REINV',null,{identifiedDecisions:true,deployedResources:!w.current,outcomeLinkage:false},
        'ACBA activities and audited outcome observed; detailed marginal capital return unavailable','ACBS 9M weakening constrains current attribution',
        'Commissioning and comparable same-period outcomes missing.'),
      PROXY:row('PROXY','CA-REINV',null,{identifiedDecisions:true,outcomeLinkage:false},'PX04 tested before REJ',
        'Capital balance and aggregate outcome lack matching deployment timing','No independent corroboration of incremental scope.')
    },
    'CA-DIST':{A:row('A','CA-DIST',null,{paidVsAnnounced:true,retentionEconomics:true,buybackDisposition:false,resilience:false},
      'Cash rights and stock distributions distinguish retained economic capital from par value.',
      'Positive payout history and potential regulatory capital headroom under some scenarios.',
      'Cash paid reconciliation and eligible parent distribution capacity and buyback disposition incomplete.')},
    'CA-DIL':{
      B:row('B','CA-DIL',null,{authoritativeTerms:true,entitlementAligned:true,materialEventCoverage:true},'Proportional rights reconcile',
        'Account rounding and exact completeness differ from aggregate arithmetic','Full transaction-level offsets/benefit evidence unavailable.'),
      PROXY:row('PROXY','CA-DIL',null,{actionsComparable:true},'PX05 attempted before REJ',
        'Proportional ownership bridge does not prove all detailed transfer outcomes','PX05 exact proceeds/transfer applicability unqualified.')
    },
    'CA-PSV':{A:row('A','CA-PSV',0,{actionsComparable:true,cycleReviewed:true,scopeComparable:true,distinctPerShareCrossCheck:true},
      'Chained reported EPS rises from FY2022, but normalized earnings fell from FY2023 and modeled value plus distributions changes sign across credit costs.',
      'Book value and distributions improve; recent adjusted EPS recovery does not establish cycle-wide compounding.',
      'Fixed-share series is a diagnostic; normalized compounding beyond the observed cycle remains uncertain.')}
  };
  const initial={ticker:'ACB',cutoff:w.at,freeze:w.freeze.sha256,revision:0,models};
  const proposalPin=retain(pkg[2]+'_PROPOSAL_'+w.name,initial);
  const dispositions={
    'CA-REINV':{refs,findings:['FY2025 ACBA evidence is separate from current ACBS results','Outcome attribution bounded','Operating data matters more than commitment',
      'Distinguish PAT and PBT','Retain capital timing limits','Recent ACBS profit declined']},
    'CA-DIST':{refs,findings:['Cash and stock rights separated','External anchor optional','Need parent capacity and actual payment',
      'Accounting equity differs from regulatory capital','Use WP2 and WP5 as sensitivities','Positive distributions alone do not establish discipline']},
    'CA-DIL':{refs,findings:['Proportional rights bridge reconciles','External anchor optional','Pro-rata issuance need not transfer ownership',
      'Separate mechanical share count from value','Rounding and unreviewed actions bounded','Revisit non-proportional issuance']},
    'CA-PSV':{refs,findings:['Published restated EPS pairs chained','External anchor optional','BVPS and earnings differ',
      'Normalized earnings and dividends comparable on action basis','Sensitivity changes sign','FY2022 starting point more favorable']}
  };
  const finalReview=linkedReview(initial,reviewRows(dispositions),'rows');
  const freeze={ticker:'ACB',sector:'BANK',cutoff:w.at,informationCutoff:w.info,sha256:w.freeze.sha256,facts};
  const rows=assessCapitalAllocation(freeze,{initial,initialReview:finalReview,finalReview},digest,known(w));
  const rejRecords=Object.fromEntries(['CA-REINV','CA-DIL'].map(id=>{
    const dilution=id==='CA-DIL';
    const statement=(statement,keys=refs)=>({statement,refs:keys});
    const dependency='ACBA operating-capital timing and current subsidiary outcome bridge';
    const missing=!dilution&&w.current;
    const judgment={methodology:REJ,rubric:id,
      band:dilution?'REASONABLE_ECONOMIC_DISCIPLINE':missing?null:'PORTFOLIO_REASONABLE_MIXED',
      judgment:dilution?'Observed share issuance reconciles to proportional distributions without an aggregate non-proportional transfer.':
        'FY2025 ACBA deployed balance, activity launch and operating outcome provide a bounded portfolio relationship.',
      facts:[statement(dilution?'Retained year-end counts and proportional distributions':'ACBA year-end deployed balance and operating activities')],
      calculations:[statement(dilution?'Observed share change reconciles to proportional rate within one share':'505bn year-end balance and 168bn audited PBT are separate measures; no implied return ratio.')],
      estimates:[],support:missing?[]:[statement(dilution?'Aggregate holder entitlement unchanged by proportional issuance.':'Observed rollout of operating activities and positive outcomes support a mixed profile.')],
      counterevidence:[statement(dilution?'Account-level rounding and unobserved events limit the conclusion.':'Current ACBS PAT down 13.8%; ACBA additional deployment not yet linked to comparable results.')],
      limitations:dilution?'No exact economic neutrality or benefit guarantee.':'No incremental ACBA return attribution; weaker capital productivity independently recorded in WP3.',
      dependency:missing?dependency:null,whyNoBand:missing?'Neither positive nor destructive current capital economics established.':null,
      confidence:[2,1,1,1,1]};
    if(!w.current&&!dilution) judgment.counterevidence=[statement('Reported operating profit does not isolate incremental return on the contributed capital.')];
    const review={disposition:missing?'RETAIN_NR':'ACCEPTED_WITH_LIMITATIONS',
      checks:Object.fromEntries(dispositions[id].findings.map((value,i)=>['RV0'+(i+1),statement(value)])),
      blockers:missing?[{code:'RB03',challenge:'Current portfolio needs observed timing and outcomes',requirement:dependency,
        defect:'H1 balance and 9M result windows do not establish deployment maturity or outcome relationship',
        effectOnBand:'Current mixed or weak band could change',alternative:'FY2025 relationship tested via bounded applicability'}]:[]};
    return [id,{judgment,review,result:validateRej(judgment,review,knownRefs)}];
  }));
  const reviewPin=retain(pkg[2]+'_REVIEW_'+w.name,finalReview);
  const rejPin=retain(pkg[2]+'_REJ_'+w.name,rejRecords);
  return {name:w.name,freeze,rows,proposalPin,reviewPin,rejPin,rejRecords,actionsInWindow,eps};
});

const results=[
  valRuns[1].rows.map(current=>{
    const historical=valRuns[0].rows.find(row=>row.id===current.id);
    return {id:current.id,historical,current,effective:current};
  }),
  riskRuns[1].rows.map(current=>{
    const historical=riskRuns[0].rows.find(row=>row.id===current.id);
    return {id:current.id,historical,current,effective:resolveRiskEffectiveScore(current,historical)};
  }),
  capitalRuns[1].rows.map(current=>{
    const historical=capitalRuns[0].rows.find(row=>row.id===current.id);
    const active=capitalRuns[1].rejRecords[current.id]?.result;
    const annual=capitalRuns[0].rejRecords[current.id]?.result;
    if(!active) return {id:current.id,historical,current,effective:resolveCapitalEffective(current,historical)};
    const apply={status:current.id==='CA-REINV'?'MATERIAL_REVIEW_PENDING':'UPDATE_PENDING',
      reviewedAt:cutoff,reviewThrough:cutoff,validUntil:cutoff,refs:['annual','current'],
      rationale:'FY2025 ACBA operating relationship remains historical; incomplete later deployment linkage prevents reaffirmation.',
      applicable:current.id==='CA-REINV',events:current.id==='CA-REINV'?[{date:cutoff,ref:'current',
        impact:'UNRESOLVED',reason:'Incremental deployment and current subsidiary outcome relationship unqualified'}]:[]};
    const effective=resolveRej(current,historical,active,annual,apply,ref=>['annual','current','earnings'].includes(ref));
    return {id:current.id,historical:{...historical,points:effective.annualPoints,rej:annual},
      current:{...current,points:effective.currentReassessmentPoints,rej:active},effective};
  }),
];
const grouped=[valRuns,riskRuns,capitalRuns];
const methods=[
  code(['valuation-research','valuation-research-v11','valuation-research-v12','valuation-research-v20']),
  code(['risk-governance-research']),
  code(['capital-allocation-research','capital-allocation-bounded','public-proxy-review','reasoned-economic-judgment'])
];
for(let i=0;i<pkg.length;i++){
  const evidencePin=retain(pkg[i]+'_EVIDENCE_REGISTER',{sharedFreezes:windows.map(w=>w.freeze),predecessors,
    executables:methods[i],methodology:methodsById.filter(method=>method.id.startsWith('WP'+(i+5)) || i===2 && !method.id.startsWith('WP')),dependencies:i===1?['WP5 current research valuation and sensitivity']:i===2?['WP2 approved','WP3 approved','WP5 capital sensitivities']:[]});
  const inputPin=retain(pkg[i]+'_INPUT',{evidence:evidencePin,windows:grouped[i].map(({name,proposalPin,reviewPin,rejPin,freeze})=>({
    name,proposalPin,reviewPin,...(rejPin?{rejPin}:{}),freeze:freeze?.sha256??windows.find(w=>w.name===name).freeze.sha256
  }))});
  retain(pkg[i]+'_RESULT',{ticker:'ACB',scope:'ISOLATED_RESEARCH_ONLY',cutoff,input:inputPin,
    rows:results[i].map(row=>({...row,latestValidPoints:row.current.points??row.historical.points})),
    calculations:grouped[i].map(({name,cases,sensitivity,actionsInWindow,eps,zeroCreditNoRerating,noReratingPB,irrs,boundedAttempt,excludedChannels})=>({
      name,cases,sensitivity,actionsInWindow,eps,zeroCreditNoRerating,noReratingPB,irrs,boundedAttempt,excludedChannels
    }))});
}
const all=[...precedentScores.map(p=>p.score),...results.flat().map(r=>r.effective)];
assert.equal(new Set(all.map(x=>x.id)).size,17);
const coverage=Object.fromEntries(['CONFIRMED_CURRENT','PROVISIONAL','N/R'].map(validity=>{
  const rows=all.filter(x=>x.validity===validity);
  return [validity,{count:rows.length,points:rows.reduce((v,r)=>v+(r.points??0),0),
    weight:rows.reduce((v,r)=>v+(r.points===null?0:RUBRICS.find(c=>c.id===r.id).max),0)}];
}));
const receipt={ticker:'ACB',cutoff,predecessorScores:precedentScores,coverage,
  rows:results.flat().map(({id,historical,current,effective})=>({id,historical:historical.points,current:current.points,
    effective:effective.points,validity:effective.validity,confidence:effective.confidence?.total??null,
    route:effective.routeQualification.route,methodology:effective.methodology??effective.routeQualification.methodology??null})),
  unresolvedCoverage:{historicalMarket:['VAL-PRIMARY','VAL-RET','VAL-MOS','RG-UNC'],
    currentEconomic:['RG-RISK','CA-DIST'],currentProvisionalCarry:['CA-REINV']},
  outOfScope:RUBRICS.filter(x=>!all.some(y=>y.id===x.id)).map(x=>x.id),officialTotal:null,
  formalScoring:'PENDING_BANK_ADMISSION_EXACT_BINDING_AND_AUTHORITY',publication:false,m1:'PENDING',
  investmentActionability:'BLOCKED',formalResidualRisk:'NOT_RATED',
  formalLiquidityAdequacy:'NOT_ASSESSED',formalStressSurvivability:'NOT_ASSESSED'};
retain('ACB_CONSOLIDATED_RESEARCH_RESULT',receipt);
console.log(JSON.stringify({coverage,rows:receipt.rows}));
