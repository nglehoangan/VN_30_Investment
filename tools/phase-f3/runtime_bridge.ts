import { writeFileSync } from "node:fs";
import { ScoringEngine } from "@/application/scoring/engine";
import { FormalScoringAdapter, RankingAdapter, DecisionAdapter, PortfolioReviewAdapter, DcaReviewAdapter, PostTradeReconciliationAdapter, type SnapshotAuthorityBinding } from "@/application/investment-functions";
import { IncrementalScoringService } from "@/application/incremental-scoring-service";
import { fixture, rankingFixture } from "../../tests/fixtures/scoring";
import { monotonicDecision } from "../../tests/fixtures/decision";
import { workflowFixture } from "../../tests/fixtures/workflow";
import { DecisionEngine } from "@/application/decision/engine";
import { WorkflowEngine } from "@/application/workflow/engine";
import { PortfolioEngine } from "@/application/portfolio/engine";
import { P, W0, at, history, deposit } from "../../tests/fixtures/portfolio/history";
import { instant } from "@/shared/time";
import { deepFreeze } from "@/domain/portfolio/transaction";

const fn = process.env.VN30_RUNTIME_FUNCTION ?? "formal_scoring";
const scenario = process.env.VN30_RUNTIME_SCENARIO ?? "initial";
const input = fixture();
const rankInput = rankingFixture(Array.from({ length: 30 }, () => 82));
const cards = {
  append: async () => {},
  find: async (id: string) => rankInput.cards.find(c => c.id === id) ?? null,
};
const registry = {
  findById: async (id: string) =>
    id === input.methodology.methodologyId ? input.methodology
      : rankInput.cards.find(c => c.methodology.methodologyId === id)?.methodology ?? null,
};
const engine = new ScoringEngine(registry as never, cards as never);
const binding: SnapshotAuthorityBinding = deepFreeze({
  artifactId: "art-" + "a".repeat(64),
  bodyHash: "b".repeat(64),
  ticker: "SYNTHETIC",
  cutoff: "2025-06-30",
  universeVersion: "fixture-universe",
  methodologyId: "synthetic",
  sector: "INDUSTRIAL",
  approvalStatus: "PROVISIONAL",
  purpose: "SYNTHETIC_TEST",
  formalScoringAuthorized: false,
  rankingEligibility: "INELIGIBLE",
  investmentActionability: "BLOCKED",
  runtimeDispatchEnabled: false,
});

const start = performance.now();
let resultStatus = "PASS";
let scorecardId: string | null = null;
let rankingEntries = 0;
let rubricCalls = 0;
let reusedRubrics = 0;
let serviceInvocations = 0;

if (fn === "formal_scoring" || fn === "ranking") {
  const scorecard = await new FormalScoringAdapter(engine).execute(input, binding);
  serviceInvocations++;
  scorecardId = scorecard.id;
  if (fn === "ranking") {
    const ranking = await new RankingAdapter(engine).execute(rankInput, binding);
    serviceInvocations++;
    rankingEntries = ranking.entries.length;
  }

  const cache = new Map<string, typeof scorecard>();
  const incremental = new IncrementalScoringService({
    find: key => cache.get(key) ?? null,
    save: card => { cache.set(card.id, card); },
  }, engine);
  const changed = scenario === "unchanged" ? []
    : scenario === "price" ? ["VAL-PRIMARY", "VAL-RET", "VAL-MOS", "RG-UNC"]
    : scenario === "financial" ? ["FH-BS"]
    : scenario === "evidence_expiry" ? ["BQ-EQ"]
    : input.assessments.map(a => a.subcategory);
  const initial = scenario === "unchanged"
    ? await incremental.execute({ key: input.id, input, changedRubricIds: [], priorCard: scorecard })
    : await incremental.execute({ key: input.id, input, changedRubricIds: changed, priorCard: null });
  rubricCalls = initial.evaluated.length;
  reusedRubrics = initial.reused.length;
  if (scenario === "unchanged") {
    const unchanged = await incremental.execute({ key: input.id, input, changedRubricIds: [], priorCard: initial.card });
    rubricCalls = unchanged.evaluated.length;
    reusedRubrics = unchanged.reused.length;
  }
  if (scenario === "resume" || scenario === "retry") {
    const repeated = await incremental.execute({ key: input.id, input,
      changedRubricIds: scenario === "resume" ? ["VAL-RET"] : [], priorCard: initial.card });
    rubricCalls = repeated.evaluated.length;
    reusedRubrics = repeated.reused.length;
  }
}

