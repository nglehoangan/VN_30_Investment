import { instant } from "@/shared/time";
import type { assessRgRisk } from "./rg-risk-successor";
import { resolveBankAnnualRiskRetention, type RetentionRequest, type RetentionTrust } from "./bank-annual-risk-retention-v1-1";

type Direct = ReturnType<typeof assessRgRisk>;
type Retention = { input: RetentionRequest; trust: RetentionTrust };

/** Resolve direct points first, then use the registered retention consumer for historical eligibility. */
export function resolveRgRiskEffectiveScore(direct: Direct | null, retention?: Retention) {
  const current = { direct, effectivePoints: direct?.points ?? null, historicalPoints: null, historicalCutoff: null,
    historicalConfidence: null, applicabilityConfidence: null,
    validity: direct?.points != null ? "CONFIRMED_CURRENT" : "N/R" };
  if (!retention || (direct && (direct.status !== "N/R" || direct.gaps.length))) return current;
  const { input, trust } = retention;
  if (direct && (!pairedDirect(direct, retention) || !freshnessCompatible(direct, input))) return current;
  if (!direct && input.direct.disposition !== "NOT_RUN") return current;
  const historical = resolveBankAnnualRiskRetention(input, trust);
  if (historical.routing !== "KEEP" || historical.effectivePoints === null) return current;
  return { ...current, effectivePoints: historical.effectivePoints, historicalPoints: historical.effectivePoints,
    historicalCutoff: input.annual.scope.cutoff, historicalConfidence: historical.historicalConfidence,
    applicabilityConfidence: historical.applicabilityConfidence, validity: "PROVISIONAL", retention: historical };
}

function pairedDirect(direct: Direct, { input, trust }: Retention) {
  const { scope } = direct;
  if (input.direct.disposition !== "ASSESSED" || input.direct.routes.some(row => row.points !== null) ||
      input.scope.ticker !== scope.ticker || input.scope.security !== scope.security ||
      input.scope.sector !== scope.sector || input.scope.cutoff !== scope.cutoff || input.scope.rubric !== "RG-RISK") return false;
  const paired = trust.digest({ scope, freeze: direct.freeze, proposal: direct.proposal,
    manifest: input.manifest, disposition: input.direct });
  const pairedAt = trust.registeredAt("direct", paired);
  if (!pairedAt) return false;
  try { return instant(pairedAt) <= instant(input.evaluatedAt); } catch { return false; }
}

/** The legacy gap is a normalized lifecycle input. ABC03 still authenticates its evidence and approvals. */
function freshnessCompatible(direct: Direct, input: RetentionRequest) {
  const gap = "RESIDUAL_CONTROL_EFFECTIVENESS_UNQUALIFIED";
  const gaps = input.direct.routes.flatMap(route => route.gaps);
  if (!direct.freshnessOnly) return gaps.every(code => code === "ROUTE_NOT_SUPPORTED");
  const freshness = direct.freshnessOnly;
  if (!gaps.includes(gap) || gaps.some(code => code !== gap && code !== "ROUTE_NOT_SUPPORTED")) return false;
  return freshness.channels.every(consequence => input.review.perimeter.some(mapping =>
    mapping.consequence === consequence && mapping.owner === "RG-RISK" &&
    !!mapping.historicalOutcome && !!mapping.implementation &&
    mapping.continuity?.basis === "CONTROL_SPECIFIC_EVIDENCE"));
}
