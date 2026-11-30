import { createHash } from 'node:crypto';
import { readFileSync, realpathSync } from 'node:fs';
import { createRequire } from 'node:module';
import { resolve, sep } from 'node:path';
import { pathToFileURL } from 'node:url';

const root = resolve(import.meta.dirname, '../..');
const folder = 'docs/fundamental-data-engine/fpt-capital-allocation/rej-v1.0';
const hash = bytes => createHash('sha256').update(bytes).digest('hex');
const same = (left, right) => JSON.stringify(left) === JSON.stringify(right);
function check(ok, code) { if (!ok) throw Error(code); }
function pinned(pin) {
  const path = realpathSync(resolve(root, pin.path));
  check(path.startsWith(root + sep), 'REJ_PIN_OUTSIDE_ROOT');
  const bytes = readFileSync(path);
  check(hash(bytes) === pin.sha256, 'REJ_PIN_MISMATCH: ' + pin.path);
  return bytes;
}
const doc = pin => JSON.parse(pinned(pin));
check(same(process.argv.slice(2), ['--ticker', 'FPT']), 'FPT_REJ_RESEARCH_ONLY');
const input = JSON.parse(readFileSync(resolve(root, folder, 'INPUT_PINS.json')));
const approval = doc(input.approval);
check(approval.status === 'APPROVED_RESEARCH_BASELINE' && Object.keys(approval.decisions).length === 12 &&
  same(approval.rubricSemanticScope, ['CA-REINV', 'CA-DIL']) &&
  ['formalScoringAuthorized','productionAuthorized','publicationAuthorized','investmentActionabilityAuthorized']
    .every(key => approval[key] === false) &&
  pinned(approval.ownerDirection).toString().includes('The owner explicitly approves REJ01–REJ12.'), 'REJ_AUTHORITY');
input.refs.forEach(pinned);
const baseline = doc(input.targeted);
const workflow = doc(input.targetedWorkflow);
const pilot = doc(input.pilot);
const historical = doc(input.WP7).products.annual;
const growth = doc(input.GROWTH).financialEvidence.historical;
const inventory = doc(input.inventory);
const observation = doc(input.observations);
const review = doc(input.review);
const proposed = doc(review.proposal);
const applicability = doc(input.applicability);
Object.values(inventory).forEach(pinned);
const targets = approval.rubricSemanticScope;
const firmCutoff = '2026-11-13';
check(baseline.ticker === 'FPT' && baseline.cutoff === firmCutoff &&
  baseline.aggregation.assessedPoints === 45 && baseline.aggregation.ratedWeight === 97 &&
  same(baseline.aggregation.effectiveScores, workflow.evidence.find(item => item.stage === 'SCORING').result.aggregation.effectiveScores) &&
  workflow.executionId === input.baseline.targetedExecution && workflow.queueId === input.baseline.targetedQueue &&
  pilot.executionId === input.baseline.pilotExecution && pilot.effective.points === null &&
  proposed.revision === 0 && review.revisionCount === 0, 'REJ_PREDECESSOR_OR_REVIEW_LINEAGE');

const vitestRequire = createRequire(realpathSync(resolve(root, 'node_modules/vitest/package.json')));
const viteRequire = createRequire(vitestRequire.resolve('vite/package.json'));
const { createJiti } = await import(pathToFileURL(viteRequire.resolve('jiti')).href);
const load = createJiti(import.meta.url, { alias: { '@': resolve(root, 'src') }, fsCache: false });
const { REJ, validateRej, resolveRej } = await load.import(resolve(root,'src/domain/current-scoring/reasoned-economic-judgment.ts'));
const { RUBRICS } = await load.import(resolve(root, 'src/domain/scoring/methodology.ts'));
const { fullCapitalResearchScore } = await load.import(resolve(root, 'src/domain/current-scoring/capital-allocation-research.ts'));
const { issueSensitivity, managementAllocation } = await load.import(resolve(root, 'src/domain/current-scoring/capital-allocation-targeted-evidence.ts'));
check(REJ === approval.id && REJ === proposed.methodology, 'REJ_METHODOLOGY_ID');
const years = growth.map(({ year, revenue, ebit, parentNpat, cfo, capex }, index) => {
  const prior = historical.group[index];
  check(prior.year === year && prior.cfo === cfo && prior.capex === capex &&
    prior.parentNpat === parentNpat && prior.fcf === cfo - capex, 'REJ_FINANCIAL_OPERAND_DRIFT');
  return { year, revenue, ebit, parentNpat, cfo, capex, fcf: cfo - capex, fcfPerShare: prior.groupFcfPerEquivalentClosingShare };
});
const changes = Object.fromEntries(['ebit','cfo','capex','fcf'].map(id => [id, years[3][id] / years[2][id] - 1]));
const cumulative = Object.fromEntries(['cfo','capex','fcf'].map(id => [id, years.reduce((sum, row) => sum + row[id], 0)]));
const staffExpense = observation.humanCapital.employeeCostVnd;
const proportions = transfer => ({ transfer, employeeExpense: transfer / staffExpense, revenue: transfer / years[3].revenue,
  directEbit: transfer / years[3].ebit, parentNpat: transfer / years[3].parentNpat });
