import { readFileSync } from "node:fs";
import { expect, it } from "vitest";
import { REJ, resolveRej, validateRej, type Judgment, type ReasonablenessReview } from "@/domain/current-scoring/reasoned-economic-judgment";
import { fullCapitalResearchScore } from "@/domain/current-scoring/capital-allocation-research";

const root = "docs/fundamental-data-engine/fpt-capital-allocation/rej-v1.0/";
const json = (path: string) => JSON.parse(readFileSync(path, "utf8"));
const records = json(root + "ANALYST_ASSESSMENT.json").periods;
const reviews = json(root + "REASONABLENESS_REVIEW.json").periods;
const result = json(root + "FPT_REJ_RESULT.json");
const carry = json(root + "APPLICABILITY_REVIEW.json")["CA-REINV"];
const prior = json(root + "../targeted-evidence-update-2026-11-27/FPT_TARGETED_RESULT.json");
const eligible = new Set<string>(result.periods.current.eligible);
const annual = new Set<string>(result.periods.annual.eligible);
const ev = (statement: string) => ({ statement, refs: ["WP7"] });
const approved: ReasonablenessReview = {
  disposition: "ACCEPTED_WITH_LIMITATIONS", blockers: [],
  checks: Object.fromEntries([1,2,3,4,5,6].map(i => [`RV0${i}`, ev("Independent synthetic challenge.")])) as ReasonablenessReview["checks"],
};
const fixture: Judgment = {
  methodology: REJ, rubric: "CA-REINV", band: "PORTFOLIO_REASONABLE_MIXED",
  judgment: "A deployed plant serves the observed products. Reasonable mixed allocation across the portfolio.",
  facts: [ev("Plant and deployment are recorded.")], calculations: [ev("Portfolio cash calculated.")],
  estimates: [ev("Unit contribution bounded directionally without project IRR.")],
  support: [ev("Commissioned capacity and same-unit commercially relevant growth.")],
  counterevidence: [ev("Adverse cost escalation and low initial utilization.")],
  limitations: "Exact individual profit unobservable.", dependency: null, whyNoBand: null, confidence: [2,1,2,1,0],
};
it("accepts relevant portfolio links under incomplete individual outcomes and independently records low confidence", () => {
  expect(validateRej(fixture, approved, eligible).points).toBe(1);
  expect(validateRej({ ...fixture, confidence: [0,0,1,0,0] }, approved, eligible)).toMatchObject({
    points: 1, confidence: { total: 1 },
  });
});
it.each([
  ["foundational facts", { facts: [] }, "REJ_FOUNDATION_OR_SCOPE"],
  ["unqualified estimates", { estimates: [{ statement: "An arbitrary estimate.", refs: ["UNAVAILABLE"] }] }, "REJ_FOUNDATION_OR_SCOPE"],
  ["absence of harm", { support: [] }, "REJ_ECONOMIC_CASE"],
  ["counterevidence", { counterevidence: [] }, "REJ_FOUNDATION_OR_SCOPE"],
  ["maximum support", { band: "CONSISTENTLY_VALUE_ACCRETIVE" }, "REJ_REINV_MAXIMUM_PREREQUISITE"],
  ["wrong methodology", { methodology: "CA_DIL_ECONOMIC_DISCIPLINE_PILOT_V1_0" }, "REJ_METHOD_OR_BAND"],
  ["wrong sector scope via source lineage", { facts: [{ statement: "Another issuer", refs: ["ACB"] }] }, "REJ_FOUNDATION_OR_SCOPE"],
])("rejects %s", (_reason, change, gap) => {
  expect(validateRej({ ...fixture, ...change } as Judgment, approved, eligible)).toMatchObject({ points: null, gaps: [gap] });
});
it("allows the maximum only when distinct economic value creation is affirmatively reviewed", () => {
  expect(validateRej({ ...fixture, band: "CONSISTENTLY_VALUE_ACCRETIVE",
    maximum: ev("Verified incremental portfolio operating returns above economic cost across a cycle.") }, approved, eligible).points).toBe(2);
});
it("distinguishes evidenced zero, economic ambiguity and reviewer rejection of an unsupported assumption", () => {
  const adverse = { ...fixture, band: "REPEATED_WEAK_OR_DESTRUCTIVE",
    support: [ev("Actual recurring misallocation with repeated permanent impairment and idle acquired assets.")] };
  expect(validateRej(adverse, approved, eligible).points).toBe(0);
  expect(validateRej({ ...adverse, support: [] }, approved, eligible).points).toBeNull();
  const denied: ReasonablenessReview = { ...approved, disposition: "REJECTED",
    blockers: [{ code: "RB04", challenge: "Operating value attribution", requirement: "REJ09",
      defect: "Assumed capacity billing conflicts with actual mothballing.", effectOnBand: "Removes support for positive band.",
      alternative: "A portfolio decline does not itself prove repeated destructive decisions." }] };
  expect(validateRej(fixture, denied, eligible).gaps).toContain("REJ_REVIEW_NOT_ACCEPTED");
  const ambiguous = { ...fixture, band: null, dependency: null, whyNoBand: null };
  expect(validateRej(ambiguous, { ...denied, disposition: "RETAIN_NR" }, eligible).gaps).toContain("REJ_ECONOMIC_CASE");
});
it("uses economic proportionality without ranking based on isolated KPIs or fabricating cash benefits", () => {
  const issue = result.periods.current.dilution.economicIssue;
  expect(issue.verifiedIncrementalBenefits).toBeNull();
  expect(issue.verifiedNetProceeds).toBeNull();
  expect(issue.discountToMarketReference).toBeCloseTo(0.85876);
  expect(result.periods.current.dilution.compoundedScreen).toBeCloseTo(0.035005);
  const dil = records.current["CA-DIL"];
  expect(validateRej(dil, reviews.current["CA-DIL"], eligible).points).toBe(1);
  expect(validateRej(dil, reviews.current["CA-DIL"], annual).gaps).toContain("REJ_FOUNDATION_OR_SCOPE");
  expect(result.periods.annual.dilution.economicIssue).toBeNull();
  expect(validateRej({ ...dil, support: [] }, reviews.current["CA-DIL"], eligible).points).toBeNull();
});
it("requires a qualified subsequent review and preserves direct N/R with provisional annual eligibility", () => {
  const find = (period: string) => prior.capital[period].find((row: { id: string }) => row.id === "CA-REINV");
  const current = validateRej(records.current["CA-REINV"], reviews.current["CA-REINV"], eligible);
  const historical = validateRej(records.annual["CA-REINV"], reviews.annual["CA-REINV"], annual);
  const resolve = (review: typeof carry) => resolveRej(find("current"), find("annual"), current, historical, review, id => eligible.has(id));
  expect(resolve(carry)).toMatchObject({ points: 1, validity: "PROVISIONAL", currentReassessmentPoints: null });
  expect(resolve({ ...carry, applicable: false }).points).toBeNull();
  expect(resolve({ ...carry, validUntil: "2026-11-12" }).points).toBeNull();
  expect(resolve({ ...carry, status: "INVALIDATED", events: [{ ...carry.events[0], impact: "INVALIDATING" }] }).points).toBeNull();
  for (const route of ["B", "PROXY"]) {
    const existing = find("current");
    const higher = { ...existing, points: 0, validity: "CONFIRMED_CURRENT", routeQualification: { ...existing.routeQualification, route } };
    expect(resolveRej(higher, find("annual"), current, historical, carry, id => eligible.has(id)).points).toBe(0);
  }
});
it("preserves 21 effective objects, keeps historical baseline and labels cross-version comparisons", () => {
  const other = (rows: { id: string }[]) => rows.filter(row => !["CA-REINV","CA-DIL"].includes(row.id));
  expect(other(result.aggregation.effectiveScores)).toEqual(other(prior.aggregation.effectiveScores));
  expect(prior.aggregation.assessedPoints).toBe(45);
  expect(result.aggregation).toMatchObject({ completeResearchScore: 47, ratedWeight: 100, formalScore: null });
  expect(result.comparability).toMatch(/equivalence/);
  const withZero = result.scorecard.map((row: { id: string; points: number }) => row.id === "CA-DIL" ? { ...row, points: 0 } : row);
  expect(fullCapitalResearchScore(withZero)).toBe(46);
  expect(fullCapitalResearchScore(withZero.map((row: { id: string; points: number }) => row.id === "CA-DIL" ? { ...row, points: null } : row))).toBeNull();
});
it("rejects research owner approval at the formal executable authority", async () => {
  const { PinnedCurrentExecutableAuthority } = await import("@/infrastructure/source-admission/current-scoring-authority");
  const { manifestDigest } = await import("@/infrastructure/fundamentals/snapshot-hash");
  const path = "docs/03 SCORING/REJ_OWNER_APPROVAL.json";
  const authority = new PinnedCurrentExecutableAuthority(process.cwd(),
    { path, sha256: manifestDigest(readFileSync(path, "utf8")) }, { now: () => "2026-11-30T00:00:00Z" });
  await expect(authority.verify({} as never)).rejects.toMatchObject({ issues: [{ reason: "CURRENT_EXECUTABLE_APPROVAL_PENDING" }] });
});
