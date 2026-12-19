export type ArtifactId = `art-${string}`;
export interface Artifact {
  readonly artifactId: ArtifactId;
  readonly bodyHash: string;
  readonly ticker: string;
  readonly securityId: string;
  readonly universeVersion: string;
  readonly cutoff: string;
  readonly executionId: string;
  readonly kind: string;
  readonly inputArtifactIds: readonly ArtifactId[];
  readonly parentArtifactId: ArtifactId | null;
  readonly body: Readonly<{ reference: string; sha256: string }>;
}