const retainedAnnualEsop = pilot.periods.annual.programmeHistory;
const periods = Object.fromEntries(['annual','current'].map(period => {
  const annual = period === 'annual';
  const freeze = doc(input.freezes[period]);
  check(freeze.informationCutoff === (annual ? '2026-04-08' : firmCutoff), 'REJ_INFORMATION_WINDOW');
  pinned(freeze.retained);
  pinned(freeze.newObservations);
  const ids = Object.entries(inventory).filter(([, source]) => source.availableBy <= freeze.informationCutoff).map(([id]) => id);
  check(same(ids, freeze.evidenceIds), 'REJ_FREEZE_ELIGIBILITY');
  const eligible = ['WP7','GROWTH',...ids];
  const data = baseline.products[period];
  check(annual ? data.esop === null : data.esop !== null, 'REJ_ISSUE_PERIOD');
  const assessments = Object.fromEntries(targets.map(id => {
    const judgment = proposed.periods[period][id];
    check(judgment.rubric === id, 'REJ_PROPOSAL_RUBRIC');
    const validated = validateRej(judgment, review.periods[period][id], new Set(eligible));
    check(!validated.gaps.length, 'REJ_ASSESSMENT_INVALID: ' + validated.gaps.join(','));
    return [id, validated];
  }));
  const esop = annual ? null : data.esop;
  const economicIssue = esop && (() => {
    const { before, after, employee, managers, actualGrossLine31, issuePrice, kpi } = esop.issue;
    const issued = employee.shares + managers.shares;
    check(before + issued === after && issued * issuePrice === actualGrossLine31 &&
      esop.netProceeds === null && esop.incrementalBenefit === null, 'REJ_SHARE_AND_GROSS');
    const amounts = esop.marketRange.map(price => issueSensitivity(before, issued, price, actualGrossLine31, 0, 0).breakEvenBenefit);
    const completion = issueSensitivity(before, issued, esop.quote, actualGrossLine31, 0, 0);
    check(same(completion, esop.completion), 'REJ_TRANSFER_DRIFT');
    const allocation = managementAllocation(kpi.growth, kpi.tsr, before);
    return { issue: esop.issue, quote: esop.quote, discountToMarketReference: 1 - issuePrice / esop.quote,
      completion, managementKpi: { ...allocation, residualShares: managers.shares - allocation.nominalShares },
      proportionality: { low: proportions(amounts[0]), completion: proportions(completion.breakEvenBenefit), high: proportions(amounts[1]) },
      verifiedNetProceeds: null, verifiedIncrementalBenefits: null, proRataExcluded: pilot.periods.current.currentIssue.proRataSharesExcluded };
  })();
  const historicalCases = retainedAnnualEsop.flatMap(row => (row.sensitivities ?? [])
    .filter(scenario => scenario.grossProceedsCase).map(scenario => ({
      year: row.year, periodReference: scenario.value, ...proportions(scenario.grossProceedsCase.breakEvenBenefit),
    })));
  return [period, { informationCutoff: freeze.informationCutoff, eligible, assessments,
    portfolio: { years, changes, cumulative, group9M: data.financialContext.group9M, internationalIT: data.financialContext.internationalIT,
      operating: data.operating.map(row => ({ ...row, refs: row.eligibleRefs })) },
    dilution: { programmeHistory: retainedAnnualEsop, historicalCases, economicIssue,
      compoundedScreen: pilot.periods[period].historicalProgrammeScreen, humanCapital: data.humanCapital,
      context: pilot.periods.annual.outcome } }];
}));

