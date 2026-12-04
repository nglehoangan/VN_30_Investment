import { dateOnly, instant } from "@/shared/time";
import { assessPublicInformation } from "./public-information-assessment";
import { evaluateRiskGovernance, resolveRiskEffectiveScore } from "./risk-governance-research";

export const methodology = "wp6-risk-governance-research-v1.1.0";
export const amendmentSha256 = "3d0a3316ac5e468cae413c430a0b8db89013a03b96e8c6fecb96c48825f1c619";
const effectivenessGap = "RESIDUAL_CONTROL_EFFECTIVENESS_UNQUALIFIED";
const triggerKinds = ["CONTROL_OUTCOME", "CONTROL_CHANGE_OR_LAPSE", "NEW_CHANNEL_OR_EXPOSURE",
  "INCIDENT_OR_LOSS", "ENFORCEMENT_OR_ESCALATION", "RELATED_PARTY_OR_ECOSYSTEM_CHANGE",
  "SOURCE_CORRECTION", "AUTHORITY_REVOCATION", "VALIDITY_HORIZON"] as const;
type Risk = ReturnType<typeof evaluateRiskGovernance>[number];
type DirectInputs = Parameters<typeof evaluateRiskGovernance>;
type PublicInputs = Parameters<typeof assessPublicInformation>;
type Pin = string;
type Evidence = { ref: string; availableBy: string; receivedAt: string };
type ControlMapping = {
  route: "A" | "B"; historicalId: string; currentId: string;
  comparison: Record<"channel" | "population" | "exposure" | "consequence" | "scope" | "ownership", string>;
  effectiveness?: { historicalOutcome: Evidence; currentImplementation: Evidence; rationale: string };
  counterevidence: Evidence[];
};
type Scope = { ticker: string; security: string; sector: string; rubric: string; cutoff: string; purpose: string };
type Annual = {
  scope: Scope; assessment: Pin; evidence: Pin; methodology: string; executable: Pin;
  approvedAt: string; period: string; status: string; originalValidUntil?: string;
};
type Review = {
  analyst: string; reviewer: string; reviewedAt: string; validUntil: string; horizonReason: string;
  dimensions: { id: string; challenge: string; finding: string; refs: Evidence[] }[];
  blockers: { code: string; reason: string }[];
  revision: 0 | 1; previous?: Pin;
  freshnessFinding: string; controls: ControlMapping[];
  applicabilityConfidence: { total: number; rationale: string };
  adverse: string[]; monitors: { evidence: Evidence; rationale: string }[];
  triggers: Record<typeof triggerKinds[number], string>;
};
export type FreshnessRequest = {
  scope: Scope; evaluatedAt: string; manifest: Pin; executable: Pin;
  annual: Annual; review: Review; pa05: PublicInputs[1]; reasoned: PublicInputs[0]["reasoned"];
};
type TrustKind = "registration" | "execution" | "annual" | "review" | "initialReview";
/** Supplied by the governed host, never deserialized from the assessment packet.
 * lookups resolve exact, byte-verified pins from the relevant authority/receipt store.
 * Evidence lookup verifies the original source clocks, scope and observed fact type.
 */
export type FreshnessTrust = {
  digest(value: unknown): Pin;
  registeredAt(kind: TrustKind, pin: Pin): string | null;
  evidence(manifest: Pin, fact: Evidence, kind: "historicalOutcome" | "implementation" | "review", context?: {
    ticker: string; control: string; date: string;
  }): boolean;
};
const filled = (value: string) => typeof value === "string" && value.trim().length > 0;
const hash = (value: string) => /^[a-f0-9]{64}$/.test(value);

