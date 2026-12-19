import { amendmentSha256, methodology, type FreshnessTrust } from "@/domain/current-scoring/bank-risk-freshness-carry";
import { snapshotHash } from "@/infrastructure/fundamentals/snapshot-hash";
import { instant } from "@/shared/time";
import { sourceBytes, type SourcePin } from "./registry";

type Kind = Parameters<FreshnessTrust["registeredAt"]>[0];
const runtimeEntrypoints = [
  "src/domain/current-scoring/bank-risk-freshness-carry.ts",
  "src/infrastructure/source-admission/bank-risk-freshness-authority.ts",
  "src/domain/current-scoring/risk-governance-research.ts",
  "src/domain/current-scoring/public-information-assessment.ts",
];
type Entry = { kind: Kind; subject: string; record: SourcePin };

/** Internal host adapter. registryPin comes from the trusted deployment registry,
 * never from a request. A missing successor registration supplies no authority.
 * Evidence qualification belongs to the governed source reader.
 */
export function bankRiskFreshnessTrust(root: string, registryPin: SourcePin | null,
  evidence: FreshnessTrust["evidence"]): FreshnessTrust {
  return {
    digest: snapshotHash,
    evidence,
    registeredAt(kind, subject) {
      if (!registryPin) return null;
      const registry = JSON.parse(sourceBytes(root, registryPin).toString()) as {
        contract: string; entries: Entry[];
      };
      if (registry.contract !== "bank-wp6-research-trust-v1") return null;
      const matches = registry.entries.filter(entry => entry.kind === kind && entry.subject === subject);
      if (matches.length !== 1) return null;
      const record = JSON.parse(sourceBytes(root, matches[0].record).toString());
      if (record.kind !== kind || record.subject !== subject || record.status !== "APPROVED") return null;
      if (kind === "registration") {
        const { executable, code, amendment, ownerDirection } = record;
        if (!Array.isArray(code) || new Set(code.map((pin: SourcePin) => pin.path)).size !== code.length ||
            !runtimeEntrypoints.every(path => code.some((pin: SourcePin) => pin.path === path)) ||
            executable !== snapshotHash(code) || subject !== snapshotHash({ methodology, amendmentSha256, executable }) ||
            amendment?.sha256 !== amendmentSha256 || !ownerDirection) return null;
        for (const pin of [...code, amendment]) sourceBytes(root, pin);
        if (!sourceBytes(root, ownerDirection).toString().includes(
          `Accept and register exact BANK WP6 RG-RISK freshness-only research executable ${executable} for ${methodology}`
        )) return null;
      }
      return instant(record.recordedAt);
    },
  };
}