const selected = Object.fromEntries(targets.map(id => {
  const accepted = period => baseline.capital[period].find(row => row.id === id);
  const effective = resolveRej(accepted('current'), accepted('annual'), periods.current.assessments[id],
    periods.annual.assessments[id], applicability[id], ref => periods.current.eligible.includes(ref));
  return [id, { ...effective, currentReassessmentPoints: periods.current.assessments[id].points,
    rationale: proposed.periods.current[id].judgment, limitations: proposed.periods.current[id].limitations }];
}));
const unaffected = rows => rows.filter(row => !targets.includes(row.id));
const effectiveScores = baseline.aggregation.effectiveScores.map(row => selected[row.id] ?? row);
const scorecard = baseline.scorecard.map(row => {
  const score = selected[row.id];
  if (!score) return row;
  return { ...row, methodology: REJ, points: score.points, validity: score.validity, band: score.band,
    route: score.routeQualification.route === 'A' ? 'REJ' : score.routeQualification.route,
    historicalPoints: score.annualPoints, latestEligiblePoints: score.annualPoints,
    historicalCutoff: score.annualPoints === null ? null : '2025-12-31', currentAssessmentPoints: score.currentReassessmentPoints,
    provisionalOrigin: score.inheritance ? score.underlyingAssessmentCutoff : null,
    underlyingPeriod: score.inheritance ? '2025-12-31' : score.points === null ? null : '2026-09-30',
    confidence: score.confidence, limitations: score.limitations, nrReason: score.points === null ? score.rationale : null };
});
check(unaffected(effectiveScores).length === 21 && same(unaffected(effectiveScores), unaffected(baseline.aggregation.effectiveScores)) &&
  same(unaffected(scorecard), unaffected(baseline.scorecard)), 'REJ_PRESERVE_OTHER_RUBRICS');
check(scorecard.length === RUBRICS.length && new Set(scorecard.map(row => row.id)).size === RUBRICS.length &&
  scorecard.every(row => RUBRICS.some(rubric => rubric.id === row.id && rubric.max === row.weight)), 'REJ_RUBRIC_REGISTRY');
const summary = rows => ({ count: rows.length, weight: rows.reduce((sum, row) => sum + row.weight, 0),
  points: rows.reduce((sum, row) => sum + (row.points ?? 0), 0) });
const rated = scorecard.filter(row => row.points !== null);
const completeResearchScore = fullCapitalResearchScore(scorecard);
const aggregation = {
  effectiveScores, assessedPoints: summary(rated).points, ratedWeight: summary(rated).weight, formalScore: null,
  completeResearchScore, ratedRubrics: rated.map(row => row.id),
  coverage: { effective: summary(rated), confirmedCurrent: summary(rated.filter(row => row.validity === 'CONFIRMED_CURRENT')),
    provisional: summary(rated.filter(row => row.validity === 'PROVISIONAL')), genuineNR: summary(scorecard.filter(row => row.points === null)),
    completedAssessments: scorecard.length },
  categories: baseline.aggregation.categories.map(category => {
    const rows = scorecard.filter(row => row.category === category.id && row.points !== null);
    const data = summary(rows);
    return { id: category.id, max: category.max, assessedPoints: data.points, ratedWeight: data.weight,
      points: data.weight === category.max ? data.points : null, includesProvisional: rows.some(row => row.validity === 'PROVISIONAL') };
  }),
};
const result = { ticker:'FPT', cutoff: firmCutoff, methodology: REJ, scope:'REAL_ISSUER_RESEARCH', predecessor: input.baseline,
  periods, selected, aggregation, scorecard, formalGates: baseline.investmentDecisionInput.gates,
  formalRankingEligible:false, investmentActionable:false, productionAuthorized:false, publicationAuthorized:false,
  comparability:'REJ versions must be labeled. Do not infer equivalence to canonical, proxy or earlier pilot semantics.' };
process.stdout.write(JSON.stringify(result,null,2) + '\n');
