import { WP5_V3 } from "./forecast-policy";
import { RUBRICS } from "@/domain/scoring/methodology";
import { valuationIds, type Assumption } from "@/domain/current-scoring/valuation-research";
import { evaluateBoundedReturn, type BoundedReturn } from "./valuation-research-v12";
import { evaluateValuationV11, type ValuationReviewV11 } from "./valuation-research-v11";

export const VAL_V20_METHODOLOGY = "wp5-value-investing-analysis-v2.0.0";
export const WP5_FEASIBILITY_AMENDMENT = "b1eb70563e9000db0ae8b9719257df90cd98a438b785de368e497e7e8fecb7bd";
type Id = typeof valuationIds[number];
type Estimate = Omit<Assumption, "qualification" | "classification"> & {
  classification: "ANALYST_ESTIMATE"; alternatives: string; historicalAnchor: string; externalAnchor: string | null;
};
type Model = NonNullable<ValuationReviewV11["routes"]["A"][Id]>;
type Proposal = {
  freeze: string; revision: 0 | 1; previousProposal?: string;
  cutoff: string; ticker: string; terminal: string;
  market: ValuationReviewV11["market"];
  confidence: ValuationReviewV11["confidence"];
  estimates: Estimate[];
  returnBasis?: {
    shareBasis: string; proRataNeutral: boolean; noDoubleDilution: boolean;
    terminalExtension: string; cashTiming: string; refs: string[];
  };
  boundedReturn?: BoundedReturn;
  feasibilityAmendment?: string;
  models: ValuationReviewV11["routes"]["A"];
  provisionalForecast?: { amendment: string; rows: Partial<Record<Id, Partial<Record<"A" | "B", ForecastRoute>>>> };
};
type Dimension = {
  id: string; challenge: string; effect: string; materiality: string; refs: string[];
  verdict: "SUPPORTED" | "LIMITATION" | "OPTIONAL_ABSENT" | "BLOCKING";
};
type Assessment = {
  disposition: "ACCEPTED" | "ACCEPTED_WITH_LIMITATIONS" | "REVISION_REQUIRED" | "REJECTED";
  dimensions: Dimension[]; limits: string; dependencies: string[];
  provisionalForecast?: ForecastReview;
  blockers: { code: string; dependency: string; detail: string; simplerModel: string; range: string }[];
};
type Review = {
  proposal: string; freeze: string; revision: 0 | 1;
  assessments: Record<Id, Assessment>;
};
export type AnalystValuationPacket = {
  forecastContext?: ForecastContext;
  freeze: string; initial: Proposal; initialReview: Review; revision?: Proposal; finalReview: Review;
};
const dimensions = ["RV01", "RV02", "RV03", "RV04", "RV05", "RV06"];
const isRetainedOperand = (row: Assumption) => row.classification === "FACT" || row.classification === "DERIVED";
const filled = (fields: string[]) => fields.every(field => typeof field === "string" && field.trim().length > 0);

export function evaluateAnalystValuation(baseline: ValuationReviewV11, packet: AnalystValuationPacket,
  digest: (product: unknown) => string, usable: (ref: string, cutoff: string) => boolean, synthetic = false) {
  return runValuation(baseline, packet, digest, usable, synthetic, false);
}

export function proposeAnalystValuation(baseline: ValuationReviewV11, initial: Proposal, freeze: string,
  digest: (product: unknown) => string, usable: (ref: string, cutoff: string) => boolean) {
  return runValuation(baseline, {initial, freeze}, digest, usable, false, true)
    .map(proposal => ({ ...proposal, status: "PROPOSED_ONLY" as const }));
}

