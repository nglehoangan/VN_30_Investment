import { readFileSync } from "node:fs";
import { expect, it } from "vitest";
import { retainedNoLater, retainedPublicBy } from "@/domain/current-scoring/annual-retention-clock";
import { amendmentSha256, methodology, resolveBankAnnualRiskRetention, triggerKinds,
  type RetentionRequest, type RetentionTrust } from "@/domain/current-scoring/bank-annual-risk-retention";
import { evaluateRiskGovernance, type RiskPacket } from "@/domain/current-scoring/risk-governance-research";
import { RISK_CHANNELS } from "@/domain/current-scoring/public-information-assessment";
import { snapshotHash as digest } from "@/infrastructure/fundamentals/snapshot-hash";
import { amendmentSha256 as clarificationHash, methodology as clarifiedMethod, resolveBankAnnualRiskRetention as clarified,
  type RetentionRequest as ClarifiedRequest } from "@/domain/current-scoring/bank-annual-risk-retention-v1-1";
import { bankAnnualRetentionTrustV11 } from "@/infrastructure/source-admission/bank-annual-retention-authority-v1-1";
import { bankAnnualRetentionTrust } from "@/infrastructure/source-admission/bank-annual-retention-authority";

const day = (date: string) => ({ precision: "DATE_ONLY" as const, date, timezone: "Asia/Ho_Chi_Minh" as const });
const stamp = (value: string) => ({ precision: "TIMESTAMP" as const, value });
const dates = { registration: "2026-12-04T00:00:00.000Z", execution: "2026-12-04T01:00:00.000Z",
  direct: "2026-12-04T01:30:00.000Z", review: "2026-12-04T03:00:00.000Z", annual: "2026-04-05T09:00:00.000Z" };