export function resolveBankRiskFreshnessCarry(
  currentInputs: DirectInputs, annualInputs: DirectInputs, request: FreshnessRequest, trust: FreshnessTrust,
  legacyCarry?: Parameters<typeof resolveRiskEffectiveScore>[2],
) {
  const { scope, annual, review, manifest, executable, evaluatedAt, pa05, reasoned } = request;
  const { digest } = trust;
  const current = evaluateRiskGovernance(...currentInputs).find(row => row.id === scope.rubric);
  const historical = evaluateRiskGovernance(...annualInputs).find(row => row.id === scope.rubric);
  if (!current || !historical) return null;
  const legacy = resolveRiskEffectiveScore(current, historical, legacyCarry);
  const reject = (gap: string) => legacy.lifecycle === "PROVISIONAL_INHERITED" ? legacy : { ...legacy, freshnessGap: gap };
  if (current.points !== null) return legacy;
  if (scope.sector !== "BANK" || scope.rubric !== "RG-RISK" || scope.purpose !== "RETROSPECTIVE_RESEARCH")
    return reject("BANK_RESEARCH_SCOPE_REQUIRED");

  const currentFreeze = currentInputs[0];
  const annualFreeze = annualInputs[0];
  const reviewEvidence = (fact: Evidence) => dateOnly(fact.availableBy) <= scope.cutoff &&
    instant(fact.receivedAt) <= review.reviewedAt && fact.availableBy <= fact.receivedAt.slice(0, 10) &&
    trust.evidence(manifest, fact, "review");
  try {
    const now = instant(evaluatedAt);
    const cutoff = dateOnly(scope.cutoff);
    const reviewedAt = instant(review.reviewedAt);
    const approvedAt = instant(annual.approvedAt);
    const validUntil = dateOnly(review.validUntil);
    const baselineDate = dateOnly(annual.scope.cutoff);
    const registration = digest({ methodology, amendmentSha256, executable });
    const registered = trust.registeredAt("registration", registration);
    const execution = digest({ scope, manifest, executable, registration });
    const granted = trust.registeredAt("execution", execution);
    if (![manifest, executable, annual.assessment, annual.evidence, annual.executable].every(hash) ||
        !registered || !granted || instant(registered) > instant(granted) || granted > now ||
        reviewedAt > now || reviewedAt < granted || cutoff > now.slice(0, 10) ||
        !filled(scope.ticker) || !filled(scope.security) || currentFreeze.ticker !== scope.ticker ||
        current.reviewCutoff !== cutoff || currentFreeze.sha256 !== manifest)
      return reject("EXACT_EXECUTION_AUTHORITY_REQUIRED");

    if (current.policyEscalationRequired || current.findings.some(finding => finding.type !== "MONITOR"))
      return reject("ADVERSE_CHANGE_OR_ESCALATION");
    const receipt = digest(annual);
    const initialReviewedAt = review.previous ?
      trust.registeredAt("initialReview", digest({ execution, receipt, review: review.previous })) : null;
    const decision = digest({ execution, receipt, current, historical, pa05, reasoned, review });
    if (trust.registeredAt("review", decision) !== reviewedAt || !filled(review.analyst) ||
        !filled(review.reviewer) || review.analyst === review.reviewer || approvedAt > reviewedAt ||
        ![0, 1].includes(review.revision) ||
        (review.revision === 0 ? review.previous !== undefined :
          !review.previous || !hash(review.previous) ||
          !initialReviewedAt || instant(initialReviewedAt) < granted || initialReviewedAt >= reviewedAt) ||
        review.dimensions.length !== 6 || !review.dimensions.every((dimension, index) =>
          dimension.id === `RV0${index + 1}` && filled(dimension.challenge) &&
          filled(dimension.finding) && dimension.refs.length > 0 && dimension.refs.every(reviewEvidence)))
      return reject("INDEPENDENT_REVIEW_BINDING_REQUIRED");

    if (pa05.cutoff !== cutoff || pa05.rubric !== scope.rubric || pa05.sector !== scope.sector)
      return reject("PA05_SCOPE_MISMATCH");
    const pa05Evidence = [...pa05.support, ...pa05.counterevidence, ...(pa05.channels ?? []).map(channel => channel.evidence),
      pa05.continuity?.review, pa05.materialReversal, pa05.observedSevereLoss, pa05.mitigationEvidence];
    const publicResult = assessPublicInformation({
      detailed: current.routes.B, methodA: current.routes.A, reasoned,
    }, pa05, ref => pa05Evidence.some(item => item?.ref === ref &&
      review.dimensions.some(dimension => dimension.refs.some(fact => fact.ref === ref && reviewEvidence(fact)))), digest);
    if (publicResult.selected && publicResult.selected.points !== null)
      return { ...legacy, points: publicResult.selected.points, currentReassessmentPoints: publicResult.selected.points,
        underlyingAssessmentCutoff: cutoff, validity: "CONFIRMED_CURRENT", lifecycle: "CURRENT_DIRECT",
        basis: "CURRENT_DIRECT_RESEARCH", selectedDirect: publicResult.selected };
    if (trust.registeredAt("annual", receipt) !== approvedAt || approvedAt > reviewedAt ||
        annual.status !== "APPROVED_RESEARCH_BASELINE" || !/^FY\d{4}$/.test(annual.period) ||
        !filled(annual.methodology) || annual.scope.ticker !== scope.ticker ||
        annual.scope.security !== scope.security || annual.scope.sector !== scope.sector ||
        annual.scope.rubric !== scope.rubric || annual.scope.purpose !== scope.purpose ||
        annualFreeze.ticker !== scope.ticker || annual.evidence !== annualFreeze.sha256 ||
        annual.assessment !== digest(historical) || historical.validity !== "CONFIRMED_CURRENT" ||
        historical.points === null || historical.basis !== "CURRENT_DIRECT_RESEARCH" ||
        historical.policyEscalationRequired || historical.reviewCutoff !== baselineDate || baselineDate >= cutoff)
      return reject("ACCEPTED_ANNUAL_BASELINE_REQUIRED");
    if (cutoff > validUntil || (annual.originalValidUntil && validUntil > dateOnly(annual.originalValidUntil)) ||
        !filled(review.horizonReason)) return reject("BASELINE_HORIZON_UNQUALIFIED");

    const routeGaps = [current.routes.A, current.routes.B].flatMap(route => route.gaps);
    if (!routeGaps.includes(effectivenessGap) ||
        routeGaps.some(gap => gap !== effectivenessGap && gap !== "ROUTE_NOT_SUPPORTED"))
      return legacy.lifecycle === "PROVISIONAL_INHERITED" ? legacy : reject("DIRECT_GAP_NOT_FRESHNESS_ONLY");
    if (current.policyEscalationRequired || current.findings.some(finding => finding.type !== "MONITOR") ||
        review.adverse.length || review.blockers.length)
      return reject("ADVERSE_CHANGE_OR_ESCALATION");

    if (!publicResult.continuedApplicability || publicResult.gaps.length)
      return reject("PA05_CONTINUED_APPLICABILITY_REQUIRED");

    const historicalChannels = historical.routes[historical.routeQualification.route ?? "A"].model?.channels ?? [];
    const required = (["A", "B"] as const).flatMap(route =>
      (current.routes[route].model?.channels ?? []).map(channel => ({ route, channel })));
    if (!required.length || review.controls.length !== required.length ||
        !filled(review.freshnessFinding) || !review.monitors.every(monitor =>
          filled(monitor.rationale) && reviewEvidence(monitor.evidence)) ||
        !Number.isInteger(review.applicabilityConfidence.total) ||
        review.applicabilityConfidence.total < 0 || review.applicabilityConfidence.total > 10 ||
        !filled(review.applicabilityConfidence.rationale) ||
        !triggerKinds.every(kind => filled(review.triggers[kind])))
      return reject("FRESHNESS_REVIEW_INCOMPLETE");

    for (const { route, channel } of required) {
      const matching = review.controls.filter(row => row.route === route && row.currentId === channel.id);
      const mapping = matching[0];
      const original = historicalChannels.find(row => row.id === mapping?.historicalId);
      if (matching.length !== 1 || !original || original.owner !== channel.owner ||
          original.consequenceType !== channel.consequenceType ||
          !(["channel","population","exposure","consequence","scope","ownership"] as const)
            .every(key => filled(mapping.comparison[key])) ||
          !mapping.counterevidence.length || !mapping.counterevidence.every(reviewEvidence))
        return reject("RISK_PERIMETER_NOT_COMPARABLE");
      const effectiveness = mapping.effectiveness;
      if (!effectiveness) continue;
      const { historicalOutcome, currentImplementation, rationale } = effectiveness;
      if (original.control.stage !== "EVIDENCED_EFFECTIVE" ||
          !["IMPLEMENTED", "EVIDENCED_EFFECTIVE"].includes(channel.control.stage) || !filled(rationale) ||
          !original.control.refs.includes(historicalOutcome.ref) ||
          !channel.control.refs.includes(currentImplementation.ref) ||
          dateOnly(currentImplementation.availableBy) <= baselineDate ||
          !reviewEvidence(currentImplementation) ||
          dateOnly(historicalOutcome.availableBy) > dateOnly(annualFreeze.informationCutoff) ||
          instant(historicalOutcome.receivedAt) > approvedAt ||
          !trust.evidence(annual.evidence, historicalOutcome, "historicalOutcome",
            { ticker: scope.ticker, control: original.id, date: baselineDate }) ||
          !trust.evidence(manifest, currentImplementation, "implementation",
            { ticker: scope.ticker, control: channel.id, date: cutoff }))
        return reject("CONTROL_CONTINUITY_OR_HISTORICAL_EFFECTIVENESS_UNQUALIFIED");
    }
    if ((["A", "B"] as const).some(route => current.routes[route].gaps.includes(effectivenessGap) &&
        !review.controls.some(mapping => mapping.route === route && mapping.effectiveness)))
      return reject("CONTROL_CONTINUITY_OR_HISTORICAL_EFFECTIVENESS_UNQUALIFIED");
    if (historicalChannels.some(channel => !review.controls.some(mapping => mapping.historicalId === channel.id)))
      return reject("RISK_PERIMETER_NOT_COMPARABLE");

    return { ...legacy, points: historical.points, validity: "PROVISIONAL",
      basis: "LATEST_VALID_HISTORICAL_ANNUAL_FRESHNESS_ONLY", lifecycle: "PROVISIONAL_INHERITED",
      underlyingAssessmentCutoff: historical.reviewCutoff, confidence: historical.confidence,
      applicabilityConfidence: review.applicabilityConfidence, direct: current,
      freshnessProvenance: { scope, annual, receipt, review, decision, pa05, publicResult,
        evaluatedAt, manifest, executable, methodology, amendmentSha256, registration, execution,
        historicalClocks: { economicCutoff: baselineDate, informationCutoff: annualFreeze.informationCutoff, approvedAt },
        currentClocks: { economicCutoff: cutoff, informationCutoff: currentFreeze.informationCutoff, reviewedAt },
        historicalBand: historical.routeQualification.researchResidualRisk, registered, granted },
      authority: { researchOnly: true, historicalPitQualified: false, formalResidualRisk: "NOT_RATED",
        formalScoringAuthorized: false, publicationAuthorized: false, rankingAuthorized: false,
        investmentActionability: "BLOCKED" },
    };
  } catch (error) {
    if (!(error instanceof TypeError)) throw error;
    return reject("INVALID_FRESHNESS_PACKET");
  }
}
