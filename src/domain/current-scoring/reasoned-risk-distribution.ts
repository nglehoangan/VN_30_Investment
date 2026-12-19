import { RUBRICS } from "@/domain/scoring/methodology";

export const REASONED_RISK_DISTRIBUTION = "reasoned-residual-risk-distribution-discipline-v1.0";
type Rubric = "RG-RISK" | "CA-DIST";
type Existing = { points: number | null; [key: string]: unknown };
type Evidence = { kind: "FACT" | "CALCULATED" | "ANALYST_ESTIMATE" | "ANALYST_JUDGMENT" | "UNKNOWN";
  refs: string[]; statement: string };
type Proposal = {
  rubric: Rubric; ticker: string; cutoff: string; sector: string; freeze: string; revision: 0 | 1; previous?: string;
  points: number | null; band: string | null; support: Evidence[]; counterevidence: Evidence[];
  uncertainties: { evidence: Evidence; materiality: "BOUNDED" | "COULD_REVERSE"; reasoning: string }[];
  exposedControl?: { state: "UNKNOWN" | "DISCLOSED" | "IMPLEMENTED" | "VERIFIED_EFFECTIVE"; evidence: Evidence };
  exposureBound?: { minimum: number; maximum: number; unit: string; treatment: Evidence };
  actualDistribution?: Evidence; estimatedCapital?: Evidence; adverseRiskEvidence?: Evidence;
  rationale: string; higher: string; lower: string; confidence: number[];
};
type Review = { proposal: string; freeze: string; revision: number;
  disposition: "ACCEPTED_WITH_LIMITATIONS" | "RETAIN_NR" | "REVISION_REQUIRED";
  checks: { id: string; finding: string; refs: string[] }[];
  blockers: { code: string; reason: string }[] };
export type ReasonedPacket = { initial: Proposal; initialReview: Review; revision?: Proposal; finalReview: Review };
type Request = { ticker: string; sector: string; cutoff: string; freeze: string; rubric: Rubric;
  purpose: string; approvedPredecessor: boolean; authorizedResearchScope: boolean };
const filled = (value: string) => typeof value === "string" && !!value.trim();

