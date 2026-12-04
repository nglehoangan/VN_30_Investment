import { readFileSync } from "node:fs";
import { expect, it } from "vitest";
import { amendmentSha256, methodology, resolveBankRiskFreshnessCarry,
  type FreshnessRequest, type FreshnessTrust } from "@/domain/current-scoring/bank-risk-freshness-carry";
import { RISK_CHANNELS } from "@/domain/current-scoring/public-information-assessment";
import { evaluateRiskGovernance, thesisSensitivity, type RiskPacket } from "@/domain/current-scoring/risk-governance-research";
import { snapshotHash as digest } from "@/infrastructure/fundamentals/snapshot-hash";
import { bankRiskFreshnessTrust } from "@/infrastructure/source-admission/bank-risk-freshness-authority";

const dir = "docs/fundamental-data-engine/fpt-risk-governance/v1.0";
const read = (name: string) => JSON.parse(readFileSync(`${dir}/${name}.json`, "utf8"));
const asOf = "2026-12-04T09:00:00.000Z";
const registrationDate = "2026-12-04T07:00:00.000Z";
const grantDate = "2026-12-04T08:00:00.000Z";
const annualApproval = "2026-12-03T09:00:00.000Z";
const channel = { eps: 8, growth: .03, dilution: .02, payout: 0, exitMultiple: 8 };
const sensitivity = thesisSensitivity(100, { downside: channel, base: channel, upside: channel });
function fixture() {
  const annualFreeze = read("DATA_FREEZE_ANNUAL") as Parameters<typeof evaluateRiskGovernance>[0];
  annualFreeze.ticker = "TEST";
  annualFreeze.sha256 = "1".repeat(64);
  const currentFreeze = { ...annualFreeze, cutoff: "2026-11-30", informationCutoff: "2026-11-30", sha256: "2".repeat(64) };
  function packet(freeze: typeof annualFreeze): RiskPacket {
    const initial = read("ANALYST_ASSESSMENT_ANNUAL");
    Object.assign(initial, { ticker: freeze.ticker, cutoff: freeze.cutoff, freeze: freeze.sha256 });
    const review = { ...read("FINAL_REVIEW_ANNUAL"), proposal: digest(initial), freeze: freeze.sha256 };
    return { initial, initialReview: review, finalReview: review };
  }
  const historic = packet(annualFreeze);
  const current = packet(currentFreeze);
  const model = current.initial.candidates["RG-RISK"]!.A!;
  const controlled = model.channels!.find(row => row.control.stage === "EVIDENCED_EFFECTIVE")!;
  controlled.control.stage = "IMPLEMENTED";
  const evidence = (ref: string, availableBy = "2026-11-29") => ({ ref, availableBy, receivedAt: annualApproval });
  const support = { ref: "review", finding: "Evidence-backed comparison." };
  const request: FreshnessRequest = {
    scope: { ticker: "TEST", security: "SEC-TEST", sector: "BANK", rubric: "RG-RISK",
      purpose: "RETROSPECTIVE_RESEARCH", cutoff: currentFreeze.cutoff },
    evaluatedAt: asOf, manifest: currentFreeze.sha256, executable: "3".repeat(64), reasoned: { points: null },
    annual: { scope: { ticker: "TEST", security: "SEC-TEST", sector: "BANK", rubric: "RG-RISK",
      purpose: "RETROSPECTIVE_RESEARCH", cutoff: annualFreeze.cutoff }, assessment: "",
      evidence: annualFreeze.sha256, methodology: "wp6-risk-governance-research-v1.0.0", executable: "4".repeat(64),
      approvedAt: annualApproval, period: "FY2025", status: "APPROVED_RESEARCH_BASELINE" },
    pa05: { purpose: "ISOLATED_RESEARCH", sector: "BANK", rubric: "RG-RISK", cutoff: currentFreeze.cutoff,
      exactResearchScope: true, approvedPredecessor: false, candidate: null, support: [support],
      counterevidence: [support], rationale: "Reason", higher: "Higher", lower: "Lower",
      confidence: [1,1,1,1,1], review: { proposalSha256: "", checks: Array(6).fill("Checked") },
      channels: RISK_CHANNELS.map(key => ({ channel: key, disposition: "BOUNDED_RISK", evidence: support,
        lossMechanism: "Mechanism", exposure: "Exposure", materiality: "Bounded", mitigation: "Implemented",
        controlLimitation: "Scope", counterevidence: "Checked", owner: "RG-RISK",
        freshness: currentFreeze.cutoff, trigger: "New material evidence" })),
      continuity: { latestValidEligible: true, noBandReversingChange: true, review: support } },
    review: { analyst: "A", reviewer: "B", reviewedAt: asOf, validUntil: currentFreeze.cutoff,
      horizonReason: "Bounded through reviewed cutoff", revision: 0, blockers: [], adverse: [],
      dimensions: Array.from({ length: 6 }, (_, i) => ({ id: `RV0${i + 1}`, challenge: "Challenge",
        finding: "Finding", refs: [evidence("review")] })),
      freshnessFinding: "Only independent outcome recency is missing.",
      applicabilityConfidence: { total: 5, rationale: "Outcome recency limits confidence" },
      monitors: [{ evidence: evidence("review"), rationale: "Immaterial and tracked." }],
      controls: model.channels!.map(row => ({ route: "A", historicalId: row.id, currentId: row.id,
        comparison: { channel: "Same", population: "Same", exposure: "Bounded", consequence: "Same",
          scope: "Same", ownership: "Same" }, counterevidence: [evidence("review")],
        ...(row === controlled ? { effectiveness: { historicalOutcome: evidence(row.control.refs.at(-1)!, "2026-03-01"),
          currentImplementation: evidence(row.control.refs[0]!), rationale: "Current operation verified." } } : {}) })),
      triggers: { CONTROL_OUTCOME: "Review", CONTROL_CHANGE_OR_LAPSE: "Review", NEW_CHANNEL_OR_EXPOSURE: "Review",
        INCIDENT_OR_LOSS: "Review", ENFORCEMENT_OR_ESCALATION: "Review", RELATED_PARTY_OR_ECOSYSTEM_CHANGE: "Review",
        SOURCE_CORRECTION: "Review", AUTHORITY_REVOCATION: "Invalidate", VALIDITY_HORIZON: "Suspend" } },
  };
  const pin = new Map<string, string>();
  const trust: FreshnessTrust = { digest, registeredAt: (kind, value) => pin.get(kind + value) ?? null,
    evidence: () => true };
  const now: Parameters<typeof evaluateRiskGovernance> = [currentFreeze, current, sensitivity, digest, () => true];
  const prior: Parameters<typeof evaluateRiskGovernance> = [annualFreeze, historic, sensitivity, digest, () => true];
  request.annual.assessment = digest(evaluateRiskGovernance(...prior)[1]);
  function authorize() {
    current.initialReview.proposal = current.finalReview.proposal = digest(current.initial);
    const { review, ...proposal } = request.pa05;
    review.proposalSha256 = digest(proposal);
    const registration = digest({ methodology, amendmentSha256, executable: request.executable });
    const { scope, manifest, executable, annual, pa05, reasoned } = request;
    const execution = digest({ scope, manifest, executable, registration });
    const receipt = digest(annual);
    const decision = digest({ execution, receipt, current: evaluateRiskGovernance(...now)[1],
      historical: evaluateRiskGovernance(...prior)[1], pa05, reasoned, review: request.review });
    pin.clear();
    pin.set("registration" + registration, registrationDate);
    pin.set("execution" + execution, grantDate);
    pin.set("annual" + receipt, annualApproval);
    pin.set("review" + decision, asOf);
  }
  authorize();
  return { request, trust, model, current, controlled, pin, authorize,
    run: (legacy?: Parameters<typeof resolveBankRiskFreshnessCarry>[4]) =>
      resolveBankRiskFreshnessCarry(now, prior, request, trust, legacy) };
}
const legacyCarry = { validUntil: "2026-11-30", materialEvent: false, applicabilityReviewed: true,
  coverage: "RETAINED_ONLY" as const, rationale: "Legacy route gap only." };
