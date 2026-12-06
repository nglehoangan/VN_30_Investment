import { RUBRICS } from "@/domain/scoring/methodology";
import { dateOnly } from "@/shared/time";

export type ResolutionScope = {
  ticker: string;
  security: string;
  sector: string;
  rubric: string;
  cutoff: string;
  informationCutoff: string;
  purpose: "ISOLATED_RESEARCH" | "EXACT_REPLAY";
  universe: string;
  freeze: string;
};

export type RouteBinding = {
  id: string;
  rubric: string;
  method: string;
  version: string;
  executableHash: string;
  ceiling: number;
  incomingGaps: readonly string[];
};

type NativeResult<Row> =
  | { kind: "QUALIFIED"; points: number; row: Row }
  | { kind: "INELIGIBLE"; gap: string }
  | { kind: "ECONOMIC_NR"; reason: string; row: Row }
  | { kind: "BLOCKED" | "UNRESOLVED"; reason: string };

type LifecycleResult = { kind: "PROVISIONAL"; points: number; provenance: unknown } |
  { kind: "NONE" | "BLOCKED" | "UNRESOLVED"; reason: string };

// The governed host authenticates an exact ordered plan, verifies the freeze and rechecks
// each executable, its authority, review prerequisites and native incoming-gap contract.
export type ResolutionHost<Row> = {
  authorizePlan(scope: ResolutionScope, routes: readonly RouteBinding[]): string | null;
  authorizeAttempt(scope: ResolutionScope, route: RouteBinding, incoming: string | null): string | null;
  evaluate(scope: ResolutionScope, route: RouteBinding): NativeResult<Row>;
  resolveHistory?(scope: ResolutionScope, last: RouteBinding, direct: Row): LifecycleResult;
};

const hash = /^[a-f0-9]{64}$/;

export function resolveRubric<Row>(
  scope: ResolutionScope, routes: readonly RouteBinding[], host: ResolutionHost<Row>,
) {
  const trace: { route: RouteBinding; kind: NativeResult<Row>["kind"]; reason?: string }[] = [];
  const base = { scope, trace, publicationAuthorized: false, actionabilityAuthorized: false, rankingAuthorized: false } as const;
  const stop = (status: "BLOCKED" | "UNRESOLVED", reason: string) =>
    ({ ...base, status, reason, directPoints: null, effectivePoints: null });

  const rubric = RUBRICS.find(row => row.id === scope.rubric);
  if (!rubric || !/^[A-Z]{3}$/.test(scope.ticker) || !scope.security || !scope.sector ||
      ![scope.universe, scope.freeze].every(value => hash.test(value)) ||
      !["ISOLATED_RESEARCH", "EXACT_REPLAY"].includes(scope.purpose)) return stop("BLOCKED", "INVALID_SCOPE");
  try {
    if (dateOnly(scope.cutoff) > dateOnly(scope.informationCutoff)) return stop("BLOCKED", "INVALID_INFORMATION_WINDOW");
  } catch {
    return stop("BLOCKED", "INVALID_INFORMATION_WINDOW");
  }
  if (!routes.length) return stop("UNRESOLVED", "QUALIFIED_ROUTE_BINDING_UNAVAILABLE");
  if (new Set(routes.map(route => route.id)).size !== routes.length || routes.some((route, index) =>
    route.rubric !== rubric.id || !route.id || !route.method || !route.version || !hash.test(route.executableHash) ||
    !Number.isInteger(route.ceiling) || route.ceiling < 0 || route.ceiling > rubric.max ||
    route.incomingGaps.some(gap => !gap.trim()) ||
    (index === 0 ? route.incomingGaps.length !== 0 : route.incomingGaps.length === 0)))
    return stop("BLOCKED", "INVALID_ROUTE_BINDING");

  try {
    const planDenial = host.authorizePlan(scope, routes);
    if (planDenial !== null) return stop("BLOCKED", planDenial);
    let incoming: string | null = null;
    for (const route of routes) {
      if (incoming !== null && !route.incomingGaps.includes(incoming))
        return stop("UNRESOLVED", "TRANSITION_NOT_ESTABLISHED");
      const denial = host.authorizeAttempt(scope, route, incoming);
      if (denial !== null) return stop("BLOCKED", denial);
      const result = host.evaluate(scope, route);
      trace.push({ route, kind: result.kind, ...("reason" in result ? { reason: result.reason } :
        result.kind === "INELIGIBLE" ? { reason: result.gap } : {}) });
      switch (result.kind) {
        case "QUALIFIED":
          if (!Number.isInteger(result.points) || result.points < 0 || result.points > route.ceiling)
            return stop("BLOCKED", "NATIVE_RESULT_OUTSIDE_CEILING");
          return { ...base, status: "SCORED_CURRENT" as const, directPoints: result.points,
            effectivePoints: result.points, native: result.row, selected: route };
        case "BLOCKED":
        case "UNRESOLVED":
          return stop(result.kind, result.reason);
        case "INELIGIBLE":
          incoming = result.gap;
          break;
        case "ECONOMIC_NR": {
          // ECONOMIC_NR is terminal, not a transition token. Only the native consumer can
          // establish exhaustion and determine whether its exact prior remains applicable.
          const retained = host.resolveHistory?.(scope, route, result.row);
          if (retained?.kind === "BLOCKED" || retained?.kind === "UNRESOLVED")
            return { ...stop(retained.kind, retained.reason), native: result.row, selected: route };
          if (retained?.kind === "PROVISIONAL") {
            if (!Number.isInteger(retained.points) || retained.points < 0 || retained.points > rubric.max ||
                retained.provenance == null) return stop("BLOCKED", "HISTORICAL_RESULT_UNQUALIFIED");
            return { ...base, status: "PROVISIONAL_EFFECTIVE" as const, directPoints: null,
              effectivePoints: retained.points, retained, native: result.row, selected: route };
          }
          return { ...base, status: "GENUINE_NR" as const, directPoints: null, effectivePoints: null,
            reason: result.reason, native: result.row, selected: route };
        }
        default:
          return stop("UNRESOLVED", "UNRECOGNIZED_NATIVE_DISPOSITION");
      }
    }
    return stop("UNRESOLVED", "ECONOMIC_EXHAUSTION_NOT_ESTABLISHED");
  } catch {
    return stop("UNRESOLVED", "NATIVE_EXECUTION_ERROR");
  }
}
