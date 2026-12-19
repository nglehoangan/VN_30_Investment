import { readFileSync } from "node:fs";
import { expect, it } from "vitest";
import { calculateScorecard } from "@/domain/current-scoring/scorecard";
import { snapshotHash } from "@/infrastructure/fundamentals/snapshot-hash";
import { assessRgRisk, rgRiskMethodology, type RgRiskCandidate } from "@/domain/current-scoring/rg-risk-successor";

const read = (path: string) => JSON.parse(readFileSync("docs/fundamental-data-engine/" + path, "utf8"));
const vnm = "vnm-publication-blocker-closure/2026-11-18/real-rehearsal/";
const acb = "acb-public-information-resolution/2026-11-30/";
const fpt = "fpt-risk-governance/v1.0/";
const tcb = "tcb-final-three/2026-12-04/";
const legacyVnm = read(vnm + "ISOLATED_SCORECARD.json");

it("replays all 23 VNM legacy rubric rows and anchors them to the publication receipt", () => {
  const actual = calculateScorecard(legacyVnm.input, snapshotHash);
  const receipt = read("vnm-pub04/2026-11-18/PUB04_PUBLICATION_RECEIPT.json");
  expect(snapshotHash(actual)).toBe(receipt.subject.scorecardHash);
  expect(actual.subcategories).toEqual(legacyVnm.subcategories);
  expect(actual.subcategories).toHaveLength(23);
  expect(actual.totalScore).toBe("43");
});

it("does not transfer November VNM operational knowledge into the October PIT view", () => {
  const current = read(vnm + "RUN_CONTEXT.json");
  expect(current.knownAt.slice(0, 10)).toBe("2026-11-18");
  expect(legacyVnm.asOf.slice(0, 10)).toBe("2026-10-30");
  const risk = legacyVnm.input.evidence.find((fact: { id: string }) => fact.id === "vnm-current-research:RG-RISK");
  expect(risk.publishedAt).toBeNull();
  expect(risk.time.availableAt.slice(0, 10)).toBe("2026-11-18");
  expect(risk.time.availableAt > legacyVnm.asOf).toBe(true);
});

const acbPacket = read(acb + "ACB_PUBLIC_INFORMATION_RESULT.json").risks.CURRENT.packet;
const fptModel = read(fpt + "ANALYST_REVISION_CURRENT.json").candidates["RG-RISK"].A;
const annual = read(tcb + "TCB_FY2025_RG_RISK_ACCEPTANCE_PROPOSAL.json").payload;
const acbSubject = read("acb-autonomous-production/2026-11-30/ACB_CA03_PERSISTED_SUBJECT.json").subject;
const fptSubject = read("fpt-consolidated-blocker-resolution/v1.0/FPT_CA03_PUBLICATION_OWNER_APPROVAL.json").subject;
const handoff = read("tcb-rg-risk-final-evidence/2026-12-04/TCB_RG_RISK_FINAL_INDEPENDENT_REVIEW_HANDOFF.json");

const cases = [
  { ticker: "VNM", security: legacyVnm.securityId, sector: "CONSUMER", cutoff: "2026-10-30", points: 1,
    rationale: legacyVnm.subcategories.find((row: { id: string }) => row.id === "RG-RISK").assessment.rationale,
    higher: "", lower: "", limits: "October availability must be independently qualified." },
  { ticker: "ACB", security: acbSubject.securityId, sector: "BANK", cutoff: "2026-11-30", points: acbPacket.candidate,
    rationale: acbPacket.rationale, higher: acbPacket.higher, lower: acbPacket.lower,
    limits: "Retained PA packet contains no successor-scope review or qualified numeric loss bound." },
  { ticker: "FPT", security: fptSubject.securityId, sector: "TECHNOLOGY", cutoff: "2026-11-13", points: fptModel.points,
    rationale: fptModel.rationale, higher: fptModel.higher, lower: fptModel.lower, limits: fptModel.limits },
  { ticker: "TCB", security: handoff.scope.security, sector: "BANK", cutoff: annual.economicCutoff, points: annual.points,
    rationale: "Retained annual proposal uses standalone historical economics.", higher: "", lower: "",
    limits: "Accepted annual WP6 proposal and outcome clocks need distinct successor evidence and review." },
  { ticker: "TCB", security: handoff.scope.security, sector: "BANK", cutoff: handoff.scope.cutoff, points: null,
    rationale: handoff.findings[5].finding, higher: handoff.findings[4].finding, lower: handoff.findings[3].finding,
    limits: "Unsigned independent-review handoff. Unresolved scope and economic consequence." },
] as const;

it.each(cases)("fails closed on an unconverted retained $ticker $cutoff proposal", row => {
  const { ticker, security, sector, cutoff, ...historical } = row;
  const scope = { ticker, security, sector, cutoff, informationCutoff: cutoff };
  const candidate: RgRiskCandidate = { purpose: "ISOLATED_RESEARCH", methodology: rgRiskMethodology,
    evidence: [], proposal: { ...scope, ...historical, freeze: snapshotHash({ scope, evidence: [] }),
      revision: 0, channels: [], coverage: [], confidence: [], policyEscalation: false } };
  // Scoped diagnostics. Original approval is preserved and confers no successor review.
  const trust = { digest: snapshotHash, scope: () => true, evidence: () => false, review: () => false };
  const result = assessRgRisk(candidate, trust);
  expect(result).toMatchObject({ points: null, status: "BLOCKED" });
  expect(result.gaps).toContain("INDEPENDENT_REVIEW_OR_REVISION_BINDING");
  expect(assessRgRisk(candidate, trust)).toEqual(result);
});
