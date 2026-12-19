import type { ExecutionEnvelope } from "../domain/agent";
export interface AgentRuntime {
  resume(executionId: string): Promise<ExecutionEnvelope>;
}
