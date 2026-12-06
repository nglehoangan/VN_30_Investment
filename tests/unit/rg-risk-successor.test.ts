import { createHash } from "node:crypto";
import { describe, expect, it } from "vitest";
import { assessRgRisk, rgRiskMethodology, rgRiskSectorChannels, type RgRiskCandidate } from "@/domain/current-scoring/rg-risk-successor";
import { resolveRgRiskEffectiveScore } from "@/domain/current-scoring/rg-risk-effective-score";

const digest = (value: unknown) => createHash("sha256").update(JSON.stringify(value)).digest("hex");
const trust = { digest, scope: () => true, evidence: () => true, review: () => true };
function candidate(sector: RgRiskCandidate["proposal"]["sector"] = "BANK"): RgRiskCandidate {
  const scope = { ticker: "XYZ", security: "test-security", sector, cutoff: "2026-11-30", informationCutoff: "2026-11-30" };
  const family = rgRiskSectorChannels[sector][0];
  const evidence = (["EXPOSURE", "IMPLEMENTATION", "COUNTEREVIDENCE", "CONTROL_EFFECTIVENESS"] as const).map(kind =>
    ({ id: kind, kind, sourceSha256: digest(kind), ticker: scope.ticker, security: scope.security,
      pointer: "/fact", perimeter: "tested unit", statement: kind, primary: true, publicBy: scope.cutoff, availableBy: scope.cutoff }));
  const proposal: RgRiskCandidate["proposal"] = { ...scope, freeze: digest({ scope, evidence }), points: 2, revision: 0,
    rationale: "Elevated but bounded loss", higher: "Documented material incident", lower: "Implemented mitigations",
    limits: "No measured cutoff outcome", policyEscalation: false,
    confidence: Array.from({ length: 5 }, () => ({ points: 1, rationale: "Scoped evidence" })),
    coverage: rgRiskSectorChannels[sector].map(name => ({ family: name, finding: "Scoped review", refs: ["COUNTEREVIDENCE"] })),
    channels: [{ family, consequence: "damages", perimeter: "tested unit", owner: "RG-RISK", exposure: "Qualified exposure",
      transmission: "Payment", loss: "Contract damages", priorTreatment: "Unique", materiality: "Elevated",
      horizon: "One year", refs: ["EXPOSURE"], counter: ["COUNTEREVIDENCE"], adverse: "ELEVATED", outsideBandPlausible: false,
      control: { stage: "IMPLEMENTED", refs: ["IMPLEMENTATION"] }, bound: { upper: 10, unit: "VND billion",
        assumptions: "Contractual cap", sensitivity: "Test gross ceiling", refs: ["EXPOSURE"], effectivenessGap: "Band unchanged at cap" } }],
  };
  return { methodology: rgRiskMethodology, purpose: "ISOLATED_RESEARCH", proposal, evidence, review: {
    proposal: digest(proposal), freeze: proposal.freeze, reviewer: "reviewer", analyst: "analyst", disposition: "ACCEPT",
    blockers: [], checks: Array.from({ length: 6 }, (_, i) => ({ id: `RV0${i + 1}`, finding: "Checked", refs: ["EXPOSURE"] })),
  } };
}
function assess(value: RgRiskCandidate) {
  value.review!.proposal = digest(value.proposal);
  return assessRgRisk(value, trust);
}

