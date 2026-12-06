import { createHash } from "node:crypto";
import { readFileSync } from "node:fs";
import { expect, it, vi } from "vitest";
import { RUBRICS } from "@/domain/scoring/methodology";
import { calculateScorecard } from "@/domain/current-scoring/scorecard";
import { snapshotHash } from "@/infrastructure/fundamentals/snapshot-hash";
import { resolveRubric, type ResolutionHost, type ResolutionScope, type RouteBinding } from "@/domain/current-scoring/rubric-resolution";

const pin = "a".repeat(64);
const scope: ResolutionScope = { ticker: "ACB", security: "example", rubric: "RG-RISK", sector: "BANK",
  cutoff: "2026-11-30", informationCutoff: "2026-12-01", purpose: "ISOLATED_RESEARCH", universe: pin, freeze: pin };
const detailed: RouteBinding = { id: "B", rubric: "RG-RISK", method: "WP6", version: "1.0.0",
  executableHash: pin, ceiling: 4, incomingGaps: [] };
const bounded: RouteBinding = { ...detailed, id: "A", ceiling: 3, incomingGaps: ["NATIVE_DETAIL_GAP"] };
const routes = [detailed, bounded];
const host = (): ResolutionHost<string> => ({ authorizePlan: () => null, authorizeAttempt: () => null,
  evaluate: () => ({ kind: "QUALIFIED", points: 0, row: "adverse finding" }) });

it("stops at the first numeric zero and retains the native adverse result", () => {
  const h = host();
  const evaluate = vi.spyOn(h, "evaluate");
  const result = resolveRubric(scope, routes, h);
  expect(result).toMatchObject({ directPoints: 0, native: "adverse finding", selected: detailed });
  expect(evaluate).toHaveBeenCalledTimes(1);
});

it("walks only the exact admitted native gap after trusted attempt verification", () => {
  const h = host();
  h.evaluate = (_, route) => route.id === "B" ? { kind: "INELIGIBLE", gap: "NATIVE_DETAIL_GAP" } :
    { kind: "QUALIFIED", points: 2, row: "approved A" };
  expect(resolveRubric(scope, routes, h)).toMatchObject({ directPoints: 2, selected: bounded });
  h.authorizeAttempt = (_, route) => route.id === "A" ? "REVOKED" : null;
  expect(resolveRubric(scope, routes, h)).toMatchObject({ status: "BLOCKED", reason: "REVOKED" });
  expect(resolveRubric(scope, [detailed, { ...bounded, incomingGaps: ["OTHER"] }], h))
    .toMatchObject({ status: "UNRESOLVED", reason: "TRANSITION_NOT_ESTABLISHED" });
});

it.each(["ACTIVE_VETO", "WRONG_SECTOR", "CROSS_ISSUER", "SOURCE_HASH", "REVIEW_AUTHORITY", "TEMPORAL_ELIGIBILITY"])(
  "treats %s as a hard terminal decision", reason => {
    const h = host();
    h.authorizePlan = () => reason;
    const evaluate = vi.spyOn(h, "evaluate");
    expect(resolveRubric(scope, routes, h)).toMatchObject({ status: "BLOCKED", reason });
    expect(evaluate).not.toHaveBeenCalled();
  });

it("distinguishes an evaluator error, unsupported exhaustion and reviewed N/R", () => {
  const h = host();
  h.evaluate = () => { throw Error("runtime error"); };
  expect(resolveRubric(scope, routes, h)).toMatchObject({ status: "UNRESOLVED", reason: "NATIVE_EXECUTION_ERROR" });
  h.evaluate = () => ({ kind: "INELIGIBLE", gap: "NATIVE_DETAIL_GAP" });
  expect(resolveRubric(scope, routes, h)).toMatchObject({ status: "UNRESOLVED", reason: "ECONOMIC_EXHAUSTION_NOT_ESTABLISHED" });
  h.evaluate = () => ({ kind: "ECONOMIC_NR", reason: "reviewed", row: "exact native disposition" });
  expect(resolveRubric(scope, [detailed], h)).toMatchObject({ status: "GENUINE_NR" });
  h.resolveHistory = () => ({ kind: "PROVISIONAL", points: 0, provenance: { receipt: "qualified prior zero" } });
  expect(resolveRubric(scope, [detailed], h)).toMatchObject({ status: "PROVISIONAL_EFFECTIVE", directPoints: null, effectivePoints: 0 });
  h.resolveHistory = () => ({ kind: "BLOCKED", reason: "UNVERIFIED_HISTORY_CLOCK" });
  expect(resolveRubric(scope, [detailed], h)).toMatchObject({ status: "BLOCKED", directPoints: null, effectivePoints: null });
});

