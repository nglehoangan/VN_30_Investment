import { resolveRubric, type ResolutionHost, type ResolutionScope, type RouteBinding } from "@/domain/current-scoring/rubric-resolution";
import { snapshotHash } from "@/infrastructure/fundamentals/snapshot-hash";
import { instant } from "@/shared/time";
import { sourceBytes, type SourcePin } from "./registry";

type Edge = { from: string; to: string; gap: string };
type Method = {
  binding: RouteBinding;
  executable: SourcePin;
  adapter: SourcePin;
  nativeContract: SourcePin;
  prerequisites: string;
  reviewPolicy: string;
  stopConditions: string;
};
type Context = {
  sector: string;
  rubric: string;
  purpose: "ISOLATED_RESEARCH";
  earliestCutoff: string;
  latestInformationCutoff: string;
  isolation: "DISPOSABLE_ONLY";
  methods: Method[];
  edges: Edge[];
};
type Manifest = {
  contract: "vn30-standing-rubric-authority-v1";
  approvedContexts: Context[];
  dispatcher: SourcePin;
  registry: SourcePin;
  reader: SourcePin;
};
type StandingReceipt = { subject: string; validFrom: string; expiresAt: string; revoked: boolean };
type Assessment = {
  standingManifestHash: string;
  scope: ResolutionScope;
  orderedPlanHash: string;
  datasetHash: string;
  executionId: string;
  executor: string;
  operations: readonly ["EVALUATE_ISOLATED"];
};
type Host<Row> = {
  now(): string;
  // These are host-custody readers, not callbacks supplied by a serialized assessment.
  readStanding(subject: string): StandingReceipt | null;
  checkExecution(subject: string, assessment: Assessment): string | null;
  verifyIsolation(): boolean;
  bindNative(method: Method): Pick<ResolutionHost<Row>, "evaluate" | "resolveHistory"> | null;
  validateEvidenceAndReview(assessment: Assessment, method: Method, incoming: string | null): string | null;
};
const sha = /^[a-f0-9]{64}$/;
const isoDay = /^\d{4}-\d{2}-\d{2}$/;

export function executeStandingRubric<Row>(
  root: string, manifestPin: SourcePin, assessment: Assessment, host: Host<Row>,
) {
  const blocked = (reason: string) => ({
    status: "BLOCKED" as const, reason, scope: assessment.scope, trace: [], directPoints: null,
    effectivePoints: null, publicationAuthorized: false, rankingAuthorized: false, actionabilityAuthorized: false,
  });
  try {
    const manifest = JSON.parse(sourceBytes(root, manifestPin).toString()) as Manifest;
    if (manifest.contract !== "vn30-standing-rubric-authority-v1" || assessment.standingManifestHash !== manifestPin.sha256 ||
        !sha.test(assessment.datasetHash) || !assessment.executionId || !assessment.executor ||
        assessment.operations.length !== 1 || assessment.operations[0] !== "EVALUATE_ISOLATED" || !host.verifyIsolation())
      return blocked("STANDING_SUBJECT_OR_ISOLATION_MISMATCH");
    const scope = structuredClone(assessment.scope);
    const matching = manifest.approvedContexts.filter(context =>
      context.sector === scope.sector && context.rubric === scope.rubric && context.purpose === scope.purpose &&
      context.isolation === "DISPOSABLE_ONLY" && isoDay.test(context.earliestCutoff) &&
      isoDay.test(context.latestInformationCutoff) && scope.cutoff >= context.earliestCutoff &&
      scope.informationCutoff <= context.latestInformationCutoff);
    if (matching.length !== 1) return blocked("PROSPECTIVE_CONTEXT_UNQUALIFIED");
    const { methods, edges } = matching[0];
    const routes = methods.map(method => method.binding);
    if (!routes.length || snapshotHash(routes) !== assessment.orderedPlanHash ||
        edges.some(edge => !routes.some((route, index) => index > 0 && route.id === edge.to &&
          routes[index - 1].id === edge.from && route.incomingGaps.includes(edge.gap))) ||
        routes.some((route, index) => route.incomingGaps.some(gap =>
          !edges.some(edge => edge.from === routes[index - 1]?.id && edge.to === route.id && edge.gap === gap))))
      return blocked("STANDING_ORDER_OR_TRANSITION_MISMATCH");

    const subject = snapshotHash({ contract: manifest.contract, manifestSha256: manifestPin.sha256 });
    const executionSubject = snapshotHash(assessment);
    const authority = () => {
      const record = host.readStanding(subject);
      const at = instant(host.now());
      if (!record || record.subject !== subject || record.revoked !== false ||
          at < instant(record.validFrom) || at >= instant(record.expiresAt))
        return "STANDING_AUTHORITY_UNAVAILABLE";
      if (!host.verifyIsolation()) return "STANDING_ISOLATION_LOST";
      return host.checkExecution(executionSubject, assessment);
    };
    for (const pin of [manifest.dispatcher, manifest.registry, manifest.reader]) sourceBytes(root, pin);
    let native: ReturnType<Host<Row>["bindNative"]> = null;
    let index = 0;
    return resolveRubric(scope, routes, {
      authorizePlan: authority,
      authorizeAttempt(_, route, incoming) {
        const denial = authority();
        if (denial !== null) return denial;
        const method = methods[index++];
        if (method.binding !== route || method.executable.sha256 !== route.executableHash ||
            ![method.prerequisites, method.reviewPolicy, method.stopConditions].every(text => text.trim()))
          return "STANDING_NATIVE_BINDING_MISMATCH";
        try {
          for (const pin of [method.executable, method.adapter, method.nativeContract]) sourceBytes(root, pin);
        } catch {
          return "STANDING_BINDING_INTEGRITY_FAILURE";
        }
        const reviewDenial = host.validateEvidenceAndReview(assessment, method, incoming);
        if (reviewDenial !== null) return reviewDenial;
        native = host.bindNative(method);
        return native ? null : "NATIVE_ADAPTER_UNQUALIFIED";
      },
      evaluate(context, route) {
        const result = native!.evaluate(context, route);
        if (result.kind === "INELIGIBLE" && !edges.some(edge => edge.from === route.id && edge.gap === result.gap))
          return { kind: "BLOCKED", reason: "NATIVE_OUTGOING_GAP_NOT_AUTHORIZED" };
        return result;
      },
      resolveHistory(context, route, direct) {
        const denial = authority();
        return denial !== null ? { kind: "BLOCKED", reason: denial } :
          native?.resolveHistory?.(context, route, direct) ?? { kind: "NONE", reason: "NO_QUALIFIED_HISTORY_ADAPTER" };
      },
    });
  } catch {
    return blocked("STANDING_BINDING_INTEGRITY_FAILURE");
  }
}
