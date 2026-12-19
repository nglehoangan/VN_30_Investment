type Group = { count: number; weight: number; points: number };

export type PartialCompanyPublication = {
  card: {
    contract: string; id: string; identity: { ticker: string; cutoff: string };
    companyAssessmentScore: null; reconciledResearchPoints: null; methodologyId: string;
    investmentActionability: "BLOCKED"; rankingEligibility: "INELIGIBLE"; status: "OFFICIAL_LIMITED";
    reviewMode: "INDEPENDENT_FORMAL"; scoringValidity: "VALID_PARTIAL_COVERAGE";
    assessedPoints: number; assessedWeight: number; missingRubrics: string[];
    formalLifecycle: Record<string, { historicalOrigin: string; applicability: { validUntil: string }; reassessmentTriggers: string[] }>;
    coverage: { effective: Group; confirmedCurrent: Group; provisional: Group; genuineNR: Group; completedAssessments: number };
    rubrics: { id: string; max: number; effectivePoints: number | null; directCurrentPoints?: number | null;
      historicalOrigin?: string; historicalPoints?: number | null; status: string; route: string;
      confidence?: number | null; limitations: string[] }[];
  };
  publication: { scorecardId: string; rankingEligible: false; investmentActionability: "BLOCKED" };
  publicationHash: string;
};

export function PartialCompanyAssessmentView({ data }: { data: PartialCompanyPublication }) {
  const { card } = data;
  const { coverage } = card;
  const availableWeight = coverage.effective.weight + coverage.genuineNR.weight;
  return <main>
    <h1>{card.identity.ticker} — Company Assessment Score</h1>
    <dl>
      <dt>Economic cutoff</dt><dd>{card.identity.cutoff}</dd>
      <dt>Full score</dt><dd>Not Rated</dd>
      <dt>Assessed points</dt><dd>{card.assessedPoints}/{card.assessedWeight}</dd>
      <dt>Weighted coverage</dt><dd>{100 * card.assessedWeight / availableWeight}%</dd>
      <dt>Numeric rubrics</dt><dd>{coverage.effective.count}/{coverage.completedAssessments}</dd>
      <dt>Confirmed current</dt><dd>{coverage.confirmedCurrent.count} ({coverage.confirmedCurrent.points}/{coverage.confirmedCurrent.weight} points)</dd>
      <dt>Provisional</dt><dd>{coverage.provisional.count} ({coverage.provisional.points}/{coverage.provisional.weight} points)</dd>
      <dt>Unrated</dt><dd>{card.missingRubrics.join(", ")} — N/R</dd>
      <dt>Review mode</dt><dd>Independent formal review</dd>
      <dt>Methodology</dt><dd>{card.methodologyId}</dd>
      <dt>Investment actionability</dt><dd>{card.investmentActionability}</dd>
      <dt>Ranking eligibility</dt><dd>{card.rankingEligibility}</dd>
    </dl>
    <h2>Rubric assessments</h2>
    <table>
      <thead><tr><th>Rubric</th><th>Effective</th><th>Direct current</th><th>Historical</th>
        <th>Status</th><th>Confidence</th><th>Route and limitations</th></tr></thead>
      <tbody>{card.rubrics.map(row => <tr key={row.id}>
        <th scope="row">{row.id}</th>
        <td>{row.effectivePoints === null ? "N/R" : `${row.effectivePoints}/${row.max}`}</td>
        <td>{row.directCurrentPoints === null ? "N/R" : row.directCurrentPoints ?? "—"}</td>
        <td>{row.historicalPoints ?? "—"} {card.formalLifecycle[row.id]?.historicalOrigin ?? row.historicalOrigin}</td>
        <td>{row.status}</td><td>{row.confidence == null ? "—" : `${row.confidence}/10`}</td>
        <td>{row.route}{card.formalLifecycle[row.id] && <div>Valid through {card.formalLifecycle[row.id].applicability.validUntil}</div>}{row.limitations.map((limitation, index) => <div key={index}>{limitation}</div>)}</td>
      </tr>)}</tbody>
    </table>
  </main>;
}
