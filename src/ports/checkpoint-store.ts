import type { ExecutionEnvelope } from "../domain/agent";
export interface CheckpointStore {
  latestVerified(executionId: string): Promise<ExecutionEnvelope>;
}
