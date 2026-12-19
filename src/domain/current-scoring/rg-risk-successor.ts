import { RUBRICS } from "@/domain/scoring/methodology";
import { dateOnly } from "@/shared/time";

export const rgRiskMethodology = "wp6-risk-governance-research-v2.0.0";
const rubric = RUBRICS.find(row => row.id === "RG-RISK")!;

export const rgRiskSectorChannels = {
  BANK: ["regulatory", "operational", "cybersecurity", "legal", "relatedParty", "fx", "fraud", "other"],
  TECHNOLOGY: ["delivery", "cybersecurity", "legal", "relatedParty", "fx", "other"],
  CONSUMER: ["operational", "productSupply", "cybersecurity", "legal", "relatedParty", "fx", "other"],
} as const;

type Sector = keyof typeof rgRiskSectorChannels;
type Kind = "EXPOSURE" | "EVENT" | "IMPLEMENTATION" | "CONTROL_EFFECTIVENESS" | "COUNTEREVIDENCE" | "COVERAGE";
type Evidence = {
  id: string; sourceSha256: string; pointer: string; publicBy: string; availableBy: string; ticker: string; security: string;
  perimeter: string; kind: Kind; primary: boolean; statement: string;
};
type Channel = {
  family: string; consequence: string; owner: string; perimeter: string; exposure: string; transmission: string;
  loss: string; priorTreatment: string; materiality: string; horizon: string; refs: string[]; counter: string[];
  assessmentRole?: "MATERIAL_RESIDUAL" | "MONITOR";
  adverse: "NONE" | "ELEVATED" | "HIGH"; outsideBandPlausible: boolean;
  controlFinding?: string;
  controlLimitation?: string;
  control: { stage: "UNKNOWN" | "PLANNED" | "IMPLEMENTED" | "EVIDENCED_EFFECTIVE"; through?: string; refs: string[] };
  bound?: { assumptions: string; sensitivity: string; refs: string[]; effectivenessGap: string } &
    ({ upper: number; unit: string; reasonedBoundary?: never } | { upper?: never; unit?: never; reasonedBoundary: string });
};
type Proposal = {
  ticker: string; security: string; sector: Sector; cutoff: string; informationCutoff: string; freeze: string;
  revision: 0 | 1; previous?: string;
  points: number | null; rationale: string; higher: string; lower: string; limits: string;
  coverage: { family: string; finding: string; refs: string[] }[];
  channels: Channel[]; confidence: { points: number; rationale: string }[];
  detailed?: { primaryRefs: string[]; prerequisite: string; disconfirmingRefs: string[] };
  policyEscalation: boolean;
  freshnessOnly?: { channels: string[]; rationale: string };
};
type Review = {
  proposal: string; freeze: string; reviewer: string; analyst: string;
  disposition: "ACCEPT" | "REVISE" | "RETAIN_NR";
  checks: { id: string; finding: string; refs: string[] }[];
  blockers: { code: string; reason: string }[];
};
export type RgRiskCandidate = {
  purpose: "ISOLATED_RESEARCH"; methodology: typeof rgRiskMethodology;
  evidence: Evidence[]; proposal: Proposal; review?: Review; previous?: { proposal: Proposal; review: Review; evidence?: Evidence[] };
};
type Trust = {
  digest(value: unknown): string;
  scope(candidate: RgRiskCandidate): boolean;
  evidence(fact: Evidence): boolean;
  review(review: Review): boolean;
};
const validDay = (value: string) => {
  try { dateOnly(value); return true; } catch { return false; }
};
const sha = (s: string) => /^[a-f0-9]{64}$/.test(s);
const filled = (...values: string[]) => values.every(value => typeof value === "string" && value.trim().length > 0);
const confidenceLabels = ["evidenceQuality", "scopeCoverage", "temporalFit", "materialityRobustness", "reviewResolution"];
const excluded = new Set(["DEBT_PRINCIPAL", "ROLLOVER_SHORTFALL", "STRESS_SURVIVABILITY", "GROUP_FCF_LEVEL",
  "INDUSTRY_DEMAND", "VALUATION_LEVEL", "DILUTION_VALUE"]);