type Fixture = ReturnType<typeof fixture>;
function rejection(name: string, mutate: (f: Fixture) => void) {
  it(name, () => { const f = fixture(); mutate(f); f.authorize(); expect(f.run()?.points).toBeNull(); });
}
it("01 legacy positive", () => {
  const f = fixture(); delete f.current.initial.candidates["RG-RISK"]; f.authorize();
  expect(f.run(legacyCarry)).toMatchObject({ points: 2, basis: "LATEST_VALID_HISTORICAL_ASSESSMENT" });
});
it("02 legacy negative", () => {
  const f = fixture(); delete f.current.initial.candidates["RG-RISK"]; f.authorize();
  expect(f.run({ ...legacyCarry, materialEvent: true })?.points).toBeNull();
  expect(f.run({ ...legacyCarry, validUntil: "2026-11-29" })?.points).toBeNull();
});
it("03 BANK freshness positive and deterministic", () => {
  const f = fixture();
  const result = f.run();
  expect(result).toMatchObject({ points: 2, currentReassessmentPoints: null, validity: "PROVISIONAL",
    applicabilityConfidence: { total: 5 }, confidence: { total: 7 }, direct: { points: null, validity: "N/R",
      routes: { A: { gaps: ["RESIDUAL_CONTROL_EFFECTIVENESS_UNQUALIFIED"] } } } });
  expect(digest(result)).toBe(digest(fixture().run()));
});
rejection("04 substantive efficacy failure", f => { f.trust.evidence = (_, __, kind) => kind !== "historicalOutcome"; });
rejection("05 additional gaps", f => { f.model.materialContradiction = true; });
rejection("06 unverified continuity", f => { f.trust.evidence = (_, __, kind) => kind !== "implementation"; });
rejection("07 material deterioration", f => { f.request.review.adverse.push("Material loss or unreviewed event"); });
rejection("08 escalation", f => { f.model.findings = [{ type: "REPORTING_RELIABILITY", fact: "audit", policy: "P", rationale: "Finding" }]; });
rejection("09 changed perimeter", f => { f.request.review.controls.pop(); });
rejection("10 invalid annual baseline", f => { f.request.annual.scope.security = "OTHER"; });
it("11 expiry boundary", () => {
  const f = fixture();
  expect(f.run()?.points).toBe(2);
  f.request.review.validUntil = "2026-11-29"; f.authorize(); expect(f.run()?.points).toBeNull();
  f.request.review.validUntil = "2026-11-30"; f.request.annual.originalValidUntil = "2026-11-29";
  f.authorize(); expect(f.run()?.points).toBeNull();
});
it("12 failed or unbound PA05", () => {
  const f = fixture();
  f.request.pa05.continuity!.noBandReversingChange = false; f.authorize(); expect(f.run()?.points).toBeNull();
  f.request.pa05.continuity!.noBandReversingChange = true; f.authorize();
  f.request.review.reviewer = "C"; expect(f.run()?.points).toBeNull();
});
it("13 scope restrictions", () => {
  for (const changes of [{ sector: "INDUSTRIAL" }, { rubric: "RG-UNC" }, { purpose: "COMPANY_ASSESSMENT_ONLY" }]) {
    const f = fixture(); Object.assign(f.request.scope, changes); f.authorize();
    expect(f.run()).not.toHaveProperty("freshnessProvenance");
  }
});
it("14 missing or incorrect authority", () => {
  const f = fixture(); f.pin.clear(); expect(f.run()?.points).toBeNull();
  f.authorize(); f.request.scope.security = "OTHER"; expect(f.run()?.points).toBeNull();
  expect(bankRiskFreshnessTrust(".", null, () => true).registeredAt("registration", "anything")).toBeNull();
});
it("15 numeric direct results keep priority", () => {
  const f = fixture();
  Object.assign(f.model, { points: 0, band: "HIGH", researchStatus: "HIGH" }); f.authorize(); expect(f.run()).toMatchObject({ points: 0, lifecycle: "CURRENT_DIRECT" });
  Object.assign(f.model, { points: 2, band: "ELEVATED_CONTROLLED", researchStatus: "ELEVATED_CONTROLLED" }); f.request.reasoned.points = 1; f.authorize();
  expect(f.run()).toMatchObject({ points: 1, lifecycle: "CURRENT_DIRECT" });
  f.request.reasoned.points = null;
  f.request.pa05.candidate = 1; f.request.pa05.observedSevereLoss = f.request.pa05.support[0];
  f.authorize(); expect(f.run()).toMatchObject({ points: 1, lifecycle: "CURRENT_DIRECT" });
});
it("16 exact score cap and predecessor preservation", () => {
  const f = fixture(); const before = digest(f.request.annual);
  expect(f.run()).toMatchObject({ points: 2, direct: { points: null } });
  expect(digest(f.request.annual)).toBe(before);
  f.request.annual.status = "PROVISIONAL"; f.authorize(); expect(f.run()?.points).toBeNull();
});
it("17 temporal safety", () => {
  const f = fixture(); f.request.evaluatedAt = "2026-12-04T06:00:00.000Z";
  expect(f.run()?.points).toBeNull();
});
