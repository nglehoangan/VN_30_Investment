import { createHash } from "node:crypto";
import { mkdtempSync, rmSync, writeFileSync } from "node:fs";
import { tmpdir } from "node:os";
import { join } from "node:path";
import { expect, it, vi } from "vitest";
import { executeStandingRubric } from "@/infrastructure/source-admission/standing-rubric-authority";
import { snapshotHash } from "@/infrastructure/fundamentals/snapshot-hash";

it("checks separate standing and assessment authority before every exact transition", () => {
  const root = mkdtempSync(join(tmpdir(), "standing-rubric-"));
  try {
    const put = (path: string, value: string) => {
      writeFileSync(join(root, path), value);
      return {path, sha256: createHash("sha256").update(value).digest("hex")};
    };
    const native = put("native", "isolated fixture content");
    const base = { rubric: "RG-RISK", method: "fixture", version: "1.0", executableHash: native.sha256, ceiling: 3 };
    const routes = [{ ...base, id: "B", incomingGaps: [] }, { ...base, id: "A", incomingGaps: ["EXACT_TEST_GAP"] }];
    const manifest = { contract: "vn30-standing-rubric-authority-v1", dispatcher: native, registry: native, reader: native,
      approvedContexts: [{ sector: "BANK", rubric: "RG-RISK", purpose: "ISOLATED_RESEARCH", isolation: "DISPOSABLE_ONLY",
        earliestCutoff: "2026-11-01", latestInformationCutoff: "2026-11-30",
        edges: [{ from: "B", to: "A", gap: "EXACT_TEST_GAP" }],
        methods: routes.map(binding => ({ binding, executable: native, adapter: native, nativeContract: native,
          prerequisites: "fixture", reviewPolicy: "fixture", stopConditions: "fixture" })) }] };
    const pin = put("manifest", JSON.stringify(manifest));
    const assessment = { standingManifestHash: pin.sha256, orderedPlanHash: snapshotHash(routes),
      datasetHash: native.sha256, executionId: "synthetic-execution", executor: "test-host",
      operations: ["EVALUATE_ISOLATED"] as const, scope: {
        ticker: "TCB", security: "synthetic-security", rubric: "RG-RISK", sector: "BANK",
        cutoff: "2026-11-30", informationCutoff: "2026-11-30", purpose: "ISOLATED_RESEARCH" as const,
        universe: native.sha256, freeze: native.sha256 } };
    let revoked = false;
    let now = "2026-12-05T01:00:00.000Z";
    let gap = "EXACT_TEST_GAP";
    let authorization = true;
    let review = true;
    const evaluate = vi.fn((_: unknown, route: { id: string }) => route.id === "B"
      ? { kind: "INELIGIBLE" as const, gap }
      : { kind: "QUALIFIED" as const, points: 0, row: "adverse zero" });
    const host = {
      now: () => now, verifyIsolation: () => true,
      readStanding: (subject: string) => ({ subject, validFrom: "2026-12-05T00:00:00.000Z",
        expiresAt: "2026-12-06T00:00:00.000Z", revoked }),
      checkExecution: (hash: string) =>
        authorization && hash === snapshotHash(assessment) ? null : "ISSUER_EXECUTION_AUTHORITY_REQUIRED",
      validateEvidenceAndReview: () => review ? null : "INDEPENDENT_REVIEW_REQUIRED",
      bindNative: () => ({ evaluate }),
    };
    const run = () => executeStandingRubric(root, pin, assessment, host);
    expect(run()).toMatchObject({ status: "SCORED_CURRENT", directPoints: 0, native: "adverse zero" });
    expect(evaluate).toHaveBeenCalledTimes(2);
    gap = "UNAUTHORIZED_GAP";
    expect(run()).toMatchObject({ status: "BLOCKED", reason: "NATIVE_OUTGOING_GAP_NOT_AUTHORIZED" });
    gap = "EXACT_TEST_GAP";
    review = false;
    expect(run()).toMatchObject({ status: "BLOCKED", reason: "INDEPENDENT_REVIEW_REQUIRED" });
    review = true;
    authorization = false;
    expect(run()).toMatchObject({ status: "BLOCKED", reason: "ISSUER_EXECUTION_AUTHORITY_REQUIRED" });
    authorization = true;
    revoked = true;
    expect(run()).toMatchObject({ status: "BLOCKED", reason: "STANDING_AUTHORITY_UNAVAILABLE" });
    revoked = false;
    now = "2026-12-06T00:00:00.000Z";
    expect(run()).toMatchObject({ status: "BLOCKED", reason: "STANDING_AUTHORITY_UNAVAILABLE" });
    expect(executeStandingRubric(root, pin, { ...assessment, scope: { ...assessment.scope, sector: "RETAIL" } }, host))
      .toMatchObject({ status: "BLOCKED", reason: "PROSPECTIVE_CONTEXT_UNQUALIFIED" });
    now = "2026-12-05T01:00:00.000Z";
    writeFileSync(join(root, native.path), "altered");
    expect(run()).toMatchObject({ status: "BLOCKED", reason: "STANDING_BINDING_INTEGRITY_FAILURE" });
  } finally {
    rmSync(root, { recursive: true, force: true });
  }
});

it("leaves the real standing inventory closed before prospective authority lookup", async () => {
  const { readFileSync } = await import("node:fs");
  const { RUBRICS } = await import("@/domain/scoring/methodology");
  const path = "docs/fundamental-data-engine/vn30-research-consolidation/system-consolidation-v1.0/VN30_STANDING_EXECUTABLE_READINESS_MANIFEST.json";
  const raw = readFileSync(path);
  const manifest = JSON.parse(raw.toString("utf8"));
  expect(Object.keys(manifest.readinessInventory)).toEqual(RUBRICS.map(rubric => rubric.id));
  expect(manifest.approvedContexts).toEqual([]);
  const pin = { path, sha256: createHash("sha256").update(raw).digest("hex") };
  const deny = vi.fn(() => { throw Error("approval must not be requested"); });
  expect(executeStandingRubric(process.cwd(), pin, {
    standingManifestHash: pin.sha256, datasetHash: "a".repeat(64), orderedPlanHash: "b".repeat(64),
    executionId: "probe", executor: "test-host", operations: ["EVALUATE_ISOLATED"],
    scope: { ticker: "TCB", security: "probe", rubric: "RG-RISK", sector: "BANK",
      cutoff: "2026-11-30", informationCutoff: "2026-11-30", purpose: "ISOLATED_RESEARCH",
      freeze: "c".repeat(64), universe: "d".repeat(64) },
  }, {
    now: deny, readStanding: deny, checkExecution: deny, verifyIsolation: () => true,
    bindNative: deny, validateEvidenceAndReview: deny,
  })).toMatchObject({ status: "BLOCKED", reason: "PROSPECTIVE_CONTEXT_UNQUALIFIED" });
  expect(deny).not.toHaveBeenCalled();
});
