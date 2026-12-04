import { dateOnly, instant, vietnamBusinessDate } from "@/shared/time";
import { retainedNoLater, retainedPublicBy, retainedAfterCutoff, governanceClock, type RetentionClock } from "./annual-retention-clock";
import { assessPublicInformation } from "./public-information-assessment";
import type { evaluateRiskGovernance } from "./risk-governance-research";

export const methodology = "vn30-annual-baseline-continuity-v1.1.0";
export const amendmentSha256 = "ccd1d8655e712461816c4ec3a53933eed79320068898df48c5ae4b8f13a14534";
export const triggerKinds = ["CONTROL_OUTCOME", "CONTROL_CHANGE_OR_LAPSE", "NEW_CHANNEL_OR_EXPOSURE",
  "INCIDENT_OR_LOSS", "ENFORCEMENT_OR_ESCALATION", "RELATED_PARTY_OR_ECOSYSTEM_CHANGE",
  "SOURCE_CORRECTION", "AUTHORITY_REVOCATION", "VALIDITY_HORIZON"] as const;
type Risk = ReturnType<typeof evaluateRiskGovernance>[number];
type PA05 = Parameters<typeof assessPublicInformation>[1];
type Scope = { ticker: string; security: string; sector: string; rubric: string; cutoff: string; purpose: string };
type Evidence = { ref: string; issued: RetentionClock; received: RetentionClock };
type Annual = {
  scope: Scope; assessment: Risk; evidence: string; methodology: string; executable: string;
  approval: RetentionClock; informationCutoff: string; period: string; validUntil?: string;
};
type Route = { route: "B" | "A" | "REASONED" | "PUBLIC_INFORMATION"; points: number | null; gaps: string[];
  escalation: boolean };
type Change = {
  channel: string; exposure: string; mechanism: string; consequence: string; bandImpact: string;
  disposition: "UNCHANGED" | "MONITOR_BOUNDED" | "REASSESS" | "SUSPEND"; refs: string[];
};
type DisclosureFinding = {
  route: Route["route"]; code: string;
  basis: "NEWER_DISCLOSURE_ONLY" | "ACCEPTED_LIMITATION_UNCHANGED";
  rationale: string;
};
type Continuity = { rationale: string; refs: string[] } & (
  { basis: "SCOPED_EVIDENCE_JUDGMENT" } |
  { basis: "CONTROL_SPECIFIC_EVIDENCE"; need: "MATERIAL_CHANGE" | "CONTRADICTION" |
    "MATERIAL_COVERAGE_GAP" | "POTENTIAL_BAND_REVERSAL"; whyNeeded: string }
);
type Mapping = {
  historicalId: string; currentId: string; owner: string; consequence: string;
  comparison: Record<"channel" | "population" | "exposure" | "consequence" | "scope" | "ownership", string>;
  counterevidence: string[]; continuity?: Continuity; implementation?: string; historicalOutcome?: Evidence;
};
type Review = {
  analyst: string; reviewer: string; reviewedAt: string; revision: 0 | 1; previous?: string;
  validUntil: string; horizonReason: string; confidence: { total: number; rationale: string };
  dimensions: { id: string; finding: string; refs: string[]; disclosureFindings?: DisclosureFinding[] }[];
  blockers: { code: string; reason: string }[];
  changes: Change[]; perimeter: Mapping[]; resolvedGaps: { route: Route["route"]; code: string; refs: string[]; rationale: string }[];
  veto: boolean; newAnnual: boolean; materialEventPending: boolean;
  triggers: Record<typeof triggerKinds[number], string>;
};
export type RetentionRequest = {
  scope: Scope; manifest: string; executable: string; evaluatedAt: string;
  annual: Annual; direct: { disposition: "NOT_RUN" | "ASSESSED"; routes: Route[] };
  pa05: PA05; currentEvidence: Evidence[]; review: Review;
};
export type TrustKind = "registration" | "execution" | "annual" | "direct" | "review" | "initialReview" | "causalOrdering";
export type RetentionTrust = {
  digest(value: unknown): string;
  registeredAt(kind: TrustKind, subject: string): string | null;
  evidence(manifest: string, fact: Evidence, role: "review" | "historicalOutcome" | "implementation",
    channel?: string): boolean;
};