const root = "docs/fundamental-data-engine/";
const read = (path: string) => JSON.parse(readFileSync(root + path, "utf8"));
const digestFile = (path: string) => createHash("sha256").update(readFileSync(path)).digest("hex");

it("validates all canonical catalog rows and preserves native compound selector boundaries", () => {
  const catalog = read("vn30-research-consolidation/system-consolidation-v1.0/VN30_UNIFIED_RESOLUTION_PLAN_CATALOG.json");
  expect(Object.keys(catalog.rubrics)).toEqual(RUBRICS.map(row => row.id));
  expect(catalog.prospectiveExecutionEnabled).toBe(false);
  for (const rubric of RUBRICS) {
    const entry = catalog.rubrics[rubric.id];
    expect(entry.maximum).toBe(rubric.max);
    expect(entry.admittedTransitions).toEqual([]);
    for (const file of [...entry.sourceModules, ...entry.lifecycleModules])
      expect(digestFile(file.path)).toBe(file.sha256);
  }
  expect(catalog.rubrics["VAL-RET"].nativeOrder.at(-1)).toContain("within v2.0");
  expect(catalog.rubrics["FH-LIQ"].nativeOrder).not.toContain("PX01");
});

it("replays the admitted VNM legacy compound calculation once for all 23 resolver rows", () => {
  const replay = read("vnm-publication-blocker-closure/2026-11-18/real-rehearsal/ISOLATED_SCORECARD.json");
  const receipt = read("vnm-pub04/2026-11-18/PUB04_PUBLICATION_RECEIPT.json");
  const native = calculateScorecard(replay.input, snapshotHash);
  expect(snapshotHash(native)).toBe(receipt.subject.scorecardHash);
  expect(snapshotHash(replay)).toBe(receipt.subject.scorecardHash);
  const evaluate = vi.fn(() => calculateScorecard(replay.input, snapshotHash));
  let cached: ReturnType<typeof calculateScorecard> | undefined;
  const executableHash = digestFile("src/domain/current-scoring/scorecard.ts");
  const universe = snapshotHash(replay.reference);
  const freeze = snapshotHash(replay.input);
  const authority = snapshotHash(receipt.subject);
  const resolved = RUBRICS.map(row => {
    const subject: ResolutionScope = { ticker: "VNM", security: replay.securityId, sector: replay.reference.sector,
      rubric: row.id, cutoff: "2026-10-30", informationCutoff: "2026-11-18",
      purpose: "EXACT_REPLAY", universe, freeze };
    const binding: RouteBinding = { id: authority, rubric: row.id, method: native.methodology.methodologyId,
      version: native.methodology.semanticVersion, executableHash, ceiling: row.max, incomingGaps: [] };
    const exact = (candidate: ResolutionScope, route: RouteBinding) =>
      snapshotHash(candidate) === snapshotHash(subject) && snapshotHash(route) === snapshotHash(binding) ? null : "REPLAY_SCOPE";
    const result = resolveRubric(subject, [binding], {
      authorizePlan: (candidate, chain) => chain.length === 1 ? exact(candidate, chain[0]) : "REPLAY_PLAN",
      authorizeAttempt: exact,
      evaluate: candidate => {
        cached ??= evaluate();
        const found = cached.subcategories.find(r => r.id === candidate.rubric)!;
        return found.points === null ? { kind: "UNRESOLVED", reason: "RETENTION_NOT_IN_REPLAY_ADAPTER" } :
          { kind: "QUALIFIED", points: found.points, row: found };
      },
    });
    if (result.status !== "SCORED_CURRENT" || !result.native) throw Error(result.status);
    return result.native;
  });
  expect(resolved).toEqual(native.subcategories);
  expect(evaluate).toHaveBeenCalledTimes(1);
  expect(resolved.reduce((sum, row) => sum + (row.points ?? 0), 0)).toBe(43);
});

it("fails closed on an unrecognized runtime disposition", () => {
  const h = host();
  const evaluate = vi.spyOn(h, "evaluate").mockReturnValue({ kind: "UNRECOGNIZED" } as never);
  expect(resolveRubric(scope, routes, h)).toMatchObject({ status: "UNRESOLVED", reason: "UNRECOGNIZED_NATIVE_DISPOSITION" });
  expect(evaluate).toHaveBeenCalledTimes(1);
});
