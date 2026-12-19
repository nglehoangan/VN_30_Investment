import { amendmentSha256, methodology, type RetentionTrust } from "@/domain/current-scoring/bank-annual-risk-retention-v1-1";
import { snapshotHash } from "@/infrastructure/fundamentals/snapshot-hash";
import { instant } from "@/shared/time";
import { sourceBytes, type SourcePin } from "./registry";

type Kind = Parameters<RetentionTrust["registeredAt"]>[0];
const entrypoints = [
  "src/domain/current-scoring/bank-annual-risk-retention-v1-1.ts",
  "src/domain/current-scoring/annual-retention-clock.ts",
  "src/domain/current-scoring/public-information-assessment.ts",
  "src/infrastructure/source-admission/bank-annual-retention-authority-v1-1.ts",
];

/** The host supplies its own registry pin and governed evidence reader. Assessment input cannot register itself. */
export function bankAnnualRetentionTrustV11(root: string, registryPin: SourcePin | null,
  evidence: RetentionTrust["evidence"]): RetentionTrust {
  const load = (pin: SourcePin) => JSON.parse(sourceBytes(root, pin).toString());
  return {
    digest: snapshotHash,
    evidence,
    registeredAt(kind, subject) {
      if (!registryPin) return null;
      const registry = load(registryPin) as {
        contract: string; entries: { kind: Kind; subject: string; record: SourcePin }[];
      };
      if (registry.contract !== "vn30-annual-continuity-research-trust-v1") return null;
      const entries = registry.entries.filter(row => row.kind === kind && row.subject === subject);
      if (entries.length !== 1) return null;
      const record = load(entries[0].record);
      if (record.kind !== kind || record.subject !== subject || record.status !== "APPROVED" ||
          record.revoked === true || record.superseded === true) return null;
      if (kind === "registration") {
        const { executable, code, amendment, ownerDirection } = record;
        if (!Array.isArray(code) || new Set(code.map((pin: SourcePin) => pin.path)).size !== code.length ||
            !entrypoints.every(path => code.some((pin: SourcePin) => pin.path === path)) ||
            executable !== snapshotHash(code) || subject !== snapshotHash({ methodology, amendmentSha256, executable }) ||
            amendment?.sha256 !== amendmentSha256 || !ownerDirection) return null;
        for (const pin of [...code, amendment]) sourceBytes(root, pin);
        if (!sourceBytes(root, ownerDirection).toString().includes(
          `Accept and register exact VN30 Annual Baseline Continuity research executable ${executable} for ${methodology}`
        )) return null;
      }
      return instant(record.recordedAt);
    },
  };
}