export function assessRgRisk(candidate: RgRiskCandidate, trust: Trust) {
  const { proposal: p, review, evidence, previous } = candidate;
  const scope = { ticker: p.ticker, security: p.security, sector: p.sector, cutoff: p.cutoff, informationCutoff: p.informationCutoff };
  const families: readonly string[] | undefined = Object.hasOwn(rgRiskSectorChannels, p.sector) ? rgRiskSectorChannels[p.sector] : undefined;
  const base = { methodology: rgRiskMethodology, scope, freeze: p.freeze, proposal: trust.digest(p), researchOnly: true, formalResidualRisk: "NOT_RATED",
    publicationAuthorized: false, productionEligible: false } as const;
  if (candidate.methodology !== rgRiskMethodology || candidate.purpose !== "ISOLATED_RESEARCH" || !families ||
      !/^[A-Z]{3}$/.test(p.ticker) || !filled(p.security) || !validDay(p.cutoff) || !validDay(p.informationCutoff) ||
      p.cutoff > p.informationCutoff || p.freeze !== trust.digest({ scope, evidence }) || !trust.scope(candidate)) {
    return { ...base, status: "REJECTED" as const, freshnessOnly: null, points: null, band: null, confidence: null, gaps: ["SCOPE_OR_FREEZE"] };
  }

  const facts = new Map(evidence.map(fact => [fact.id, fact]));
  const usable = (refs: string[], kind?: Kind, perimeter?: string) => refs.length > 0 && refs.every(ref => {
    const fact = facts.get(ref);
    return !!fact && (!kind || fact.kind === kind) && (!perimeter || fact.perimeter === perimeter);
  });
  const gaps: string[] = [];
  const add = (invalid: boolean, code: string) => { if (invalid) gaps.push(code); };
  add(facts.size !== evidence.length || evidence.some(fact => !filled(fact.id, fact.pointer, fact.perimeter, fact.statement) ||
    fact.ticker !== p.ticker || fact.security !== p.security || !sha(fact.sourceSha256) || !validDay(fact.publicBy) ||
    !validDay(fact.availableBy) || fact.publicBy > fact.availableBy || fact.availableBy > p.informationCutoff ||
    !trust.evidence(fact)), "EVIDENCE_QUALIFICATION");
  add(p.coverage.length !== families.length || families.some(family =>
    p.coverage.filter(row => row.family === family && filled(row.finding) && usable(row.refs)).length !== 1), "SECTOR_COVERAGE");
  const reviewValid = (subject: Proposal, r?: Review, reviewFacts = facts) => !!r && filled(r.analyst, r.reviewer) &&
    r.analyst !== r.reviewer && r.proposal === trust.digest(subject) && r.freeze === subject.freeze && trust.review(r) &&
    r.checks.length === 6 && r.checks.every((check, index) => check.id === `RV0${index + 1}` &&
      filled(check.finding) && (check.refs.length ? check.refs.every(ref => reviewFacts.has(ref)) : index === 1 || r.disposition === "REVISE")) &&
    r.blockers.every(blocker => /^RB0[1-5]$/.test(blocker.code) && filled(blocker.reason));
  add(!reviewValid(p, review) || (p.revision === 0 ? !!previous || !!p.previous :
    p.revision !== 1 || !previous || previous.proposal.revision !== 0 || !!previous.proposal.previous ||
    p.previous !== trust.digest(previous.proposal) ||
    previous.proposal.freeze !== trust.digest({ scope, evidence: previous.evidence ?? evidence }) ||
    trust.digest({ ticker: previous.proposal.ticker, security: previous.proposal.security, sector: previous.proposal.sector,
      cutoff: previous.proposal.cutoff, informationCutoff: previous.proposal.informationCutoff }) !== trust.digest(scope) ||
    !reviewValid(previous.proposal, previous.review, new Map((previous.evidence ?? evidence).map(fact => [fact.id, fact]))) || previous.review.disposition !== "REVISE" ||
    !previous.review.blockers.length), "INDEPENDENT_REVIEW_OR_REVISION_BINDING");
  add(!filled(p.rationale, p.higher, p.lower, p.limits) || p.confidence.length !== 5 ||
    p.confidence.some(item => ![0, 1, 2].includes(item.points) || !filled(item.rationale)), "REASONING_OR_CONFIDENCE");
  add(p.policyEscalation, "REFER_TO_RISK_POLICY");

  const consequences = p.channels.map(channel => channel.consequence.trim().toUpperCase().replace(/[\s-]+/g, "_"));
  add(new Set(consequences).size !== consequences.length || consequences.some(key => !key || excluded.has(key)) ||
    p.channels.some(c => c.owner !== "RG-RISK" || !families.includes(c.family) ||
      !filled(c.perimeter, c.exposure, c.transmission, c.loss, c.priorTreatment, c.materiality, c.horizon) ||
      !usable(c.refs, undefined, c.perimeter) || !c.refs.some(ref => ["EXPOSURE", "EVENT"].includes(facts.get(ref)?.kind ?? "")) ||
      !usable(c.counter, "COUNTEREVIDENCE", c.perimeter)), "DISTINCT_CHANNEL_OR_COUNTEREVIDENCE");
  add(p.channels.some(c => c.assessmentRole === "MONITOR" && c.adverse !== "NONE"), "MONITOR_ADVERSE_SCOPE");
  add(p.channels.some(c => c.outsideBandPlausible), "MATERIAL_UNCERTAINTY");
  const effective = (c: Channel) => c.control.stage === "EVIDENCED_EFFECTIVE" && c.control.through === p.cutoff &&
    usable(c.control.refs, "CONTROL_EFFECTIVENESS", c.perimeter);
  const bounded = (c: Channel) => c.control.stage === "IMPLEMENTED" && usable(c.control.refs, "IMPLEMENTATION", c.perimeter) &&
    !!c.bound && (c.bound.upper === undefined ? filled(c.bound.reasonedBoundary) :
      Number.isFinite(c.bound.upper) && c.bound.upper >= 0 && filled(c.bound.unit)) &&
    filled(c.bound.assumptions, c.bound.sensitivity, c.bound.effectivenessGap) &&
    usable(c.bound.refs, undefined, c.perimeter) && c.bound.refs.some(ref => facts.get(ref)?.kind === "EXPOSURE");
  add(p.channels.some(c => c.control.stage === "EVIDENCED_EFFECTIVE" && !effective(c) ||
    c.control.stage === "IMPLEMENTED" && !usable(c.control.refs, "IMPLEMENTATION", c.perimeter)), "CONTROL_CLAIM_UNQUALIFIED");

  const points = p.points;
  const band = rubric.bands.find(row => points !== null && points === row.min)?.label ?? null;
  const residual = p.channels.filter(channel => channel.assessmentRole !== "MONITOR");
  const high = residual.some(c => c.adverse === "HIGH");
  const elevated = residual.some(c => c.adverse === "ELEVATED");
  if (points !== null) {
    add(review?.disposition !== "ACCEPT" || !!review.blockers.length, "REVIEW_NOT_ACCEPTED");
    add(!band || !residual.length || points === 0 && !high || points === 1 && (!elevated || high) ||
      points === 2 && (!elevated || high) || points >= 3 && (elevated || high), "CANONICAL_BAND");
    add(points >= 2 && residual.some(c => !effective(c) && !bounded(c)), "CONTROL_OR_DOWNSIDE_BOUND");
    const detailed = p.detailed;
    add(points === 4 && (!p.channels.every(effective) || !detailed ||
      detailed.prerequisite !== rubric.maximumPrerequisite || !usable(detailed.primaryRefs) ||
      !detailed.primaryRefs.every(ref => facts.get(ref)?.primary) ||
      !usable(detailed.disconfirmingRefs, "COUNTEREVIDENCE")), "MAXIMUM_PREREQUISITE");
  } else {
    add(review?.disposition !== "RETAIN_NR" || !review.blockers.length, "NR_REVIEW_REQUIRED");
  }
  const freshness = p.freshnessOnly;
  if (freshness) {
    add(points !== null || p.sector !== "BANK" || !filled(freshness.rationale) || !freshness.channels.length ||
      new Set(freshness.channels).size !== freshness.channels.length ||
      freshness.channels.some(key => !p.channels.some(channel => channel.consequence === key &&
        channel.control.stage === "IMPLEMENTED" && usable(channel.control.refs, "IMPLEMENTATION", channel.perimeter))),
      "FRESHNESS_ONLY_SCOPE_UNQUALIFIED");
  }
  const qualifiedFreshness = gaps.length === 0 && freshness ? {
    channels: [...freshness.channels], rationale: freshness.rationale, gap: "RESIDUAL_CONTROL_EFFECTIVENESS_UNQUALIFIED",
  } as const : null;
  const substantiveNr = new Set(["SECTOR_COVERAGE", "MATERIAL_UNCERTAINTY"]);
  const confirmed = points !== null && gaps.length === 0;
  const retainedNr = points === null && gaps.every(code => substantiveNr.has(code));
  const status = confirmed ? "CONFIRMED_CURRENT" as const : retainedNr ? "N/R" as const : "BLOCKED" as const;
  return { ...base, status, freshnessOnly: qualifiedFreshness, points: confirmed ? points : null,
    band: confirmed ? band : null,
    confidence: confirmed || retainedNr ? { total: p.confidence.reduce((sum, item) => sum + item.points, 0),
      dimensions: p.confidence.map((item, index) => ({ ...item, dimension: confidenceLabels[index] })) } : null, gaps };
}