function runValuation(baseline: ValuationReviewV11,
  packet: Pick<AnalystValuationPacket, "initial" | "freeze" | "forecastContext"> & Partial<AnalystValuationPacket>,
  digest: (product: unknown) => string, usable: (ref: string, cutoff: string) => boolean,
  synthetic: boolean, proposalOnly: boolean) {
  const { initial, initialReview, finalReview, revision, freeze } = packet;
  const proposal = revision ?? initial;
  const feasibility = proposal.feasibilityAmendment === WP5_FEASIBILITY_AMENDMENT;
  const { cutoff, market } = baseline;
  const proposalBound = (product: Proposal, review?: Review) =>
    product.ticker === baseline.ticker && product.cutoff === cutoff &&
    product.freeze === freeze && (proposalOnly || (!!review && review.freeze === freeze &&
    review.proposal === digest(product) && review.revision === product.revision &&
    Object.keys(review.assessments).length === valuationIds.length)) &&
    JSON.stringify(product.market) === JSON.stringify(market);
  const revisionsRequired = valuationIds.filter(id => initialReview?.assessments[id]?.disposition === "REVISION_REQUIRED");
  const terminal = new Date(cutoff + "T00:00:00Z");
  terminal.setUTCFullYear(terminal.getUTCFullYear() + 5);
  const common = [
    ...(proposal.feasibilityAmendment !== initial.feasibilityAmendment ||
      (proposal.feasibilityAmendment !== undefined && !feasibility) ? ["WP5_FEASIBILITY_AMENDMENT_UNBOUND"] : []),
    ...(!/^[a-f0-9]{64}$/.test(freeze) || !proposalBound(initial, initialReview) || !proposalBound(proposal, finalReview) ?
      ["DATA_FREEZE_OR_PROPOSAL_REVIEW_BINDING"] : []),
    ...(initial.revision !== 0 || initial.previousProposal ||
      (revision ? revision.revision !== 1 || revision.previousProposal !== digest(initial) || !revisionsRequired.length
        : revisionsRequired.length > 0 || JSON.stringify(initialReview) !== JSON.stringify(finalReview)) ?
      ["ONE_REVISION_CONTRACT"] : []),
    ...(!Number.isFinite(terminal.getTime()) || terminal.toISOString().slice(0, 10) !== proposal.terminal ?
      ["FIVE_YEAR_HORIZON_REQUIRED"] : []),
    ...(valuationIds.some(id => {
      const ids = proposal.estimates.filter(row => row.rubrics.includes(id)).map(row => row.id);
      return new Set(ids).size !== ids.length;
    }) ||
      proposal.estimates.some(row => baseline.assumptions.some(source => source.id === row.id && isRetainedOperand(source) &&
        source.rubrics.some(rubric => row.rubrics.includes(rubric)))) ?
      ["DUPLICATE_ESTIMATE_OR_FACT_OVERRIDE"] : []),
  ];
  const assessed = (review: Review | undefined, product: Proposal, id: Id, initialPass: boolean) => {
    const entry = review?.assessments[id];
    const dependencies = [...new Set([...(product.models[id]?.dependencies ?? []),
      ...Object.values(product.provisionalForecast?.rows[id] ?? {}).flatMap(row => row?.model?.dependencies ?? [])])];
    if (!entry || !filled([entry.limits]) || entry.dimensions.length !== dimensions.length ||
      new Set(entry.dependencies).size !== entry.dependencies.length ||
      dependencies.length !== entry.dependencies.length || dependencies.some(key => !entry.dependencies.includes(key)) ||
      !["ACCEPTED", "ACCEPTED_WITH_LIMITATIONS", "REVISION_REQUIRED", "REJECTED"].includes(entry.disposition) ||
      dimensions.some(key => !entry.dimensions.some(row => row.id === key)) ||
      entry.dimensions.some(row => !filled([row.challenge, row.effect, row.materiality]) ||
        !["SUPPORTED", "LIMITATION", "OPTIONAL_ABSENT", "BLOCKING"].includes(row.verdict) ||
        (row.verdict === "OPTIONAL_ABSENT" ? row.id !== "RV02" || row.refs.length !== 0 :
          !row.refs.length || !row.refs.every(ref => usable(ref, cutoff))) ||
        (row.verdict === "BLOCKING" && !entry.blockers.length)) ||
      entry.blockers.some(row => !/^RB0[1-5]$/.test(row.code) ||
        !entry.dependencies.includes(row.dependency) || !filled([row.dependency, row.detail, row.simplerModel, row.range])))
      return ["REASONABLENESS_REVIEW_INCOMPLETE"];
    if (initialPass && ["REVISION_REQUIRED", "REJECTED"].includes(entry.disposition) && entry.blockers.length)
      return [];
    if (!["ACCEPTED", "ACCEPTED_WITH_LIMITATIONS"].includes(entry.disposition) || entry.blockers.length ||
      (entry.disposition === "ACCEPTED_WITH_LIMITATIONS" && !entry.dimensions.some(row => row.verdict === "LIMITATION")) ||
      entry.dimensions.some(row => row.verdict === "BLOCKING"))
      return ["REASONABLENESS_REVIEW_BLOCKS", ...entry.blockers.map(row => row.code + ":" + row.dependency)];
    return [];
  };
  return valuationIds.map(id => {
    const m: Model | undefined = proposal.models[id];
    const provisional = proposal.provisionalForecast?.rows[id];
    const estimateIds = new Set(proposal.estimates.filter(row => row.rubrics.includes(id)).map(row => row.id));
    const estimates = proposal.estimates.filter(row => row.rubrics.includes(id));
    const validEstimates = estimates.every(row => row.classification === "ANALYST_ESTIMATE" && row.cutoff === cutoff &&
      filled([row.alternatives, row.historicalAnchor]) && (row.externalAnchor === null || usable(row.externalAnchor, cutoff)));
    const changedWithoutReview = revision && !revisionsRequired.includes(id) &&
      (JSON.stringify(initial.models[id]) !== JSON.stringify(m) ||
        JSON.stringify(initial.provisionalForecast?.rows[id]) !== JSON.stringify(provisional) ||
        (id === "VAL-RET" && JSON.stringify(initial.boundedReturn) !== JSON.stringify(proposal.boundedReturn)) ||
        JSON.stringify(initial.estimates.filter(row => row.rubrics.includes(id))) !== JSON.stringify(estimates));
    const returnBasis = proposal.returnBasis;
    const invalidReturnBasis = id === "VAL-RET" && (!returnBasis || returnBasis.shareBasis !== market.shareBasis ||
      !returnBasis.proRataNeutral || !returnBasis.noDoubleDilution || !filled([returnBasis.terminalExtension, returnBasis.cashTiming]) ||
      !returnBasis.refs.length || !returnBasis.refs.every(ref => usable(ref, cutoff)));
    const reviewGaps = [...common, ...(proposalOnly ? [] : [...assessed(initialReview, initial, id, true), ...assessed(finalReview, proposal, id, false)]),
      ...(changedWithoutReview ? ["UNREQUESTED_MODEL_REVISION"] : []),
      ...(invalidReturnBasis ? ["INVESTOR_ENTITLEMENT_OR_TERMINAL_BASIS_UNQUALIFIED"] : [])];
    const methodGaps = [...reviewGaps, ...(!validEstimates ? ["ANALYST_ESTIMATE_LINEAGE"] : [])];
    const gaps = [...methodGaps,
      ...(!m || !m.dependencies.every(key => estimateIds.has(key) ||
        baseline.assumptions.some(row => row.id === key && isRetainedOperand(row) && row.rubrics.includes(id))) ? ["MODEL_DEPENDENCIES_UNBOUND"] : []),
      ...(m?.method === "NORMALIZED_EARNINGS" && (m.valueRange || m.conservativeValue !== undefined) ?
        ["NORMALIZED_EARNINGS_OUTPUT_MUST_BE_CALCULATED"] : [])];
    const converted: Assumption[] = estimates.map(row => ({ ...row, classification: "ESTIMATE",
      qualification: typeof row.value === "number" ? "QUALIFIED_ESTIMATE" : "BOUNDED_ESTIMATE" }));
    const qualified = !gaps.length ? m : undefined;
    const candidate = { ...baseline, confidence: proposal.confidence,
      assumptions: [...baseline.assumptions.filter(row => !estimateIds.has(row.id)), ...converted],
      routes: { B: {}, A: { [id]: qualified } } };
    const a = evaluateValuationV11(candidate, usable, synthetic, feasibility).find(row => row.id === id)!;
    const b = evaluateValuationV11({ ...baseline, routes: { A: {}, B: baseline.routes.B } },
      usable, synthetic, feasibility).find(row => row.id === id)!;
    const detailed = reviewGaps.length ? { ...b.routes.B, points: null, band: null,
      gaps: [...b.routes.B.gaps, ...reviewGaps] } : b.routes.B;
    const detailedReturn = baseline.routes.B["VAL-RET"];
    // Carry detailed counterevidence into the fallback. Method B is selected
    // above on its own inputs, so Method A estimates cannot qualify it here.
    // BR05 binds its own dependencies, including every dependency declared by
    // its model. A point-return estimate is not a second source requirement.
    const bounded = id === "VAL-RET" && detailed.points === null && !methodGaps.length && m && proposal.boundedReturn ?
      evaluateBoundedReturn({ ...baseline, confidence: proposal.confidence, routes: { A: { [id]: m }, B: {
        ...baseline.routes.B,
        ...(detailedReturn ? { "VAL-RET": { ...detailedReturn, proposal: undefined } } : {}),
      } } }, proposal.boundedReturn, usable, synthetic, feasibility) : null;
    const fallback = bounded && a.points === null && bounded.points !== null ? bounded : a;
    const adverseCheck = evaluateValuationV11({ ...baseline,
      routes: { B: baseline.routes.B, A: { [id]: qualified } } }, usable, synthetic).find(row => row.id === id)!.routes.A;
    const veto = adverseCheck.adverseVeto;
    const selected = detailed.points !== null ? b : fallback;
    const chosen = veto && detailed.points === null ? { ...a, points: null, validity: "N/R", basis: null,
      routeQualification: { ...a.routeQualification, route: null, model: null } } : selected;
    const forecast = chosen.points === null && provisional ? validateProvisionalForecast(
      id, provisional, baseline, candidate, usable, synthetic, digest,
      finalReview?.assessments[id]?.disposition === "ACCEPTED_WITH_LIMITATIONS"
        ? finalReview.assessments[id].provisionalForecast : undefined, packet.forecastContext, proposalOnly,
      [...gaps.filter(gap => gap !== "MODEL_DEPENDENCIES_UNBOUND"),
        ...(proposal.provisionalForecast?.amendment !== WP5_PROVISIONAL_AMENDMENT ? ["PROVISIONAL_AMENDMENT_UNBOUND"] : []),
        ...(veto || bounded?.boundedReturn.adverseVeto ? ["MATERIAL_COMMON_DEPENDENCY_ADVERSE_VETO"] : [])], feasibility,
    ) : undefined;
    const acceptedForecast = forecast?.status === "PROVISIONAL";
    return { ...chosen,
      ...(forecast ? { provisionalForecast: forecast } : {}),
      ...(acceptedForecast ? { points: forecast.points, validity: "PROVISIONAL" as const, basis: forecast.basis } : {}),
      financialPeriod: estimates[0]?.period ?? chosen.financialPeriod,
      routeQualification: { ...chosen.routeQualification,
        methodology: (m?.analystForecast || bounded && proposal.boundedReturn?.analystForecast) ? WP5_V3 : feasibility ? "wp5-historical-valuation-feasibility-v2.2.0" : VAL_V20_METHODOLOGY, freeze,
        ...(acceptedForecast ? { route: forecast.route } : {}),
        proposal: finalReview?.proposal ?? digest(initial), disposition: finalReview?.assessments[id]?.disposition ?? null },
      routes: { B: detailed, A: { ...fallback.routes.A, adverseVeto: veto,
        ...(veto ? { points: null, band: null } : {}),
        ...(bounded ? { boundedReturn: bounded.boundedReturn } : {}),
        gaps: [...fallback.routes.A.gaps, ...(fallback === bounded ? methodGaps : gaps),
          ...(veto ? ["MATERIAL_COMMON_DEPENDENCY_ADVERSE_VETO"] : [])] } },
    };
  });
}

