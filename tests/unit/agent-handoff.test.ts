// @vitest-environment node
import { expect, it } from "vitest";
import type { ExecutionEnvelope } from "../../src/domain/agent";
import type { Artifact } from "../../src/domain/artifact";
import { readHandoff } from "../../src/application/orchestrator";

const state: ExecutionEnvelope = {
  executionId: "exec-" + "1".repeat(24), ticker: "VNM", cutoff: "2026-10-30",
  agent: "vn30-intake-agent", skill: "vn30-rollout-orchestrator",
  universeVersion: "vn30-20260803-reviewed-20261115", inputArtifactIds: [],
  status: "COMPLETED", checkpoint: "CLOSED", blockers: [], retryPolicy: "IDEMPOTENT",
  nextAction: "HANDOFF_ONLY", outputArtifactId: `art-${"a".repeat(64)}`,
  createdAt: "2026-10-30T00:00:00Z", updatedAt: "2026-10-30T00:00:01Z",
};
const artifact: Artifact = {
  executionId: state.executionId, ticker: state.ticker, cutoff: state.cutoff,
  artifactId: state.outputArtifactId!, kind: "REQUEST", securityId: "fixture",
  universeVersion: state.universeVersion, parentArtifactId: null, inputArtifactIds: [],
  bodyHash: "b".repeat(64), body: { reference: "fixture", sha256: "c".repeat(64) },
};
const read = (e: ExecutionEnvelope, a: Artifact) => readHandoff(state.executionId, "VNM",
  { latestVerified: async () => e }, { readVerified: async () => a });

it("reads the bound output only", async () => {
  expect((await read(state, artifact)).artifact).toEqual(artifact);
  await expect(read(state, { ...artifact, ticker: "ACB" })).rejects.toThrow("ARTIFACT_SCOPE");
  await expect(read({ ...state, ticker: "ACB" }, artifact)).rejects.toThrow("EXECUTION_SCOPE");
});
it("does not expose a blocked handoff", async () => {
  const result = await read({ ...state, status: "BLOCKED", checkpoint: "IDENTITY_BOUND",
    outputArtifactId: null, blockers: ["MISSING_REQUEST"] }, artifact);
  expect(result.artifact).toBeNull();
});
