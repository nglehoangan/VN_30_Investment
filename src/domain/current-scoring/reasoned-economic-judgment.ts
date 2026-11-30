import { resolveBoundedCapitalEffective } from "./capital-allocation-bounded";
import { resolveCapitalEffective } from "./capital-allocation-research";

export const REJ = "reasoned-economic-judgment-v1.0";
export const rejBands = {
  "CA-REINV": ["REPEATED_WEAK_OR_DESTRUCTIVE", "PORTFOLIO_REASONABLE_MIXED", "CONSISTENTLY_VALUE_ACCRETIVE"],
  "CA-DIL": ["WEAK_OR_VALUE_DESTRUCTIVE_ECONOMIC_DISCIPLINE", "REASONABLE_ECONOMIC_DISCIPLINE"],
} as const;

type Rubric = keyof typeof rejBands;
type Evidence = { refs: string[]; statement: string };
type ReviewId = `RV0${1 | 2 | 3 | 4 | 5 | 6}`;
export type Judgment = {
  methodology: string; rubric: Rubric; band: string | null; judgment: string;
  facts: Evidence[]; calculations: Evidence[]; estimates: Evidence[]; support: Evidence[]; counterevidence: Evidence[];
  limitations: string; dependency: string | null; whyNoBand: string | null;
  confidence: [number, number, number, number, number];
  maximum?: Evidence;
};
export type ReasonablenessReview = {
  checks: Record<ReviewId, Evidence>;
  disposition: "ACCEPTED_WITH_LIMITATIONS" | "RETAIN_NR" | "REJECTED" | "REVISION_REQUIRED";
  blockers: { code: `RB0${1 | 2 | 3 | 4 | 5}`; challenge: string; requirement: string;
    defect: string; effectOnBand: string; alternative: string }[];
};

const reviewIds = ["RV01", "RV02", "RV03", "RV04", "RV05", "RV06"] as const;
const text = (value: string | null | undefined) => typeof value === "string" && value.trim().length > 0;

export function validateRej(judgment: Judgment, review: ReasonablenessReview, eligible: ReadonlySet<string>) {
  const qualifies = (entry: Evidence) => text(entry.statement) && entry.refs.length > 0 && entry.refs.every(ref => eligible.has(ref));
  const bands = rejBands[judgment.rubric] as readonly string[] | undefined;
  const index = judgment.band === null ? -1 : bands?.indexOf(judgment.band) ?? -1;
  const gaps: string[] = [];
  if (judgment.methodology !== REJ || !bands || (judgment.band !== null && index < 0)) gaps.push("REJ_METHOD_OR_BAND");
  if (![judgment.facts, judgment.calculations, judgment.counterevidence].every(entries => entries.length > 0) ||
      ![...judgment.facts, ...judgment.calculations, ...judgment.estimates, ...judgment.support, ...judgment.counterevidence].every(qualifies) ||
      !text(judgment.judgment) || !text(judgment.limitations)) gaps.push("REJ_FOUNDATION_OR_SCOPE");
  if (judgment.confidence.length !== 5 || judgment.confidence.some(value => ![0, 1, 2].includes(value))) gaps.push("REJ_CONFIDENCE");
  if (judgment.band === null ? !text(judgment.dependency) || !text(judgment.whyNoBand)
    : judgment.support.length === 0) gaps.push("REJ_ECONOMIC_CASE");
  if (judgment.rubric === "CA-REINV" && index === 2 &&
      (!judgment.maximum || !qualifies(judgment.maximum))) gaps.push("REJ_REINV_MAXIMUM_PREREQUISITE");
  const blockersQualified = review.blockers.every(b => /^RB0[1-5]$/.test(b.code) &&
    [b.challenge, b.requirement, b.defect, b.effectOnBand, b.alternative].every(text));
  const accepted = judgment.band !== null && review.disposition === "ACCEPTED_WITH_LIMITATIONS" && !review.blockers.length;
  const reviewedNr = judgment.band === null && review.disposition === "RETAIN_NR" && review.blockers.length > 0;
  if (!reviewIds.every(id => review.checks[id] && qualifies(review.checks[id])) ||
      !blockersQualified || (!accepted && !reviewedNr)) gaps.push("REJ_REVIEW_NOT_ACCEPTED");
  return { points: gaps.length || index < 0 ? null : index, band: gaps.length ? null : judgment.band,
    gaps, confidence: { dimensions: judgment.confidence, total: judgment.confidence.reduce((sum, v) => sum + v, 0) } };
}

type Existing = Parameters<typeof resolveCapitalEffective>[0];
type Validated = ReturnType<typeof validateRej>;
type Applicability = Parameters<typeof resolveBoundedCapitalEffective>[3];

export function resolveRej(current: Existing, annual: Existing, direct: Validated, historical: Validated,
  review: Applicability, usable: (id: string) => boolean) {
  const adapt = (row: Existing, outcome: Validated): Existing => {
    if (row.points !== null && ["B", "PROXY"].includes(row.routeQualification.route ?? "")) return row;
    return { ...row, points: outcome.points, validity: outcome.points === null ? "N/R" : "CONFIRMED_CURRENT",
      basis: outcome.points === null ? null : "CURRENT_DIRECT_RESEARCH", confidence: outcome.confidence,
      routeQualification: { ...row.routeQualification, route: outcome.points === null ? null : "A",
        disposition: outcome.points === null ? "RETAIN_NR" : "ACCEPTED_WITH_LIMITATIONS" } };
  };
  const currentScore = adapt(current, direct);
  const annualScore = adapt(annual, historical);
  const effective = resolveBoundedCapitalEffective(currentScore, annualScore, annualScore,
    { ...review, applicable: review.applicable && !direct.gaps.length && !historical.gaps.length }, usable);
  const rejRoute = effective.routeQualification.route === "A";
  return { ...effective, methodology: REJ, researchOnly: true, annualPoints: annualScore.points,
    band: rejRoute ? (effective.inheritance ? historical.band : direct.band) : null,
    comparability: "RESEARCH_ONLY_DIFFERENT_SEMANTICS_DO_NOT_ASSUME_CROSS_VERSION_EQUIVALENCE" };
}
