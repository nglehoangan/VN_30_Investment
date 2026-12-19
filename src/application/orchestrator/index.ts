import type { AgentRuntime } from "../../ports/agent-runtime";
import type { ArtifactStore } from "../../ports/artifact-store";
import type { CheckpointStore } from "../../ports/checkpoint-store";

/** Read-only consumer. The rollout host owns retry, locking and persistence. */
export async function readHandoff(id: string, ticker: string,
  checkpoints: CheckpointStore, artifacts: ArtifactStore) {
  const state = await checkpoints.latestVerified(id);
  if (state.executionId !== id || state.ticker !== ticker) throw Error("EXECUTION_SCOPE");
  if (state.status !== "COMPLETED" && state.status !== "CLOSED") return { state, artifact: null };
  if (!state.outputArtifactId) throw Error("OUTPUT_REQUIRED");
  const artifact = await artifacts.readVerified(state.outputArtifactId, ticker);
  if (artifact.executionId !== id || artifact.ticker !== ticker || artifact.artifactId !== state.outputArtifactId ||
      artifact.cutoff !== state.cutoff || artifact.universeVersion !== state.universeVersion ||
      JSON.stringify(artifact.inputArtifactIds) !== JSON.stringify(state.inputArtifactIds)) throw Error("ARTIFACT_SCOPE");
  return { state, artifact };
}

export type RolloutHost = AgentRuntime & ArtifactStore & CheckpointStore;