export const WP5_PROVISIONAL_AMENDMENT = "7111a3b50c07907aca026019854fa4168b2826d0c40fc17fd189ba13666ac589";
export type ForecastRoute = {
  model: Model;
  boundedReturn?: BoundedReturn;
  selection: {
    reference: string; rationale: string; alternatives: string; counterevidence: string;
    uncertainty: string; fullQualificationGap: string; refs: string[];
    plausibleBands: string[]; confidence: "HIGH" | "MEDIUM" | "LOW";
  };
  applicability: {
    expiresOn: string; forecastThrough: string; annualCutoff: string;
    evidenceExpiresOn?: string; triggers: string[];
  };
};
export type ForecastReview = { candidate: string; disposition: "ACCEPTED_WITH_LIMITATIONS"; reviewedOn: string };
export type ForecastContext = { asOf: string; materialInvalidation: boolean };
const isoDay = (s: string) => {
  const timestamp = Date.parse(s);
  return /^\d{4}-\d{2}-\d{2}$/.test(s) && Number.isFinite(timestamp) && new Date(timestamp).toISOString().slice(0, 10) === s;
};

export function validateProvisionalForecast(
  id: Id, proposals: Partial<Record<"A" | "B", ForecastRoute>>,
  baseline: ValuationReviewV11, fallback: ValuationReviewV11,
  usable: (ref: string, cutoff: string) => boolean, synthetic: boolean,
  digest: (candidate: unknown) => string, review: ForecastReview | undefined,
  context: ForecastContext | undefined, proposalOnly: boolean, eligibilityGaps: readonly string[], feasibility = false,
) {
  const { cutoff } = baseline;
  const anniversary = new Date(cutoff + "T00:00:00Z");
  anniversary.setUTCFullYear(anniversary.getUTCFullYear() + 1);
  const max = Number.isFinite(anniversary.valueOf()) ? anniversary.toISOString().slice(0, 10) : "";
  const rubric = RUBRICS.find(row => row.id === id)!;
  const gaps: string[] = [...eligibilityGaps];
  for (const route of ["B", "A"] as const) {
    const candidate = proposals[route];
    if (!candidate) continue;
    const { selection: d, applicability: t, model } = candidate;
    const reject = (reason: string) => gaps.push(route + ":" + reason);
    if (!d || !t || !model || !filled([d.reference, d.rationale, d.alternatives, d.counterevidence,
      d.uncertainty, d.fullQualificationGap]) ||
      !Array.isArray(d.refs) || !d.refs.length || !d.refs.every(ref => usable(ref, cutoff)) ||
      !Array.isArray(d.plausibleBands) || !d.plausibleBands.includes(
        (candidate.boundedReturn?.proposal ?? model.proposal)?.band ?? "") ||
      d.plausibleBands.some(label => !rubric.bands.some(band => band.label === label)) ||
      !["HIGH", "MEDIUM", "LOW"].includes(d.confidence) ||
      Object.keys(d).some(key => !["reference", "rationale", "alternatives", "counterevidence", "uncertainty",
        "fullQualificationGap", "refs", "plausibleBands", "confidence"].includes(key))) {
      reject("REFERENCE_SCENARIO_UNQUALIFIED");
      continue;
    }
    const limits = [max, t.forecastThrough, t.annualCutoff, ...(t.evidenceExpiresOn ? [t.evidenceExpiresOn] : [])];
    if (!isoDay(t.expiresOn) || t.expiresOn <= cutoff || limits.some(day => !isoDay(day) || t.expiresOn > day) ||
      !Array.isArray(t.triggers) || !t.triggers.length || !filled(t.triggers)) {
      reject("FORECAST_APPLICABILITY_UNQUALIFIED");
      continue;
    }
    if (eligibilityGaps.length) continue;
    const data = route === "B" ? baseline : fallback;
    const detailedCandidates = [...Object.values(baseline.routes.B), proposals.B?.model];
    const detailed = detailedCandidates.some(b => b?.cutoff === cutoff && b.route === "B" &&
      ["INVALIDATED", "MATERIAL_CONTRADICTION"].includes(b.counterevidence.disposition) &&
      !!b.counterevidence.commonDependency && model.dependencies.includes(b.counterevidence.commonDependency) &&
      filled([b.counterevidence.rationale]) && b.counterevidence.refs.length > 0 &&
      b.counterevidence.refs.every(ref => usable(ref, cutoff)));
    if (detailed) {
      reject("MATERIAL_COMMON_DEPENDENCY_ADVERSE_VETO");
      continue;
    }
    const input = { ...data, routes: {
      B: route === "B" ? { [id]: model } : baseline.routes.B,
      A: route === "A" ? { [id]: model } : {},
    } };
    const native = evaluateValuationV11(input, usable, synthetic, feasibility).find(row => row.id === id)!;
    const bounded = id === "VAL-RET" && route === "A" && native.routes.A.points === null && candidate.boundedReturn
      ? evaluateBoundedReturn(input, candidate.boundedReturn, usable, synthetic, feasibility) : undefined;
    const checked = bounded?.routes.A ?? native.routes[route];
    if (bounded?.boundedReturn.adverseVeto) {
      reject("MATERIAL_COMMON_DEPENDENCY_ADVERSE_VETO");
      continue;
    }
    if (checked.points === null) {
      gaps.push(...checked.gaps.map(gap => route + ":" + gap));
      continue;
    }
    const boundedContraction = bounded?.boundedReturn.paths.some(path => path.multipleFactor < 1);
    if (id === "VAL-RET" && !boundedContraction && (checked.downside === null || checked.noRerating === null ||
      !(model.returnForm === "SCALE_FREE_ZERO_CREDIT"
        ? (model.scaleFree?.downside.multipleFactor ?? 1) < 1
        : model.scenarios && model.scenarios.downside.exitMultiple < model.scenarios.base.exitMultiple))) {
      reject("ADVERSE_EXIT_CONTRACTION_UNQUALIFIED");
      continue;
    }
    const candidateHash = digest(candidate);
    if (!proposalOnly && (!review || review.candidate !== candidateHash || review.disposition !== "ACCEPTED_WITH_LIMITATIONS" ||
      !isoDay(review.reviewedOn) || review.reviewedOn < cutoff || !context || !isoDay(context.asOf) ||
      context.asOf < review.reviewedOn || context.asOf > t.expiresOn || context.materialInvalidation !== false)) {
      // The first economically qualified route requires its own review; a missing
      // review does not authorize switching to a lower-precedence route.
      reject("PROVISIONAL_REVIEW_OR_APPLICABILITY_UNQUALIFIED");
      break;
    }
    return { status: proposalOnly ? "PROPOSED_ONLY" as const : "PROVISIONAL" as const, points: checked.points,
      band: checked.band, route, candidateHash, confidence: d.confidence, expiresOn: t.expiresOn,
      basis: "CURRENT_PROVISIONAL_FORECAST" as const, gaps, formalScore: null, rankingEligible: false,
      investmentActionable: false };
  }
  return { status: "OPEN" as const, points: null, gaps };
}