export function assessReasonedRiskDistribution(request: Request, detailed: Existing, methodA: Existing,
  packet: ReasonedPacket, digest: (value: unknown) => string, usable: (ref: string) => boolean) {
  // Preserve valid predecessor route objects verbatim, including a numeric zero.
  if (request.purpose !== "ISOLATED_RESEARCH" || !request.authorizedResearchScope)
    return { selected: null, fallback: null, rejection: "REASONED_RESEARCH_SCOPE_REQUIRED" };
  const existing = [detailed, methodA].find(row => row.points !== null);
  if (existing) return { selected: existing, fallback: null, rejection: null };
  if (request.approvedPredecessor)
    return { selected: null, fallback: null, rejection: "NON_RETROACTIVE_APPROVED_PREDECESSOR" };
  const { initial, initialReview, revision, finalReview } = packet;
  const p = revision ?? initial;
  const gaps: string[] = [];
  const match = (proposal: Proposal, review: Review) => proposal.ticker === request.ticker &&
    proposal.sector === request.sector && proposal.cutoff === request.cutoff && proposal.rubric === request.rubric &&
    /^[a-f0-9]{64}$/.test(request.freeze) && proposal.freeze === request.freeze &&
    review.freeze === request.freeze && review.proposal === digest(proposal) && review.revision === proposal.revision;
  const qualifiedEvidence = (item: Evidence) => filled(item.statement) &&
    ["FACT","CALCULATED","ANALYST_ESTIMATE","ANALYST_JUDGMENT","UNKNOWN"].includes(item.kind) &&
    (item.kind === "UNKNOWN" || item.refs.length > 0) && item.refs.every(usable);
  const factual = (item?: Evidence) => !!item && item.kind === "FACT" && qualifiedEvidence(item);
  const reviewValid = (review: Review) => review.checks.length === 6 && review.checks.every((row, i) =>
    row.id === `RV0${i + 1}` && filled(row.finding) && (i === 1 || row.refs.length > 0) && row.refs.every(usable)) &&
    review.blockers.every(row => /^RB0[1-5]$/.test(row.code) && filled(row.reason));
  if (!match(initial, initialReview) || !match(p, finalReview) || !reviewValid(initialReview) || !reviewValid(finalReview) ||
    initial.revision !== 0 || initial.previous ||
    (revision ? revision.revision !== 1 || revision.previous !== digest(initial) ||
      initialReview.disposition !== "REVISION_REQUIRED" || !initialReview.blockers.length :
      digest(initialReview) !== digest(finalReview)))
    gaps.push("PROPOSAL_REVIEW_OR_REVISION_BINDING");
  if (![p.rationale, p.higher, p.lower].every(filled) || !p.support.some(factual) ||
    !p.counterevidence.some(item => item.kind !== "UNKNOWN" && qualifiedEvidence(item)) ||
    ![...p.support, ...p.counterevidence].every(qualifiedEvidence) || p.confidence.length !== 5 ||
    p.confidence.some(value => ![0,1,2].includes(value)))
    gaps.push("AFFIRMATIVE_EVIDENCE_REASONING_OR_CONFIDENCE_REQUIRED");
  if (p.uncertainties.some(row => !qualifiedEvidence(row.evidence) || !filled(row.reasoning) ||
    !["BOUNDED","COULD_REVERSE"].includes(row.materiality) ||
    (row.evidence.kind === "UNKNOWN" && row.materiality === "BOUNDED" && !row.evidence.refs.length)))
    gaps.push("MATERIALITY_REVIEW_UNQUALIFIED");
  if (p.uncertainties.some(row => row.materiality === "COULD_REVERSE" ||
    row.evidence.kind === "UNKNOWN" && !row.evidence.refs.some(ref =>
      p.counterevidence.some(item => item.kind !== "UNKNOWN" && item.refs.includes(ref)))))
    gaps.push("MATERIAL_UNCERTAINTY_COULD_REVERSE");
  const exposureBound = p.exposureBound;
  const boundedExposure = !!exposureBound && Number.isFinite(exposureBound.minimum) &&
    Number.isFinite(exposureBound.maximum) && exposureBound.minimum >= 0 &&
    exposureBound.maximum >= exposureBound.minimum && filled(exposureBound.unit) &&
    ["CALCULATED","ANALYST_ESTIMATE"].includes(exposureBound.treatment.kind) &&
    qualifiedEvidence(exposureBound.treatment);
  if (p.uncertainties.some(row => row.evidence.kind === "UNKNOWN" && row.materiality === "BOUNDED") &&
      (request.rubric === "RG-RISK" && !boundedExposure)) gaps.push("UNKNOWN_EXPOSURE_BOUND_REQUIRED");
  const control = p.exposedControl;
  if (control && (!qualifiedEvidence(control.evidence) || (["IMPLEMENTED","VERIFIED_EFFECTIVE"].includes(control.state) &&
    !factual(control.evidence)))) gaps.push("CONTROL_CLAIM_UNQUALIFIED");
  if (control?.state === "VERIFIED_EFFECTIVE") gaps.push("USE_EXISTING_ROUTE_FOR_VERIFIED_EFFECTIVENESS");
  if (p.estimatedCapital && (p.estimatedCapital.kind !== "ANALYST_ESTIMATE" || !qualifiedEvidence(p.estimatedCapital)))
    gaps.push("CAPITAL_SENSITIVITY_CLASSIFICATION");
  if (p.points !== null) {
    const rubric = RUBRICS.find(row => row.id === request.rubric)!;
    if (!Number.isInteger(p.points) || p.points > (request.rubric === "RG-RISK" ? 3 : 1) ||
      !rubric.bands.some(band => band.label === p.band && p.points! >= band.min && p.points! <= band.max))
      gaps.push("CANONICAL_BAND_OR_CEILING");
    if (request.rubric === "RG-RISK" && p.points <= 1 && !factual(p.adverseRiskEvidence))
      gaps.push("AFFIRMATIVE_ADVERSE_RISK_REQUIRED");
    if (request.rubric === "RG-RISK" && p.points >= 2 &&
      (!control || control.state !== "IMPLEMENTED" || !boundedExposure))
      gaps.push("MITIGATION_AND_BOUNDED_EXPOSURE_REQUIRED");
    if (request.rubric === "CA-DIST" && (!factual(p.actualDistribution) ||
      !p.support.some(item => item.kind === "CALCULATED" && qualifiedEvidence(item))))
      gaps.push("OBSERVED_DISTRIBUTION_AND_ECONOMICS_REQUIRED");
    if (finalReview.disposition !== "ACCEPTED_WITH_LIMITATIONS" || finalReview.blockers.length)
      gaps.push("REASONABLENESS_REVIEW_BLOCKS");
  } else if (p.band !== null || finalReview.disposition !== "RETAIN_NR" || !finalReview.blockers.length) {
    gaps.push("NR_REVIEW_UNQUALIFIED");
  }
  const points = gaps.length ? null : p.points;
  const fallback = { points, band: points === null ? null : p.band, methodology: REASONED_RISK_DISTRIBUTION,
    route: "REASONED_FALLBACK", gaps, confidence: { dimensions: p.confidence, total: p.confidence.reduce((a,b)=>a+b,0) },
    researchOnly: true, formalResidualRisk: "NOT_RATED", formalDistributionCapacity: "NOT_ASSESSED",
    productionEligible: false, publicationAuthorized: false };
  return { selected: points === null ? null : fallback, fallback, rejection: null };
}