const filled = (x: string) => typeof x === "string" && x.trim().length > 0;
const hash = (x: string) => /^[a-f0-9]{64}$/.test(x);
const priority = ["B", "A", "REASONED", "PUBLIC_INFORMATION"] as const;
const comparison = ["channel", "population", "exposure", "consequence", "scope", "ownership"] as const;

/** Research-only entrypoint. All trust lookups come from the host, outside the request packet. */
export function resolveBankAnnualRiskRetention(input: RetentionRequest, trust: RetentionTrust) {
  const { scope, manifest, executable, annual, direct, pa05, review } = input;
  const { digest } = trust;
  const blocked = (gap: string, routing: "SUSPEND" | "REASSESS" = "SUSPEND") => ({
    routing, gap, effectivePoints: null, validity: "N/R", direct,
  });
  if (scope.sector !== "BANK" || scope.rubric !== "RG-RISK" || scope.purpose !== "RETROSPECTIVE_RESEARCH")
    return blocked("BANK_RG_RISK_RESEARCH_SCOPE_REQUIRED");
  try {
    const cutoff = dateOnly(scope.cutoff);
    const now = instant(input.evaluatedAt);
    const registration = digest({ methodology, amendmentSha256, executable });
    const execution = digest({ scope, manifest, executable, registration });
    const registeredAt = trust.registeredAt("registration", registration);
    const grantedAt = trust.registeredAt("execution", execution);
    if (![manifest, executable].every(hash) || !filled(scope.ticker) || !filled(scope.security) ||
        !registeredAt || !grantedAt || instant(registeredAt) > instant(grantedAt) ||
        grantedAt > now || cutoff > vietnamBusinessDate(now))
      return blocked("EXACT_RESEARCH_AUTHORITY_REQUIRED");

    const directAt = trust.registeredAt("direct", digest({ execution, direct }));
    if (!directAt || instant(directAt) > now ||
        (direct.disposition === "NOT_RUN" ? direct.routes.length !== 0 : direct.disposition !== "ASSESSED" ||
          !direct.routes.length || new Set(direct.routes.map(row => row.route)).size !== direct.routes.length ||
          direct.routes.some(row => !priority.includes(row.route) || (row.points !== null &&
            (!Number.isInteger(row.points) || row.points < 0 || row.points > 4 || row.gaps.length)))))
      return blocked("DIRECT_DISPOSITION_UNBOUND");
    if (direct.routes.some(row => row.escalation)) return blocked("POLICY_ESCALATION");
    const selected = priority.map(key => direct.routes.find(row => row.route === key))
      .find(row => row && row.points !== null);
    if (selected) return { routing: "DIRECT", effectivePoints: selected.points, selected, direct };

    const reviewedAt = instant(review.reviewedAt);
    const receipt = digest(annual);
    const annualAt = trust.registeredAt("annual", receipt);
    const historical = annual.assessment;
    const basis = historical.routeQualification.route;
    const baselineDate = dateOnly(annual.scope.cutoff);
    const informationCutoff = dateOnly(annual.informationCutoff);
    const historicalModel = basis ? historical.routes[basis].model : null;
    const historicalPoints = historical.points;
    const approvalProof = trust.registeredAt("causalOrdering", digest({ relation: "ANNUAL_APPROVED_BEFORE_RECORDED",
      receipt, approval: annual.approval, annualAt }));
    if (!annualAt || instant(annualAt) > reviewedAt ||
        !retainedNoLater(annual.approval, governanceClock(annualAt), () => !!approvalProof && instant(approvalProof) <= now) ||
        !/^FY\d{4}$/.test(annual.period) || ![annual.evidence, annual.executable].every(hash) ||
        !filled(annual.methodology) || baselineDate >= cutoff || informationCutoff < baselineDate ||
        (["ticker", "security", "sector", "rubric", "purpose"] as const).some(key => annual.scope[key] !== scope[key]) ||
        historical.id !== scope.rubric || historical.reviewCutoff !== baselineDate || historicalPoints === null ||
        !Number.isInteger(historicalPoints) || historicalPoints < 0 || historicalPoints > 4 ||
        historical.validity !== "CONFIRMED_CURRENT" || historical.basis !== "CURRENT_DIRECT_RESEARCH" ||
        historical.policyEscalationRequired || !historicalModel || !historical.confidence)
      return blocked("ACTIVE_ACCEPTED_ANNUAL_REQUIRED");

    const validUntil = dateOnly(review.validUntil);
    const decision = digest({ execution, receipt, direct, pa05, currentEvidence: input.currentEvidence, review });
    const initialAt = review.previous && trust.registeredAt("initialReview",
      digest({ execution, receipt, initialReview: review.previous }));
    if (reviewedAt < grantedAt || reviewedAt < directAt || reviewedAt > now ||
        trust.registeredAt("review", decision) !== reviewedAt || !filled(review.analyst) || !filled(review.reviewer) ||
        review.analyst === review.reviewer ||
        (review.revision === 0 ? review.previous !== undefined :
          review.revision !== 1 || !hash(review.previous ?? "") || !initialAt ||
          instant(initialAt) < grantedAt || initialAt >= reviewedAt))
      return blocked("INDEPENDENT_REVIEW_REQUIRED");
    if (review.newAnnual) return blocked("NEW_ANNUAL_REASSESSMENT_REQUIRED", "REASSESS");
    if (review.veto || review.materialEventPending || review.blockers.length)
      return blocked("MATERIAL_EVENT_REVIEW_OR_VETO");
    if (cutoff > validUntil || (annual.validUntil && validUntil > dateOnly(annual.validUntil)) || !filled(review.horizonReason))
      return blocked("HORIZON_UNQUALIFIED");

    const causal = (binding: unknown) => {
      const recorded = trust.registeredAt("causalOrdering", digest(binding));
      return !!recorded && instant(recorded) <= now;
    };
    const facts = new Map(input.currentEvidence.map(fact => [fact.ref, fact]));
    const usable = (ref: string) => {
      const fact = facts.get(ref);
      return !!fact && retainedPublicBy(fact.issued, cutoff) &&
        retainedNoLater(fact.issued, fact.received, () => causal({ relation: "PUBLIC_BEFORE_RECEIPT", manifest, fact })) &&
        retainedNoLater(fact.received, governanceClock(reviewedAt), () =>
          causal({ relation: "RECEIPT_BEFORE_REVIEW", execution, manifest, fact, reviewedAt })) && trust.evidence(manifest, fact, "review");
    };
    const supported = (refs: string[]) => refs.length > 0 && refs.every(usable);
    if (facts.size !== input.currentEvidence.length || review.dimensions.length !== 6 ||
        !review.dimensions.every((r, i) => r.id === `RV0${i + 1}` && filled(r.finding) && supported(r.refs)) ||
        !Number.isInteger(review.confidence.total) || review.confidence.total < 0 || review.confidence.total > 10 ||
        !filled(review.confidence.rationale) || !triggerKinds.every(key => filled(review.triggers[key])))
      return blocked("REVIEW_EVIDENCE_UNQUALIFIED");

    const reassess = review.changes.some(row => row.disposition === "REASSESS");
    if (!review.changes.length || review.changes.some(row => !supported(row.refs) ||
      ![row.channel, row.exposure, row.mechanism, row.consequence, row.bandImpact].every(filled) ||
      !["UNCHANGED", "MONITOR_BOUNDED"].includes(row.disposition)))
      return blocked("MATERIAL_IMPACT_UNRESOLVED", reassess ? "REASSESS" : "SUSPEND");

    const disclosureFindings = review.dimensions.flatMap(dimension => dimension.disclosureFindings ?? []);
    if (new Set(disclosureFindings.map(row => `${row.route}:${row.code}`)).size !== disclosureFindings.length ||
        disclosureFindings.some(row => !direct.routes.some(route => route.route === row.route && route.gaps.includes(row.code)) ||
          !["NEWER_DISCLOSURE_ONLY", "ACCEPTED_LIMITATION_UNCHANGED"].includes(row.basis) || !filled(row.rationale)))
      return blocked("DIRECT_DISCLOSURE_FINDING_UNQUALIFIED");
    const unresolved = direct.routes.some(route => route.gaps.some(code =>
      code !== "ROUTE_NOT_SUPPORTED" && !disclosureFindings.some(row => row.route === route.route && row.code === code) &&
      !review.resolvedGaps.some(row => row.route === route.route && row.code === code &&
        filled(row.rationale) && supported(row.refs))));
    if (unresolved) return blocked("KNOWN_DIRECT_GAP_UNRESOLVED");

    if (pa05.sector !== scope.sector || pa05.rubric !== scope.rubric || pa05.cutoff !== cutoff || pa05.candidate !== null)
      return blocked("PA05_SCOPE_REQUIRED");
    const unavailable = { points: null };
    const pa = assessPublicInformation({ detailed: unavailable, methodA: unavailable, reasoned: unavailable },
      pa05, usable, digest);
    if (!pa.continuedApplicability || pa.gaps.length) return blocked("PA05_APPLICABILITY_REQUIRED");

    const channels = historicalModel.channels ?? [];
    if (!channels.length || review.perimeter.length !== channels.length ||
        new Set(review.perimeter.map(row => row.currentId)).size !== channels.length ||
        !review.perimeter.every(row => filled(row.currentId)) ||
        !channels.every(channel => review.changes.some(row => row.channel === channel.id)))
      return blocked("PERIMETER_INCOMPLETE");
    for (const channel of channels) {
      const rows = review.perimeter.filter(row => row.historicalId === channel.id);
      const mapping = rows[0];
      if (rows.length !== 1 || mapping.owner !== channel.owner || mapping.consequence !== channel.consequenceType ||
          !comparison.every(key => filled(mapping.comparison[key])) || !supported(mapping.counterevidence))
        return blocked("PERIMETER_NOT_COMPARABLE");
      if (["IMPLEMENTED", "EVIDENCED_EFFECTIVE"].includes(channel.control.stage)) {
        const finding = mapping.continuity;
        if (!finding || !filled(finding.rationale) || !supported(finding.refs) ||
            !["SCOPED_EVIDENCE_JUDGMENT", "CONTROL_SPECIFIC_EVIDENCE"].includes(finding.basis))
          return blocked("CONTROL_CONTINUITY_REVIEW_UNQUALIFIED");
        if (finding.basis === "CONTROL_SPECIFIC_EVIDENCE") {
          const evidence = facts.get(mapping.implementation ?? "");
          if (!["MATERIAL_CHANGE", "CONTRADICTION", "MATERIAL_COVERAGE_GAP", "POTENTIAL_BAND_REVERSAL"].includes(finding.need) ||
              !filled(finding.whyNeeded) || !evidence || !finding.refs.includes(evidence.ref) ||
              !usable(evidence.ref) || !retainedAfterCutoff(evidence.issued, baselineDate) ||
              !trust.evidence(manifest, evidence, "implementation", mapping.currentId))
            return blocked("CURRENT_IMPLEMENTATION_UNQUALIFIED");
        }
      }
      if (channel.control.stage === "EVIDENCED_EFFECTIVE") {
        const outcome = mapping.historicalOutcome;
        if (!outcome || !channel.control.refs.includes(outcome.ref) ||
            !retainedPublicBy(outcome.issued, informationCutoff) ||
            !retainedNoLater(outcome.issued, outcome.received, () =>
              causal({ relation: "PUBLIC_BEFORE_RECEIPT", manifest: annual.evidence, fact: outcome })) ||
            !retainedNoLater(outcome.received, annual.approval, () => {
              const proof = trust.registeredAt("causalOrdering", digest({ relation: "RECEIPT_BEFORE_ANNUAL_APPROVAL",
                receipt, outcome, approval: annual.approval }));
              return !!proof && instant(proof) <= now;
            }) || !trust.evidence(annual.evidence, outcome, "historicalOutcome", channel.id))
          return blocked("HISTORICAL_EFFECTIVENESS_UNQUALIFIED");
      }
    }
    return { routing: "KEEP", effectivePoints: historicalPoints, validity: "PROVISIONAL", direct, directPoints: null,
      historicalBand: historicalModel.band, historicalConfidence: historical.confidence,
      applicabilityConfidence: review.confidence, provenance: { registration, execution, receipt, decision,
        scope, manifest, executable, methodology, amendmentSha256, registeredAt, grantedAt, directAt, annualAt,
        annual, pa, pa05, review, currentEvidence: input.currentEvidence, evaluatedAt: now },
      authority: { formalScoring: false, publication: false, ranking: false, actionability: false, historicalPIT: false } };
  } catch (error) {
    if (!(error instanceof TypeError)) throw error;
    return blocked("INVALID_RETENTION_PACKET");
  }
}