/** Compare comparable successor actuals without editing the source forecast. */
export function reconcileValuationForecast(
  forecast: { proposalHash: string; asOf: string; periodEnd: string; metric: string; unit: string; basis: string; estimate: number },
  actual: { availableBy: string; periodEnd: string; metric: string; unit: string; basis: string; value: number; ref: string },
  successor: { cutoff: string; assessmentHash: string; explanation: string },
  usable: (ref: string, cutoff: string) => boolean,
) {
  if (![forecast.asOf, forecast.periodEnd, actual.availableBy, successor.cutoff].every(isoDay) ||
      forecast.periodEnd <= forecast.asOf || actual.periodEnd !== forecast.periodEnd ||
      actual.availableBy < actual.periodEnd || actual.availableBy > successor.cutoff ||
      successor.cutoff <= forecast.asOf ||
      actual.metric !== forecast.metric || actual.unit !== forecast.unit || actual.basis !== forecast.basis ||
      !filled([actual.ref, actual.metric, actual.unit, actual.basis, successor.explanation]) ||
      !usable(actual.ref, successor.cutoff) ||
      ![forecast.proposalHash, successor.assessmentHash].every(hash => /^[a-f0-9]{64}$/.test(hash)) ||
      forecast.proposalHash === successor.assessmentHash ||
      ![forecast.estimate, actual.value].every(Number.isFinite)) return null;
  return { forecast: { ...forecast }, actual: { ...actual }, successor: { ...successor },
    error: actual.value - forecast.estimate };
}
