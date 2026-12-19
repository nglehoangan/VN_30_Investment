import type { ReactNode } from "react";

type Coverage = { count: number; weight: number; points: number };
type Rubric = {
  id: string; max: number; effectivePoints: number | null; directCurrentPoints: number | null;
  historicalOrigin: string | null; status: string; methodology: string;
  confidence: unknown; limitations: unknown; pendingEvidence: unknown;
  applicability: { status: string; rationale?: string; validUntil?: string } | null;
};
export type CompanyAssessmentPublication = {
  card: {
    contract: string; id: string; identity: { ticker: string; cutoff: string };
    companyAssessmentScore: number; methodologyId: string; methodologyVersion: string;
    scoringMode?: string; reviewDisposition?: string; reviewLimitations?: string; historicalPIT?: string;
    reviewSources?: Record<string, { path: string; sha256: string }>;
    scoringValidity: string; investmentActionability: string; rankingEligibility: string; reviewMode: string;
    coverage: { effective: Coverage; confirmedCurrent: Coverage; provisional: Coverage; genuineNR: Coverage; completedAssessments: number };
    categories: { id: string; max: number; points: number }[];
    riskAssessment: { stage0: string; externalStage0: string; hardVeto: string; financialSurvivability: string;
      formalResidualRisk: string; analystResidualRisk: string; m1Review: string; unresolved: string };
    rubrics: Rubric[];
  };
  publication: { scorecardId: string };
  publicationHash: string;
};

function retainedDetail(value: unknown): ReactNode {
  if (typeof value === "string" || typeof value === "number") return value;
  if (Array.isArray(value)) return value.map((item, i) => <div key={i}>{retainedDetail(item)}</div>);
  if (value && typeof value === "object") {
    const confidence = value as { total?: unknown; dimensions?: unknown };
    if (typeof confidence.total === "number") return `${confidence.total}/10`;
    return JSON.stringify(value);
  }
  return "—";
}

export function CompanyAssessmentView({ data }: { data: CompanyAssessmentPublication }) {
  const { card, publication } = data;
  const { coverage, riskAssessment: risk } = card;
  return <main>
    <h1>{card.identity.ticker} — Company Assessment Score</h1>
    <p><strong>{card.companyAssessmentScore}/100</strong></p>
    <dl>
      {card.scoringMode === "CURRENT_SNAPSHOT_SCORING" && <>
        <dt>Scoring mode</dt><dd>Current snapshot</dd>
        <dt>CIO review disposition</dt><dd>{card.reviewDisposition}</dd>
        <dt>Historical PIT</dt><dd>{card.historicalPIT}</dd>
        <dt>Review provenance</dt><dd>{Object.entries(card.reviewSources ?? {}).map(([label, source]) =>
          <div key={label}>{source.path.split("/").at(-1)} <code>{source.sha256}</code></div>)}</dd>
      </>}
      <dt>Economic cutoff</dt><dd>{card.identity.cutoff}</dd>
      <dt>Methodology</dt><dd>{card.methodologyId} ({card.methodologyVersion})</dd>
      <dt>Scoring validity</dt><dd>{card.scoringValidity}</dd>
      <dt>Review mode</dt><dd>{card.reviewMode} (not independent)</dd>
      <dt>Effective coverage</dt><dd>{coverage.effective.count}/{coverage.completedAssessments}, weight {coverage.effective.weight}/100</dd>
      <dt>Confirmed-current</dt><dd>{coverage.confirmedCurrent.count}/{coverage.completedAssessments}, weight {coverage.confirmedCurrent.weight}/100</dd>
      <dt>Provisional</dt><dd>{coverage.provisional.count}/{coverage.completedAssessments}, weight {coverage.provisional.weight}/100</dd>
      <dt>Unrated</dt><dd>{coverage.genuineNR.count}</dd>
      <dt>Investment actionability</dt><dd>{card.investmentActionability}</dd>
      <dt>Ranking eligibility</dt><dd>{card.rankingEligibility}</dd>
      <dt>Publication</dt><dd>{publication.scorecardId}</dd>
    </dl>
    {card.reviewLimitations && <p>{card.reviewLimitations}</p>}
    <h2>Risk assessment</h2>
    <dl>
      <dt>Stage 0</dt><dd>{risk.stage0} ({risk.externalStage0})</dd>
      <dt>Hard Veto</dt><dd>{risk.hardVeto}</dd>
      <dt>Financial survivability</dt><dd>{risk.financialSurvivability}</dd>
      <dt>Formal residual risk</dt><dd>{risk.formalResidualRisk}</dd>
      <dt>Analyst residual risk</dt><dd>{risk.analystResidualRisk}</dd>
      <dt>Independent M1 review</dt><dd>{risk.m1Review}</dd>
    </dl>
    <p>{risk.unresolved} The score does not authorize new capital allocation.</p>
    <h2>Category totals</h2>
    <ul>{card.categories.map(row => <li key={row.id}>{row.id} {row.points}/{row.max}</li>)}</ul>
    <h2>Rubric assessments</h2>
    <table>
      <thead><tr><th>Rubric</th><th>Effective</th><th>Direct current</th><th>Status</th><th>Origin and applicability</th><th>Confidence</th><th>Method and limitations</th></tr></thead>
      <tbody>{card.rubrics.map(row => <tr key={row.id}>
        <th scope="row">{row.id}</th><td>{row.effectivePoints === null ? "N/R" : `${row.effectivePoints}/${row.max}`}</td>
        <td>{row.directCurrentPoints ?? "N/R"}</td><td>{row.status}</td>
        <td>{row.historicalOrigin ?? "—"} {row.applicability?.status} {row.applicability?.validUntil} {row.applicability?.rationale}</td>
        <td>{retainedDetail(row.confidence)}</td>
        <td>{row.methodology}{retainedDetail(row.limitations)}{retainedDetail(row.pendingEvidence)}
          {row.id === "CA-DIL" && <div>Economic proportionality and issuance discipline. Net shareholder accretion is unverified.</div>}
          {row.id === "CA-REINV" && <div>Portfolio-level assessment of deployment, execution and outcomes.</div>}
        </td>
      </tr>)}</tbody>
    </table>
  </main>;
}