describe("WP6 RG-RISK successor", () => {
  it.each(["BANK", "TECHNOLOGY", "CONSUMER"] as const)("qualifies bounded implementation in %s deterministically", sector => {
    const value = candidate(sector);
    expect(assess(value)).toMatchObject({ points: 2, confidence: { total: 5 }, productionEligible: false });
    expect(assess(value)).toEqual(assess(value));
  });
  it("requires fresh detailed evidence for 4", () => {
    const value = candidate();
    value.proposal.points = 4;
    const channel = value.proposal.channels[0];
    channel.adverse = "NONE";
    expect(assess(value).gaps).toContain("MAXIMUM_PREREQUISITE");
    channel.control = { stage: "EVIDENCED_EFFECTIVE", through: value.proposal.cutoff, refs: ["CONTROL_EFFECTIVENESS"] };
    value.proposal.detailed = { prerequisite: "Only residual risk after category-specific analysis",
      primaryRefs: ["EXPOSURE"], disconfirmingRefs: ["COUNTEREVIDENCE"] };
    expect(assess(value).points).toBe(4);
  });
  it.each([
    [1, "ELEVATED", "ELEVATED_WEAK"],
    [3, "NONE", "MODERATE"],
  ] as const)("accepts canonical band %s with qualified support", (points, adverse, band) => {
    const value = candidate();
    value.proposal.points = points;
    value.proposal.channels[0].adverse = adverse;
    expect(assess(value)).toMatchObject({ points, band });
  });
  it.each([-1, 1.5, 5])("rejects out-of-band points %s", points => {
    const value = candidate();
    value.proposal.points = points;
    expect(assess(value)).toMatchObject({ points: null, gaps: expect.arrayContaining(["CANONICAL_BAND"]) });
  });
  it("preserves direct numeric zero", () => {
    const value = candidate();
    value.proposal.points = 0;
    value.proposal.channels[0].adverse = "HIGH";
    expect(resolveRgRiskEffectiveScore(assess(value))).toMatchObject({ effectivePoints: 0, validity: "CONFIRMED_CURRENT" });
  });
  it("rejects unbounded downside, planned controls, and independently reversible uncertainty", () => {
    const value = candidate();
    value.proposal.channels[0].control.stage = "PLANNED";
    value.proposal.channels[0].outsideBandPlausible = true;
    delete value.proposal.channels[0].bound;
    expect(assess(value)).toMatchObject({ points: null, gaps: expect.arrayContaining(["CONTROL_OR_DOWNSIDE_BOUND", "MATERIAL_UNCERTAINTY"]) });
  });
  it("rejects duplicate consequences, forbidden evidence, and invalid confidence", () => {
    const value = candidate();
    value.proposal.channels.push({ ...value.proposal.channels[0], consequence: "Damages " });
    value.proposal.confidence[0].points = 3;
    expect(assess(value).gaps).toEqual(expect.arrayContaining(["DISTINCT_CHANNEL_OR_COUNTEREVIDENCE", "REASONING_OR_CONFIDENCE"]));
    expect(assessRgRisk(value, { ...trust, evidence: () => false }).gaps).toContain("EVIDENCE_QUALIFICATION");
  });
  it("rejects tampered, expired-availability and untrusted review inputs", () => {
    const value = candidate();
    value.evidence[0].publicBy = "2026-12-01";
    expect(assess(value).status).toBe("REJECTED");
    const { ticker, security, sector, cutoff, informationCutoff } = value.proposal;
    value.proposal.freeze = digest({ scope: { ticker, security, sector, cutoff, informationCutoff }, evidence: value.evidence });
    value.review!.freeze = value.proposal.freeze;
    expect(assess(value).gaps).toContain("EVIDENCE_QUALIFICATION");
    expect(assessRgRisk(candidate(), { ...trust, review: () => false }).gaps).toContain("INDEPENDENT_REVIEW_OR_REVISION_BINDING");
  });
  it("retains reviewed genuine N/R without history", () => {
    const value = candidate();
    value.proposal.points = null;
    value.proposal.channels[0].outsideBandPlausible = true;
    value.review!.disposition = "RETAIN_NR";
    value.review!.blockers = [{ code: "RB03", reason: "Unbounded effect" }];
    const result = resolveRgRiskEffectiveScore(assess(value));
    expect(result).toMatchObject({ direct: { status: "N/R", points: null }, effectivePoints: null });
  });
});

it("replaces only an independently qualified RG-RISK row in an isolated 23-rubric scorecard", async () => {
  const { RUBRICS } = await import("@/domain/scoring/methodology");
  const { compareRgRiskScorecard } = await import("@/domain/current-scoring/rg-risk-scorecard-regression");
  const value = candidate();
  const rows = RUBRICS.map(row => ({ id: row.id, max: row.max, points: row.id === "RG-RISK" ? 1 : 0,
    originalScope: "retained" }));
  const baseline = { ...value.proposal, rows };
  const result = compareRgRiskScorecard(baseline, value, trust);
  expect(result).toMatchObject({ status: "ISOLATED_COMPARISON", historicalCoverage: { confirmedScore: 1 },
    coverage: { confirmedScore: 2, ratedMaxPoints: 100, ratedRubricCount: 23 },
    fullResearchScore: 2, fullOfficialScore: null, eligibleForRanking: false, actionabilityAuthorized: false });
  if (result.status !== "ISOLATED_COMPARISON") throw Error(result.status);
  expect(result.rows.every((row, index) => row.id === "RG-RISK" || row === rows[index])).toBe(true);
  delete value.review;
  expect(compareRgRiskScorecard(baseline, value, trust)).toMatchObject({ status: "ASSESSMENT_UNQUALIFIED" });
});

it("accepts a defensible qualitative downside boundary without a universal loss amount", () => {
  const value = candidate();
  value.proposal.channels[0].bound = {
    reasonedBoundary: "Only this scoped class of contractual obligations is supported by the retained evidence.",
    assumptions: "The observed obligation does not extend to unrelated contracts.",
    sensitivity: "Wider enforceable obligations would reverse the band.",
    refs: ["EXPOSURE", "COUNTEREVIDENCE"],
    effectivenessGap: "The obligation boundary does not depend on a measured outcome.",
  };
  expect(assess(value).points).toBe(2);
});

it("links one revised evidence freeze to the exact independently reviewed predecessor", () => {
  const value = candidate();
  const initial = structuredClone(value.proposal);
  const initialEvidence = structuredClone(value.evidence);
  const initialReview = { ...structuredClone(value.review!), disposition: "REVISE" as const,
    blockers: [{ code: "RB01", reason: "Incomplete factual mapping." }] };
  value.evidence[0].statement += " Restored retained obligation scope.";
  const { ticker, security, sector, cutoff, informationCutoff } = value.proposal;
  value.proposal.freeze = digest({ scope: { ticker, security, sector, cutoff, informationCutoff }, evidence: value.evidence });
  value.proposal.previous = digest(initial);
  value.proposal.revision = 1;
  value.review!.freeze = value.proposal.freeze;
  value.previous = { proposal: initial, review: initialReview, evidence: initialEvidence };
  expect(assess(value).points).toBe(2);
  initialEvidence[0].statement += " Changed.";
  expect(assess(value).gaps).toContain("INDEPENDENT_REVIEW_OR_REVISION_BINDING");
});