function fixture(version = { methodology, amendmentSha256 }) {
  const read = (name: string) => JSON.parse(readFileSync(
    `docs/fundamental-data-engine/fpt-risk-governance/v1.0/${name}.json`, "utf8"));
  const freeze = { ...read("DATA_FREEZE_ANNUAL"), ticker: "TEST", sha256: "1".repeat(64) };
  const initial = { ...read("ANALYST_ASSESSMENT_ANNUAL"), ticker: "TEST", freeze: freeze.sha256 };
  const oldReview = { ...read("FINAL_REVIEW_ANNUAL"), proposal: digest(initial), freeze: freeze.sha256 };
  const packet: RiskPacket = { initial, initialReview: oldReview, finalReview: oldReview };
  const historical = evaluateRiskGovernance(freeze, packet,
    { classification: "CALCULATED", rows: [], joint: { base: null, downside: null, upside: null } }, digest, () => true)[1];
  const channels = historical.routes.A.model!.channels!;
  const scope = { ticker: "TEST", security: "TEST-SECURITY", sector: "BANK", rubric: "RG-RISK",
    purpose: "RETROSPECTIVE_RESEARCH", cutoff: "2026-11-30" };
  const evidence = { ref: "continuity", issued: day("2026-11-01"), received: day("2026-11-02") };
  const support = { ref: evidence.ref, finding: "Verified comparable implementation and scoped risk." };
  const request: RetentionRequest = {
    scope, manifest: "2".repeat(64), executable: "3".repeat(64), evaluatedAt: dates.review,
    annual: { scope: { ...scope, cutoff: freeze.cutoff }, assessment: historical, evidence: freeze.sha256,
      methodology: "wp6-v1.0", executable: "4".repeat(64), approval: day("2026-04-04"),
      informationCutoff: freeze.informationCutoff, period: "FY2025" },
    direct: { disposition: "NOT_RUN", routes: [] },
    currentEvidence: [evidence],
    pa05: { purpose: "ISOLATED_RESEARCH", sector: "BANK", cutoff: scope.cutoff, rubric: "RG-RISK",
      exactResearchScope: true, approvedPredecessor: false, candidate: null, support: [support],
      counterevidence: [support], rationale: "Scoped review", higher: "Bounded", lower: "Counterevidence",
      confidence: [1,1,1,1,1], review: { proposalSha256: "", checks: Array(6).fill("Reviewed") },
      channels: RISK_CHANNELS.map(channel => ({ channel, disposition: "BOUNDED_RISK", evidence: support,
        lossMechanism: "Mechanism", exposure: "Exposure", materiality: "Bounded", mitigation: "Implemented",
        controlLimitation: "Known limits", counterevidence: "Checked", owner: "RG-RISK", freshness: scope.cutoff,
        trigger: "Verified control outcome" })),
      continuity: { latestValidEligible: true, noBandReversingChange: true, review: support } },
    review: { analyst: "analyst", reviewer: "independent reviewer", reviewedAt: dates.review, revision: 0,
      validUntil: scope.cutoff, horizonReason: "Pinned cutoff assessment", confidence: { total: 4, rationale: "Separate" },
      dimensions: Array.from({ length: 6 }, (_, i) => ({ id: `RV0${i+1}`, finding: "Reviewed",
        refs: [evidence.ref] })), blockers: [], newAnnual: false, veto: false, materialEventPending: false,
      changes: channels.map(row => ({ channel: row.id, exposure: "Scoped", mechanism: "Transmission",
        consequence: "Bounded loss", bandImpact: "Bounded by control coverage", disposition: "MONITOR_BOUNDED",
        refs: [evidence.ref] })),
      perimeter: channels.map(row => ({ historicalId: row.id, currentId: row.id, owner: row.owner,
        consequence: row.consequenceType, comparison: { channel: "Same", population: "Comparable",
          exposure: "Comparable", consequence: "Same", scope: "Same", ownership: "Same" },
        counterevidence: [evidence.ref],
        ...(row.control.stage === "EVIDENCED_EFFECTIVE" ? { implementation: evidence.ref,
          historicalOutcome: { ref: row.control.refs.at(-1)!, issued: day("2026-04-01"),
            received: day("2026-04-02") } } : {}) })),
      resolvedGaps: [], triggers: Object.fromEntries(triggerKinds.map(key => [key,"Reassess"])) as RetentionRequest["review"]["triggers"] },
  };
  const entries = new Map<string, string>();
  const trust: RetentionTrust = { digest, registeredAt: (kind, subject) => entries.get(kind + subject) ?? null,
    evidence: () => true };
  function bind() {
    const { review, ...body } = request.pa05;
    review.proposalSha256 = digest(body);
    const { scope, manifest, executable, annual, direct, pa05, currentEvidence } = request;
    const registration = digest({ ...version, executable });
    const execution = digest({ scope, manifest, executable, registration });
    const receipt = digest(annual);
    const decision = digest({ execution, receipt, direct, pa05, currentEvidence, review: request.review });
    entries.clear();
    for (const [kind, subject] of Object.entries({ registration, execution, annual: receipt,
      direct: digest({ execution, direct }), review: decision })) {
      entries.set(kind + subject, dates[kind as keyof typeof dates]);
    }
    return { execution, receipt };
  }
  bind();
  return { request, trust, entries, bind, run: () => resolveBankAnnualRiskRetention(request, trust) };
}
type Fixture = ReturnType<typeof fixture>;
function rejects(name: string, gap: string, edit: (fixture: Fixture) => void) {
  it(name, () => {
    const f = fixture(); edit(f); f.bind();
    expect(f.run()).toMatchObject({ effectivePoints: null, gap });
  });
}
it("retains accepted annual points with no current assessor call, using provable date-only clocks", () => {
  const f = fixture();
  const result = f.run();
  expect(result).toMatchObject({ routing: "KEEP", effectivePoints: 2, directPoints: null, validity: "PROVISIONAL",
    direct: { disposition: "NOT_RUN" }, historicalConfidence: f.request.annual.assessment.confidence,
    applicabilityConfidence: { total: 4 }, authority: { historicalPIT: false, formalScoring: false } });
  expect(digest(result)).toBe(digest(fixture().run()));
});
rejects("insufficient review", "REVIEW_EVIDENCE_UNQUALIFIED", f => { f.request.review.dimensions.pop(); });
rejects("material deterioration", "MATERIAL_IMPACT_UNRESOLVED", f => { f.request.review.changes[0].disposition = "REASSESS"; });
rejects("band-reversing uncertainty", "MATERIAL_IMPACT_UNRESOLVED", f => { f.request.review.changes[0].disposition = "SUSPEND"; });
rejects("changed perimeter", "PERIMETER_NOT_COMPARABLE", f => { f.request.review.perimeter[0].owner = "OTHER"; });
rejects("new annual triggers reassessment", "NEW_ANNUAL_REASSESSMENT_REQUIRED", f => { f.request.review.newAnnual = true; });
rejects("unknown source availability", "REVIEW_EVIDENCE_UNQUALIFIED", f => {
  f.request.currentEvidence[0].issued = { precision: "UNKNOWN" };
});
rejects("earlier baseline expiry cannot be extended", "HORIZON_UNQUALIFIED", f => { f.request.annual.validUntil = "2026-11-29"; });
rejects("non-BANK scope", "BANK_RG_RISK_RESEARCH_SCOPE_REQUIRED", f => { f.request.scope.sector = "INDUSTRIAL"; });
rejects("known substantive direct gap cannot be suppressed", "KNOWN_DIRECT_GAP_UNRESOLVED", f => {
  f.request.direct = { disposition: "ASSESSED", routes: [{ route: "A", points: null, gaps: ["SUBSTANTIVE"], escalation: false }] };
});
rejects("PA05 must affirm continued applicability", "PA05_APPLICABILITY_REQUIRED", f => {
  f.request.pa05.continuity!.noBandReversingChange = false;
});
it("uses unchanged direct result including zero with native precedence", () => {
  const f = fixture();
  f.request.direct = { disposition: "ASSESSED", routes: [
    { route: "A", points: 3, gaps: [], escalation: false }, { route: "B", points: 0, gaps: [], escalation: false },
  ] };
  f.bind(); expect(f.run()).toMatchObject({ routing: "DIRECT", effectivePoints: 0 });
});
it("rejects missing registration, unauthorized execution and revoked annual trust", () => {
  for (const [kind, gap] of [["registration", "EXACT_RESEARCH_AUTHORITY_REQUIRED"],
    ["execution", "EXACT_RESEARCH_AUTHORITY_REQUIRED"], ["annual", "ACTIVE_ACCEPTED_ANNUAL_REQUIRED"]]) {
    const f = fixture();
    f.entries.delete([...f.entries.keys()].find(key => key.startsWith(kind))!);
    expect(f.run()).toMatchObject({ gap, effectivePoints: null });
  }
  expect(bankAnnualRetentionTrust(".", null, () => true).registeredAt("registration", "anything")).toBeNull();
});
it("rejects same-day ambiguous historical receipt without authenticated causal ordering", () => {
  const f = fixture();
  const outcome = f.request.review.perimeter.find(row => row.historicalOutcome)!.historicalOutcome!;
  outcome.received = day("2026-04-04");
  const { receipt } = f.bind();
  expect(f.run()).toMatchObject({ gap: "HISTORICAL_EFFECTIVENESS_UNQUALIFIED" });
  f.entries.set("causalOrdering" + digest({ relation: "RECEIPT_BEFORE_ANNUAL_APPROVAL", receipt,
    outcome, approval: f.request.annual.approval }), dates.review);
  expect(f.run()).toMatchObject({ effectivePoints: 2 });
});
it("preserves submillisecond ordering and compares date-only clocks in the recorded zone", () => {
  expect(retainedNoLater(stamp("2026-12-03T07:16:05.565263+00:00"), stamp("2026-12-03T07:16:05.565Z"))).toBe(false);
  expect(retainedNoLater(day("2026-11-01"), day("2026-11-02"))).toBe(true);
  expect(retainedNoLater(day("2026-11-01"), day("2026-11-01"))).toBe(false);
  expect(retainedNoLater(day("2026-11-02"), day("2026-11-01"), () => true)).toBe(false);
  expect(retainedPublicBy(day("2026-11-30"), "2026-11-30")).toBe(true);
  expect(retainedPublicBy(day("2026-12-01"), "2026-11-30")).toBe(false);
});

