import type { ArtifactId } from "../artifact";
import type { Checkpoint } from "../checkpoint";

export interface ExecutionEnvelope {
  readonly executionId: string;
  readonly agent: string;
  readonly skill: string;
  readonly ticker: string;
  readonly cutoff: string;
  readonly universeVersion: string;
  readonly inputArtifactIds: readonly ArtifactId[];
  readonly checkpoint: Checkpoint;
  readonly status: "PENDING" | "RUNNING" | "COMPLETED" | "BLOCKED" | "FAILED"
    | "REVIEW_REQUIRED" | "APPROVAL_REQUIRED" | "CLOSED";
  readonly outputArtifactId: ArtifactId | null;
  readonly blockers: readonly string[];
  readonly nextAction: string;
  readonly retryPolicy: "IDEMPOTENT";
  readonly createdAt: string;
  readonly updatedAt: string;
}

export type HandoffType = "RESEARCH_HANDOFF" | "ASSESSMENT_HANDOFF"
  | "INCREMENTAL_SUCCESSOR_HANDOFF" | "PUBLICATION_HANDOFF"
  | "HISTORICAL_REPLAY_HANDOFF" | "TEST_ONLY_HANDOFF";

export interface SkillRequest extends Pick<ExecutionEnvelope, "executionId" | "agent" | "skill"
  | "ticker" | "cutoff" | "universeVersion" | "inputArtifactIds"> {
  readonly purpose: "RETROSPECTIVE_RESEARCH";
  readonly sector: string;
  readonly handoffType: Exclude<HandoffType, "HISTORICAL_REPLAY_HANDOFF" | "TEST_ONLY_HANDOFF">;
  readonly sourceHash: string | null;
  readonly parentArtifactId: ArtifactId | null;
  readonly resumeCheckpoint: Checkpoint | null;
}
export interface SkillResult extends ExecutionEnvelope {
  readonly handoffType: SkillRequest["handoffType"];
  readonly bodyHash: string | null;
  readonly reusedArtifactIds: readonly ArtifactId[];
  readonly newlyCreatedArtifactIds: readonly ArtifactId[];
}

export type PeerMessage = Pick<SkillResult, "status" | "blockers" | "nextAction" | "outputArtifactId"
  | "bodyHash" | "reusedArtifactIds" | "newlyCreatedArtifactIds"> & {
  readonly affectedRubricIds?: readonly string[];
  readonly reusedRubricIds?: readonly string[];
};
