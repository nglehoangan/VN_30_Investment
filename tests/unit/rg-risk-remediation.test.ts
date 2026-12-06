import { createHash } from "node:crypto";
import { readFileSync } from "node:fs";
import { expect, it } from "vitest";
import { assessRgRisk, type RgRiskCandidate } from "@/domain/current-scoring/rg-risk-successor";
import { snapshotHash } from "@/infrastructure/fundamentals/snapshot-hash";

const report = "docs/fundamental-data-engine/vn30-research-consolidation/system-consolidation-v1.0/";
const packet = JSON.parse(readFileSync(report + "RG_RISK_V2_INDEPENDENT_REVIEW_PACKET.json", "utf8")) as {
  reviewer: null; cases: { case: string; candidate: RgRiskCandidate; proposalSha256: string;
    sources: { path: string; sha256: string }[] }[];
};

it("binds one unsigned handoff across the six retained assessment windows", () => {
  expect(packet.reviewer).toBeNull();
  expect(packet.cases.map(row => row.case)).toEqual(["VNM_LEGACY_VIEW", "VNM_CUTOFF_VIEW", "ACB_NOVEMBER",
    "FPT_NOVEMBER", "TCB_FY2025", "TCB_NOVEMBER"]);
});
it.each(packet.cases)("$case executes the exact unsigned proposal and withholds points", row => {
  const pins = new Set(row.sources.map(source => {
    expect(createHash("sha256").update(readFileSync(source.path)).digest("hex"), source.path).toBe(source.sha256);
    return source.sha256;
  }));
  expect(snapshotHash(row.candidate.proposal)).toBe(row.proposalSha256);
  expect(row.candidate.review).toBeUndefined();
  const trust = { digest: snapshotHash, scope: (value: RgRiskCandidate) => value === row.candidate,
    evidence: (item: RgRiskCandidate["evidence"][number]) => pins.has(item.sourceSha256), review: () => false };
  const outcome = assessRgRisk(row.candidate, trust);
  expect(outcome).toMatchObject({ status: "BLOCKED", points: null });
  expect(outcome.gaps).toContain("INDEPENDENT_REVIEW_OR_REVISION_BINDING");
  expect(assessRgRisk(row.candidate, trust)).toEqual(outcome);
});

it("verifies the five linked revisions and preserves the TCB November economic N/R disposition", () => {
  const revised = JSON.parse(readFileSync(report + "RG_RISK_V2_LINKED_REVISION_PACKET.json", "utf8"));
  expect(revised.originalPacket.sha256).toBe(createHash("sha256")
    .update(readFileSync(revised.originalPacket.path)).digest("hex"));
  expect(revised.cioReview.executableAuthorityAuthenticated).toBe(false);
  expect(createHash("sha256").update(revised.cioReview.authoredText).digest("hex")).toBe(revised.cioReview.sha256);
  expect(revised.cases).toHaveLength(6);
  for (const [index, row] of revised.cases.entries()) {
    const original = packet.cases[index];
    expect(row.case).toBe(original.case);
    expect(snapshotHash(row.candidate.proposal)).toBe(row.proposalSha256);
    for (const source of row.sources)
      expect(createHash("sha256").update(readFileSync(source.path)).digest("hex"), source.path).toBe(source.sha256);
    if (index === 5) {
      expect(row.candidate).toEqual(original.candidate);
      expect(row.cioDisposition).toBe("RETAIN_NR");
      expect(row.freshnessOnlyContinuity).toBe("NOT_QUALIFIED");
    } else {
      expect(row.candidate.proposal).toMatchObject({ revision: 1, previous: original.proposalSha256 });
      expect(row.predecessor.freeze).toBe(original.candidate.proposal.freeze);
    }
    expect(assessRgRisk(row.candidate, { digest: snapshotHash, scope: () => true,
      evidence: item => row.sources.some((source: { sha256: string }) => source.sha256 === item.sourceSha256),
      review: () => false })).toMatchObject({ status: "BLOCKED", points: null,
      gaps: expect.arrayContaining(["INDEPENDENT_REVIEW_OR_REVISION_BINDING"]) });
  }
});
