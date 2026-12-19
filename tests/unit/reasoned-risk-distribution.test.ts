import { createHash } from "node:crypto";
import { describe, expect, it } from "vitest";
import { assessReasonedRiskDistribution, type ReasonedPacket } from "@/domain/current-scoring/reasoned-risk-distribution";

const digest = (value: unknown) => createHash("sha256").update(JSON.stringify(value)).digest("hex");
const scope = { ticker: "BANK-TEST", sector: "BANK", cutoff: "2026-11-30", freeze: "a".repeat(64),
  rubric: "CA-DIST" as const, purpose: "ISOLATED_RESEARCH", approvedPredecessor: false, authorizedResearchScope: true };
const fact = { kind: "FACT" as const, refs: ["paid"], statement: "Observed distribution and reporting." };
const calculated = { kind: "CALCULATED" as const, refs: ["paid"], statement: "Declared and paid distributions reconcile." };
const missing = { points: null, route: "INELIGIBLE" };
const proposal: ReasonedPacket["initial"] = { ...scope, revision: 0, points: 1, band: "Disciplined distribution/retention",
  actualDistribution: fact, support: [fact, calculated], counterevidence: [fact], uncertainties: [],
  rationale: "Capital and distributions were balanced.", higher: "At the maximum band.",
  lower: "Independent cash reconciliation supports the band.", confidence: [2,1,1,1,1] };
const usable = (ref: string) => ref === "paid";
function packet(p: ReasonedPacket["initial"] = proposal): ReasonedPacket {
  const review = { proposal: digest(p), freeze: p.freeze, revision: 0, disposition: "ACCEPTED_WITH_LIMITATIONS" as const,
    checks: Array.from({ length: 6 }, (_, i) => ({ id: `RV0${i+1}`, finding: "Reviewed retained evidence.", refs: ["paid"] })), blockers: [] };
  return { initial: p, initialReview: review, finalReview: review };
}
describe("reasoned research routing", () => {
  it("preserves detailed and existing Method A assessment identity even when fallback offers more points", () => {
    const detailed = { points: 0, route: "B", qualifiers: { version: "original" } };
    const methodA = { points: 0, route: "A", qualifiers: { version: "original" } };
    expect(assessReasonedRiskDistribution(scope, detailed, methodA, packet(), digest, usable).selected).toBe(detailed);
    expect(assessReasonedRiskDistribution(scope, missing, methodA, packet(), digest, usable).selected).toBe(methodA);
  });
  it("can select an eligible reasoned research candidate and preserves formal restrictions", () => {
    const row = assessReasonedRiskDistribution(scope, missing, missing, packet(), digest, usable).fallback;
    expect(row).toMatchObject({ points: 1, formalDistributionCapacity: "NOT_ASSESSED", productionEligible: false, publicationAuthorized: false });
  });
  it("rejects formal use, disabled scope and retroactive use on an approved predecessor", () => {
    for (const request of [{ ...scope, purpose: "FORMAL" }, { ...scope, authorizedResearchScope: false },
      { ...scope, approvedPredecessor: true }]) {
      const result = assessReasonedRiskDistribution(request, missing, missing, packet(), digest, usable);
      expect(result.selected).toBeNull();
      expect(result.fallback).toBeNull();
    }
  });
  it("rejects a low distribution band with missing-only support and invented capital classification", () => {
    const p = { ...proposal, points: 0, band: "Evidence does not demonstrate disciplined distribution",
      actualDistribution: undefined, support: [], estimatedCapital: fact };
    const row = assessReasonedRiskDistribution(scope, missing, missing, packet(p), digest, usable).fallback;
    expect(row?.gaps).toEqual(expect.arrayContaining(["AFFIRMATIVE_EVIDENCE_REASONING_OR_CONFIDENCE_REQUIRED",
      "OBSERVED_DISTRIBUTION_AND_ECONOMICS_REQUIRED", "CAPITAL_SENSITIVITY_CLASSIFICATION"]));
    expect(row?.points).toBeNull();
  });
  it("rejects low risk grades inferred from missing information and high grades relying on disclosed controls", () => {
    const request = { ...scope, rubric: "RG-RISK" as const };
    const p = { ...proposal, rubric: request.rubric, points: 0, band: "HIGH" };
    expect(assessReasonedRiskDistribution(request, missing, missing, packet(p), digest, usable).fallback?.gaps)
      .toContain("AFFIRMATIVE_ADVERSE_RISK_REQUIRED");
    const strong = { ...p, points: 3, band: "MODERATE", exposedControl: { state: "DISCLOSED" as const, evidence: fact } };
    expect(assessReasonedRiskDistribution(request, missing, missing, packet(strong), digest, usable).fallback?.gaps)
      .toContain("MITIGATION_AND_BOUNDED_EXPOSURE_REQUIRED");
    expect(assessReasonedRiskDistribution(request, missing, missing, packet({ ...strong,
      exposedControl: { state: "VERIFIED_EFFECTIVE", evidence: fact } }), digest, usable).fallback?.gaps)
      .toContain("USE_EXISTING_ROUTE_FOR_VERIFIED_EFFECTIVENESS");
  });
  it("rejects unexplained unknown exposure, after-cutoff sources and mismatched review identity", () => {
    const p = { ...proposal, uncertainties: [{ evidence: { kind: "UNKNOWN" as const, refs: [],
      statement: "Transaction amount unknown." }, materiality: "BOUNDED" as const, reasoning: "No support." }] };
    const bad = packet(p);
    bad.finalReview = { ...bad.finalReview, proposal: "bad" };
    expect(assessReasonedRiskDistribution(scope, missing, missing, bad, digest, () => false).fallback?.gaps).toEqual(
      expect.arrayContaining(["PROPOSAL_REVIEW_OR_REVISION_BINDING", "MATERIAL_UNCERTAINTY_COULD_REVERSE",
        "AFFIRMATIVE_EVIDENCE_REASONING_OR_CONFIDENCE_REQUIRED"]));
  });
});