function clarificationFixture() {
  const f = fixture({ methodology: clarifiedMethod, amendmentSha256: clarificationHash });
  const request: ClarifiedRequest = f.request;
  request.review.perimeter.forEach(row => {
    row.continuity = { basis: "SCOPED_EVIDENCE_JUDGMENT", rationale: "Retained scope and verified changes support applicability.",
      refs: ["continuity"] };
    delete row.implementation;
  });
  f.bind();
  return { ...f, request, run: () => clarified(request, f.trust) };
}
type Clarified = ReturnType<typeof clarificationFixture>;
function directGap(f: Clarified, ...gaps: string[]) {
  f.request.direct = { disposition: "ASSESSED", routes: [{ route: "A", points: null, gaps, escalation: false }] };
}
function disclosure(f: Clarified, code: string, basis: "NEWER_DISCLOSURE_ONLY" | "ACCEPTED_LIMITATION_UNCHANGED") {
  f.request.review.dimensions[3].disclosureFindings = [
    { route: "A", code, basis, rationale: "Bound evidence establishes unchanged economic relevance and scope." },
  ];
}
const efficacyGap = "RESIDUAL_CONTROL_EFFECTIVENESS_UNQUALIFIED";
it("ABC03 01 keeps exact accepted points, band and confidence after qualifying review", () => {
  const f = clarificationFixture();
  expect(f.run()).toMatchObject({ routing: "KEEP", validity: "PROVISIONAL", effectivePoints: 2,
    historicalBand: f.request.annual.assessment.routes.A.model!.band,
    historicalConfidence: f.request.annual.assessment.confidence, applicabilityConfidence: { total: 4 } });
});
it("ABC03 02 accepts scoped judgment without a new implementation fact or measured outcome", () => {
  const f = clarificationFixture();
  f.trust.evidence = (_, __, role) => role !== "implementation";
  expect(f.run()).toMatchObject({ effectivePoints: 2 });
});
it("ABC03 03 binds a disclosure-only finding within review and retains exact direct gap", () => {
  const f = clarificationFixture();
  directGap(f, efficacyGap);
  disclosure(f, efficacyGap, "NEWER_DISCLOSURE_ONLY");
  f.bind();
  expect(f.request.review.resolvedGaps).toEqual([]);
  expect(f.run()).toMatchObject({ effectivePoints: 2, directPoints: null, direct: f.request.direct });
});
it("ABC03 04 retains NOT_RUN with null direct points", () => {
  const f = clarificationFixture();
  expect(f.run()).toMatchObject({ effectivePoints: 2, directPoints: null, direct: { disposition: "NOT_RUN", routes: [] } });
});
it("ABC03 05 uses unchanged accepted limitation with a supported rationale", () => {
  const f = clarificationFixture();
  directGap(f, "SCOPE_LIMITATION");
  disclosure(f, "SCOPE_LIMITATION", "ACCEPTED_LIMITATION_UNCHANGED");
  f.bind();
  expect(f.run()).toMatchObject({ effectivePoints: 2 });
});
it("ABC03 06 suspends an accepted limitation with changed relevance", () => {
  const f = clarificationFixture();
  directGap(f, "SCOPE_LIMITATION");
  disclosure(f, "SCOPE_LIMITATION", "ACCEPTED_LIMITATION_UNCHANGED");
  f.request.review.changes[0].disposition = "SUSPEND";
  f.bind();
  expect(f.run()).toMatchObject({ effectivePoints: null, gap: "MATERIAL_IMPACT_UNRESOLVED" });
});
it("ABC03 07 requires qualified substantive or mixed gap resolution", () => {
  const f = clarificationFixture();
  directGap(f, efficacyGap);
  f.bind();
  expect(f.run()).toMatchObject({ gap: "KNOWN_DIRECT_GAP_UNRESOLVED" });
  directGap(f, efficacyGap, "SUBSTANTIVE_GAP");
  disclosure(f, efficacyGap, "NEWER_DISCLOSURE_ONLY");
  f.bind(); expect(f.run()).toMatchObject({ gap: "KNOWN_DIRECT_GAP_UNRESOLVED" });
  f.request.review.resolvedGaps = [{ route: "A", code: "SUBSTANTIVE_GAP", refs: ["continuity"], rationale: "Qualified resolution" }];
  f.bind(); expect(f.run()).toMatchObject({ effectivePoints: 2 });
});
it("ABC03 08 rejects silence or an unbound independent review", () => {
  const f = clarificationFixture();
  f.request.review.perimeter[0].continuity!.refs = [];
  f.bind(); expect(f.run()).toMatchObject({ gap: "CONTROL_CONTINUITY_REVIEW_UNQUALIFIED" });
  f.request.review.reviewer = "Unbound replacement";
  expect(f.run()).toMatchObject({ gap: "INDEPENDENT_REVIEW_REQUIRED" });
});
it("ABC03 09 requires identified control-specific proof and rejects incomparable changed perimeter", () => {
  for (const need of ["MATERIAL_CHANGE", "CONTRADICTION", "MATERIAL_COVERAGE_GAP", "POTENTIAL_BAND_REVERSAL"] as const) {
    const f = clarificationFixture();
    const control = f.request.review.perimeter[0];
    control.continuity = { basis: "CONTROL_SPECIFIC_EVIDENCE", need, whyNeeded: "Affected control", rationale: "Qualified facts",
      refs: ["continuity"] };
    f.bind(); expect(f.run()).toMatchObject({ gap: "CURRENT_IMPLEMENTATION_UNQUALIFIED" });
    control.implementation = "continuity";
    f.bind(); expect(f.run()).toMatchObject({ effectivePoints: 2 });
    control.owner = "OTHER";
    f.bind(); expect(f.run()).toMatchObject({ gap: "PERIMETER_NOT_COMPARABLE" });
  }
});
it("ABC03 10 preserves deterioration, unresolved band risk, escalation and veto", () => {
  const f = clarificationFixture();
  for (const [disposition, routing] of [["REASSESS", "REASSESS"], ["SUSPEND", "SUSPEND"]] as const) {
    f.request.review.changes[0].disposition = disposition;
    f.bind(); expect(f.run()).toMatchObject({ routing, effectivePoints: null });
  }
  f.request.review.veto = true;
  f.bind(); expect(f.run()).toMatchObject({ gap: "MATERIAL_EVENT_REVIEW_OR_VETO" });
  directGap(f, "RISK_ESCALATION");
  f.request.direct.routes[0].escalation = true;
  f.bind(); expect(f.run()).toMatchObject({ gap: "POLICY_ESCALATION" });
});
it("ABC03 11 accepts a supported monitor with bounded band effect", () => {
  const f = clarificationFixture();
  f.request.review.changes[0].bandImpact = "Eligible evidence bounds observed incremental exposure.";
  f.bind(); expect(f.run()).toMatchObject({ effectivePoints: 2, validity: "PROVISIONAL" });
});
it("ABC03 12 rejects PA05 failure, unbound evidence, mismatched identity and old authorization", () => {
  const f = clarificationFixture();
  f.request.pa05.continuity!.noBandReversingChange = false;
  f.bind(); expect(f.run()).toMatchObject({ gap: "PA05_APPLICABILITY_REQUIRED" });
  f.request.annual.scope.security = "OTHER";
  f.bind(); expect(f.run()).toMatchObject({ gap: "ACTIVE_ACCEPTED_ANNUAL_REQUIRED" });
  f.request.scope.cutoff = "2026-11-29";
  expect(f.run()).toMatchObject({ gap: "EXACT_RESEARCH_AUTHORITY_REQUIRED" });
  const old = fixture();
  expect(clarified(old.request, old.trust)).toMatchObject({ gap: "EXACT_RESEARCH_AUTHORITY_REQUIRED" });
  expect(bankAnnualRetentionTrustV11(".", null, () => true).registeredAt("registration", "anything")).toBeNull();
});
it("ABC03 13 retains DATE_ONLY while rejecting overlapping receipt and unknown availability", () => {
  const f = clarificationFixture();
  expect(f.run()).toMatchObject({ effectivePoints: 2 });
  f.request.review.perimeter.find(row => row.historicalOutcome)!.historicalOutcome!.received = day("2026-04-04");
  f.bind(); expect(f.run()).toMatchObject({ gap: "HISTORICAL_EFFECTIVENESS_UNQUALIFIED" });
  f.request.currentEvidence[0].issued = { precision: "UNKNOWN" };
  f.bind(); expect(f.run()).toMatchObject({ gap: "REVIEW_EVIDENCE_UNQUALIFIED" });
});
it("ABC03 14 respects original limits, revocation and the next eligible annual", () => {
  const f = clarificationFixture();
  f.request.annual.validUntil = "2026-11-29";
  f.bind(); expect(f.run()).toMatchObject({ gap: "HORIZON_UNQUALIFIED" });
  f.request.review.newAnnual = true;
  f.bind(); expect(f.run()).toMatchObject({ routing: "REASSESS", gap: "NEW_ANNUAL_REASSESSMENT_REQUIRED" });
  f.entries.delete([...f.entries.keys()].find(key => key.startsWith("annual"))!);
  expect(f.run()).toMatchObject({ gap: "ACTIVE_ACCEPTED_ANNUAL_REQUIRED" });
});
it("ABC03 15 keeps the eligible current numeric result, including zero", () => {
  const f = clarificationFixture();
  f.request.direct = { disposition: "ASSESSED", routes: [
    { route: "A", points: 3, gaps: [], escalation: false }, { route: "B", points: 0, gaps: [], escalation: false },
  ] };
  f.bind(); expect(f.run()).toMatchObject({ routing: "DIRECT", effectivePoints: 0 });
});
it("ABC03 16 deterministic replay and original branch compatibility", () => {
  expect(digest(clarificationFixture().run())).toBe(digest(clarificationFixture().run()));
  const old = fixture();
  expect(old.run()).toMatchObject({ routing: "KEEP", effectivePoints: 2 });
  delete old.request.review.perimeter[0].implementation;
  old.bind(); expect(old.run()).toMatchObject({ gap: "CURRENT_IMPLEMENTATION_UNQUALIFIED" });
});

