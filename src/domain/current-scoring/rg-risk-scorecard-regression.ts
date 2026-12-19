import { RUBRICS } from "@/domain/scoring/methodology";
import { coverageOf } from "./limited-coverage";
import { assessRgRisk, type RgRiskCandidate } from "./rg-risk-successor";
import { resolveRgRiskEffectiveScore } from "./rg-risk-effective-score";

type BaselineRow = { id: string; max: number; points: number | null };
type Baseline<Row extends BaselineRow> = {
  ticker: string; security: string; cutoff: string; rows: readonly Row[];
};

/** Create an isolated comparison from an independently qualified assessment. No persistence or publication. */
export function compareRgRiskScorecard<Row extends BaselineRow>(
  baseline: Baseline<Row>,
  candidate: RgRiskCandidate,
  trust: Parameters<typeof assessRgRisk>[1],
  retention?: Parameters<typeof resolveRgRiskEffectiveScore>[1],
) {
  const direct = assessRgRisk(candidate, trust);
  const scope = direct.scope;
  const baselines = new Map(baseline.rows.map(row => [row.id, row]));
  if (baseline.ticker !== scope.ticker || baseline.security !== scope.security || baseline.cutoff !== scope.cutoff ||
      baseline.rows.length !== RUBRICS.length || baselines.size !== RUBRICS.length ||
      RUBRICS.some(rubric => {
        const row = baselines.get(rubric.id);
        return !row || row.max !== rubric.max || row.points !== null &&
          (!Number.isInteger(row.points) || row.points < 0 || row.points > row.max);
      })) return { status: "BASELINE_SCOPE_OR_COVERAGE_UNQUALIFIED" as const };
  if ((direct.status !== "CONFIRMED_CURRENT" && direct.status !== "N/R") || !direct.confidence)
    return { status: "ASSESSMENT_UNQUALIFIED" as const, direct };

  const effective = resolveRgRiskEffectiveScore(direct, retention);
  const risk = { id: "RG-RISK", max: baselines.get("RG-RISK")!.max, points: effective.effectivePoints,
    validity: effective.validity, confidence: direct.confidence, limits: candidate.proposal.limits, direct, effective };
  const rows = baseline.rows.map(row => row.id === "RG-RISK" ? risk : row);
  const coverage = coverageOf(rows);
  return { status: "ISOLATED_COMPARISON" as const, rows, risk, coverage,
    historicalRisk: baselines.get("RG-RISK")!, historicalCoverage: coverageOf(baseline.rows),
    fullResearchScore: coverage.ratedRubricCount === RUBRICS.length ? coverage.confirmedScore : null,
    fullOfficialScore: null, eligibleForRanking: false, actionabilityAuthorized: false, publicationAuthorized: false };
}
