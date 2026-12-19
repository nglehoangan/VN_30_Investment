export const PUBLIC_INFORMATION_METHOD = "public-information-financial-analyst-v1.0";
export const RISK_CHANNELS = ["regulatory", "operational", "cybersecurity", "legal", "relatedParty", "fx", "fraud", "other"] as const;

type Prior = { points: number | null };
type Evidence = { ref: string; finding: string };
type Channel = {
  channel: typeof RISK_CHANNELS[number]; disposition: "MATERIAL_RISK_OBSERVED" | "BOUNDED_RISK" |
    "EMERGING_RISK_MONITOR" | "NO_MATERIAL_ADVERSE_EVIDENCE_OBSERVED" | "MATERIAL_UNCERTAINTY";
  evidence: Evidence; lossMechanism: string; exposure: string; materiality: string; mitigation: string;
  controlLimitation: string; counterevidence: string; owner: string; freshness: string; trigger: string;
};
type Packet = {
  purpose: string; sector: string; cutoff: string; rubric: "RG-RISK" | "CA-DIST";
  exactResearchScope: boolean; approvedPredecessor: boolean;
  candidate: number | null; support: Evidence[]; counterevidence: Evidence[];
  rationale: string; higher: string; lower: string; confidence: number[];
  channels?: Channel[]; materialReversal?: Evidence; observedSevereLoss?: Evidence;
  mitigationEvidence?: Evidence; distributionEvidence?: Evidence; latestCapitalEvidence?: Evidence;
  observedWeakDiscipline?: Evidence; observedSatisfactoryDiscipline?: Evidence;
  review: { proposalSha256: string; checks: string[] };
  continuity?: { latestValidEligible: boolean; noBandReversingChange: boolean; review: Evidence };
};
const filled = (s: string) => typeof s === "string" && Boolean(s.trim());

export function assessPublicInformation<D extends Prior, A extends Prior, R extends Prior>(
  routes: { detailed: D; methodA: A; reasoned: R },
  packet: Packet, usable: (ref: string, cutoff: string) => boolean, digest: (value: unknown) => string) {
  if (packet.purpose !== "ISOLATED_RESEARCH" || !packet.exactResearchScope || packet.sector !== "BANK")
    return { selected: null, gaps: ["RESEARCH_SCOPE_REQUIRED"] };
  const existing = [routes.detailed, routes.methodA, routes.reasoned].find(r => r.points !== null);
  if (existing) return { selected: existing, gaps: [] };
  if (packet.approvedPredecessor) return { selected: null, gaps: ["NON_RETROACTIVE_APPROVED_PREDECESSOR"] };
  const gaps: string[] = [];
  const supported = (e?: Evidence) => !!e && filled(e.finding) && usable(e.ref, packet.cutoff);
  const { review, ...proposal } = packet;
  if (review.proposalSha256 !== digest(proposal) || review.checks.length !== 6 || !review.checks.every(filled))
    gaps.push("REVIEW_BINDING");
  if (!packet.support.length || !packet.counterevidence.length || ![...packet.support, ...packet.counterevidence].every(supported) ||
      ![packet.rationale, packet.higher, packet.lower].every(filled) || packet.confidence.length !== 5 ||
      packet.confidence.some(n => ![0,1,2].includes(n))) gaps.push("AFFIRMATIVE_EVIDENCE_AND_REASONING_REQUIRED");
  if (packet.materialReversal) gaps.push(supported(packet.materialReversal) ? "MATERIAL_BAND_REVERSAL" : "REVERSAL_EVIDENCE_UNQUALIFIED");
  if (packet.rubric === "RG-RISK") {
    const channels = packet.channels ?? [];
    if (channels.length !== RISK_CHANNELS.length || !RISK_CHANNELS.every(k => channels.filter(c => c.channel === k).length === 1) ||
      channels.some(c => !supported(c.evidence) || c.freshness > packet.cutoff ||
        ![c.lossMechanism,c.exposure,c.materiality,c.mitigation,c.controlLimitation,c.counterevidence,c.owner,c.freshness,c.trigger].every(filled)))
      gaps.push("ENTERPRISE_CHANNELS_UNQUALIFIED");
    if (channels.some(c => c.disposition === "MATERIAL_UNCERTAINTY")) gaps.push("MATERIAL_BAND_REVERSAL");
    const adverse = channels.some(c => c.disposition === "MATERIAL_RISK_OBSERVED" && c.owner === "RG-RISK");
    if (packet.candidate !== null && (!Number.isInteger(packet.candidate) || packet.candidate < 0 || packet.candidate > 3))
      gaps.push("RISK_CEILING_OR_BAND");
    if (packet.candidate !== null && packet.candidate <= 1 && !supported(packet.observedSevereLoss)) gaps.push("SEVERE_ADVERSE_BASIS_REQUIRED");
    if (packet.candidate === 2 && (!adverse || !supported(packet.mitigationEvidence))) gaps.push("ELEVATED_AND_MITIGATED_BASIS_REQUIRED");
    if (packet.candidate === 3 && (adverse || !supported(packet.mitigationEvidence))) gaps.push("MODERATE_BASIS_UNQUALIFIED");
  } else {
    if (packet.candidate !== null && ![0,1].includes(packet.candidate)) gaps.push("DISTRIBUTION_BAND");
    if (!supported(packet.distributionEvidence) || !supported(packet.latestCapitalEvidence)) gaps.push("DISTRIBUTION_OR_CAPITAL_EVIDENCE_REQUIRED");
    if (packet.candidate === 0 && !supported(packet.observedWeakDiscipline)) gaps.push("AFFIRMATIVE_WEAK_DISCIPLINE_REQUIRED");
    if (packet.candidate === 1 && !supported(packet.observedSatisfactoryDiscipline)) gaps.push("AFFIRMATIVE_SATISFACTORY_DISCIPLINE_REQUIRED");
  }
  return { selected: gaps.length || packet.candidate === null ? null : {
    points: packet.candidate, method: PUBLIC_INFORMATION_METHOD, route: "PUBLIC_INFORMATION_FALLBACK",
    researchOnly: true, formalResidualRisk: "NOT_RATED", formalDistributionCapacity: "NOT_ASSESSED",
    productionEligible: false, publicationAuthorized: false, confidence: packet.confidence.reduce((a,b)=>a+b,0)
  }, gaps, continuedApplicability: !gaps.length && packet.candidate === null && !!packet.continuity &&
    packet.continuity.latestValidEligible && packet.continuity.noBandReversingChange && supported(packet.continuity.review) };
}


export function classifyPublicEventReview(input: {
  eventConfirmed: boolean; qualifiedCoverage: boolean; contradiction: boolean; explicitNoEvent: boolean;
}) {
  if (input.eventConfirmed) return "EVENT_CONFIRMED";
  if (!input.qualifiedCoverage || input.contradiction) return "COVERAGE_INCOMPLETE";
  return input.explicitNoEvent ? "NO_EVENT_CONFIRMED" : "NO_EVENT_OBSERVED_QUALIFIED";
}