it("bridges an exact WP6 v2 freshness-only disposition through ABC03 without rerunning legacy scoring", async () => {
  const { resolveRgRiskEffectiveScore } = await import("@/domain/current-scoring/rg-risk-effective-score");
  const f = clarificationFixture();
  const mapping = f.request.review.perimeter.find(row => row.historicalOutcome)!;
  // Adapt the retained fixture's synthetic ownership for the exact bridge.
  const historicalChannel = f.request.annual.assessment.routes.A.model!.channels!.find(row => row.id === mapping.historicalId)!;
  historicalChannel.owner = "RG-RISK";
  mapping.owner = "RG-RISK";
  mapping.implementation = "continuity";
  mapping.continuity = { basis: "CONTROL_SPECIFIC_EVIDENCE", need: "MATERIAL_COVERAGE_GAP",
    whyNeeded: "Current outcome evidence is stale for this mechanism.", rationale: "Implementation remains evidenced.", refs: ["continuity"] };
  directGap(f, efficacyGap);
  disclosure(f, efficacyGap, "NEWER_DISCLOSURE_ONLY");
  const direct = { methodology: "wp6-risk-governance-research-v2.0.0", scope: {
    ticker: f.request.scope.ticker, security: f.request.scope.security, sector: "BANK",
    cutoff: f.request.scope.cutoff, informationCutoff: f.request.scope.cutoff },
    freeze: "f".repeat(64), proposal: "e".repeat(64), researchOnly: true, formalResidualRisk: "NOT_RATED",
    publicationAuthorized: false, productionEligible: false, status: "N/R", points: null, band: null,
    confidence: null, gaps: [], freshnessOnly: { channels: [mapping.consequence],
      rationale: "Only the dated outcome is missing.", gap: efficacyGap } } as const;
  const paired = () => {
    f.bind();
    f.entries.set("direct" + digest({ scope: direct.scope, freeze: direct.freeze, proposal: direct.proposal,
      manifest: f.request.manifest, disposition: f.request.direct }), dates.direct);
  };
  paired();
  const run = () => resolveRgRiskEffectiveScore({ ...direct, gaps: [], freshnessOnly: { ...direct.freshnessOnly, channels: [...direct.freshnessOnly.channels] } }, { input: f.request, trust: f.trust });
  expect(run()).toMatchObject({ effectivePoints: 2, validity: "PROVISIONAL", applicabilityConfidence: { total: 4 } });
  f.request.annual.validUntil = "2026-11-29";
  paired();
  expect(run().effectivePoints).toBeNull();
  delete f.request.annual.validUntil;
  directGap(f, efficacyGap, "SUBSTANTIVE");
  paired();
  expect(run().effectivePoints).toBeNull();
});
