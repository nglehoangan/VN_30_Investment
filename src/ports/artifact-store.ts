import type { Artifact, ArtifactId } from "../domain/artifact";
export interface ArtifactStore {
  readVerified(id: ArtifactId, ticker: string): Promise<Artifact>;
}