if (fn === "decision") {
  const decisionInput = monotonicDecision(false);
  const card = decisionInput.scorecard;
  const decisionRegistry = { findById: async (id: string) => [card.methodology, ...Object.values(decisionInput.methods)].find(m => m.methodologyId === id) ?? null };
  const decisionAnalytical = { append: async () => {}, find: async (id: string) => id === card.id ? card : null };
  const decisionArtifacts = { append: async () => {}, find: async () => null };
  const portfolioRead = { read: async () => decisionInput.portfolio, isCurrent: async () => true };
  const decisionEngine = new DecisionEngine(decisionRegistry as never, decisionAnalytical as never, decisionArtifacts as never, portfolioRead as never, { now: () => instant(decisionInput.recordedAt) });
  const decision = await new DecisionAdapter(decisionEngine).execute({ ...decisionInput, scorecardId: card.id, rankingId: null, comparatorScorecardIds: [] } as never, binding);
  serviceInvocations++;
  if (!decision.decisionState) resultStatus = "BLOCKED_BY_VALIDATION";
}

if (fn === "portfolio_review" || fn === "dca_review") {
  const pinned = workflowFixture();
  const reviews = { find: async () => null, findIdentity: async () => null, openEvents: async () => [], isSuperseded: async () => false, hasExecution: async () => false, append: async (result: never) => result, appendFollowUp: async () => {}, appendExecution: async () => {} };
  const workflowPortfolio = { read: async () => pinned.portfolio, isCurrent: async () => true, transaction: async () => null };
  const workflowDecisions = { append: async () => {}, find: async (id: string) => pinned.decisions.find(d => d.id === id) ?? null };
  const workflowAnalytical = { append: async () => {}, find: async (id: string) =>
    id === pinned.ranking?.id ? pinned.ranking
    : pinned.decisions.map(d => d.input.scorecard).find(c => c.id === id)
    ?? pinned.ranking?.input.cards.find(c => c.id === id)
    ?? null };
  const workflowRegistry = { findById: async (id: string) => pinned.decisions.flatMap(d => [d.input.scorecard.methodology, ...Object.values(d.input.methods)]).find(m => m.methodologyId === id) ?? null };
  const workflowEngine = new WorkflowEngine(reviews as never, workflowPortfolio as never, workflowDecisions as never, workflowAnalytical as never, workflowRegistry as never, { now: () => instant(pinned.recordedAt) }, "SYNTHETIC_TEST");
  if (fn === "portfolio_review") {
    const review = await new PortfolioReviewAdapter(workflowEngine).execute(pinned.command as never, binding);
    serviceInvocations++;
    if (review.command.type !== "MONTHLY_DCA") resultStatus = "BLOCKED_BY_VALIDATION";
  } else {
    const dca = await new DcaReviewAdapter(workflowEngine).execute(pinned.command as never, binding);
    serviceInvocations++;
    if (!dca.proposal) resultStatus = "BLOCKED_BY_VALIDATION";
  }
}

if (fn === "post_trade_reconciliation") {
  const transactions = history([deposit("deposit", "10000", 1)]);
  const ledger = { read: async () => ({ inceptionAt: at(1), watermark: W0, transactions }) };
  const portfolioEngine = new PortfolioEngine(ledger as never, { now: () => instant("2026-01-01T09:00:00.000Z") });
  const state = await portfolioEngine.reconstruct(P, instant("2026-01-01T09:00:00.000Z"));
  const reconciliationEvidence = { id: "reconciliation-1", portfolioId: P, asOf: at(1), receivedAt: at(1), sourceReference: "isolated fixture", cash: "10000", positions: [], receivables: "0", payables: "0", unresolvedDiscrepancy: false };
  const reconciliation = await new PostTradeReconciliationAdapter(portfolioEngine).execute({
    recommendationId: "recommendation-1",
    humanApproved: true,
    actualFill: { securityId: "SYNTHETIC-00", quantity: "100", grossCash: "2000000", fee: "3000", tax: "0", brokerReference: "fixture-broker-1" },
    ledgerTransactionId: "ledger-1",
    state,
    evidence: reconciliationEvidence,
    at: at(1),
  }, { ...binding, runtimeDispatchEnabled: true });
  serviceInvocations++;
  if (reconciliation.status !== "MATCH") resultStatus = "BLOCKED_BY_VALIDATION";
}

const report = process.env.PHASE_F3_REPORT;
if (!report) throw new Error("PHASE_F3_REPORT_REQUIRED");
writeFileSync(report, JSON.stringify({
  status: resultStatus,
  function: fn,
  scenario,
  scorecardId,
  rankingEntries,
  rubricCalls,
  reusedRubrics,
  serviceInvocations,
  wallClockMs: Math.round((performance.now() - start) * 1000) / 1000,
}));
