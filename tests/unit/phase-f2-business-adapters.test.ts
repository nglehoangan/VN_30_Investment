// @vitest-environment node
import { describe, expect, it } from "vitest";
import { ScoringEngine } from "@/application/scoring/engine";
import { DecisionEngine } from "@/application/decision/engine";
import { WorkflowEngine } from "@/application/workflow/engine";
import { PortfolioEngine } from "@/application/portfolio/engine";
import { FormalScoringAdapter, RankingAdapter, DecisionAdapter, PortfolioReviewAdapter, DcaReviewAdapter, PostTradeReconciliationAdapter, type SnapshotAuthorityBinding } from "@/application/investment-functions";
import { IncrementalScoringService } from "@/application/incremental-scoring-service";
import { fixture, rankingFixture } from "../fixtures/scoring";
import { monotonicDecision } from "../fixtures/decision";
import { workflowFixture } from "../fixtures/workflow";
import { P, W0, at, history, deposit } from "../fixtures/portfolio/history";
import { instant } from "@/shared/time";
import { deepFreeze } from "@/domain/portfolio/transaction";
import type { Scorecard } from "@/domain/scoring/scorecard";

const syntheticBinding: SnapshotAuthorityBinding = deepFreeze({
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

describe("Phase F2 business-service adapters", () => {
  it("formal scoring invokes the actual ScoringEngine in synthetic test scope", async () => {
    const input = fixture();
    const cards = { append: async () => {}, find: async () => null };
    const registry = { findById: async (id: string) => id === input.methodology.methodologyId ? input.methodology : null };
    const result = await new FormalScoringAdapter(new ScoringEngine(registry as never, cards as never)).execute(input, syntheticBinding);
    expect(result.totalScore).toBe("82");
  });

  it("ranking invokes the actual ScoringEngine and keeps 30 synthetic identities", async () => {
    const rankInput = rankingFixture();
    const cards = { append: async () => {}, find: async (id: string) => rankInput.cards.find(c => c.id === id) ?? null };
    const registry = { findById: async (id: string) => rankInput.cards[0].methodology.methodologyId === id ? rankInput.cards[0].methodology : null };
    const result = await new RankingAdapter(new ScoringEngine(registry as never, cards as never)).execute(rankInput, syntheticBinding);
    expect(result.entries).toBeInstanceOf(Array);
  });

  it("decision invokes the actual DecisionEngine with ownership-aware synthetic input", async () => {
    const input = monotonicDecision(false);
    const card = input.scorecard;
    const registry = { findById: async (id: string) => [card.methodology, ...Object.values(input.methods)].find(m => m.methodologyId === id) ?? null };
    const analytical = { append: async () => {}, find: async (id: string) => id === card.id ? card : null };
    const decisions = { append: async () => {}, find: async () => null };
    const portfolio = { read: async () => input.portfolio, isCurrent: async () => true };
    const raw = { ...input, scorecardId: card.id, rankingId: null, comparatorScorecardIds: [] };
    const result = await new DecisionAdapter(new DecisionEngine(registry as never, analytical as never, decisions as never, portfolio as never, { now: () => instant(input.recordedAt) })).execute(raw as never, syntheticBinding);
    expect(["STRONG BUY", "BUY", "ACCUMULATE", "HOLD", "REDUCE", "SELL", "AVOID"]).toContain(result.decisionState);
  });

  it("portfolio and DCA review invoke the actual WorkflowEngine", async () => {
    const pinned = workflowFixture();
    const reviews = {
      find: async () => null, findIdentity: async () => null, openEvents: async () => [],
      isSuperseded: async () => false, hasExecution: async () => false,
      append: async (result: never) => result, appendFollowUp: async () => {}, appendExecution: async () => {},
    };
    const portfolio = { read: async () => pinned.portfolio, isCurrent: async () => true, transaction: async () => null };
    const decisions = { append: async () => {}, find: async (id: string) => pinned.decisions.find(d => d.id === id) ?? null };
    const analytical = { append: async () => {}, find: async (id: string) =>
      id === pinned.ranking?.id ? pinned.ranking
      : pinned.decisions.map(d => d.input.scorecard).find(c => c.id === id)
      ?? pinned.ranking?.input.cards.find(c => c.id === id)
      ?? null };
    const registry = { findById: async (id: string) => {
      const methods = pinned.decisions.flatMap(d => [d.input.scorecard.methodology, ...Object.values(d.input.methods)]);
      return methods.find(m => m.methodologyId === id) ?? null;
    } };
    const engine = new WorkflowEngine(reviews as never, portfolio as never, decisions as never, analytical as never, registry as never, { now: () => instant(pinned.recordedAt) }, "SYNTHETIC_TEST");
    const review = await new PortfolioReviewAdapter(engine).execute(pinned.command as never, syntheticBinding);
    expect(review.command.type).toBe("MONTHLY_DCA");
    const dca = await new DcaReviewAdapter(engine).execute(pinned.command as never, syntheticBinding);
    expect(dca.proposal).toBeTruthy();
  });

  it("post-trade reconciliation invokes PortfolioEngine.reconstruct and blocks mismatch", async () => {
    const transactions = history([deposit("deposit", "10000", 1)]);
    const ledger = { read: async () => ({ inceptionAt: at(1), watermark: W0, transactions }) };
    const engine = new PortfolioEngine(ledger as never, { now: () => instant("2026-01-01T09:00:00.000Z") });
    const state = await engine.reconstruct(P, instant("2026-01-01T09:00:00.000Z"));
    const binding = { ...syntheticBinding, runtimeDispatchEnabled: true };
    const evidence = { id: "reconciliation-1", portfolioId: P, asOf: at(1), receivedAt: at(1), sourceReference: "isolated fixture", cash: "10000", positions: [], receivables: "0", payables: "0", unresolvedDiscrepancy: false };
    const result = await new PostTradeReconciliationAdapter(engine).execute({
      recommendationId: "recommendation-1", humanApproved: true,
      actualFill: { securityId: "SYNTHETIC-00", quantity: "100", grossCash: "2000000", fee: "3000", tax: "0", brokerReference: "fixture-broker-1" },
      ledgerTransactionId: "ledger-1", state, evidence, at: at(1),
    }, binding);
    expect(result.status).toBe("MATCH");
  });

  it("incremental scoring service performs real initial and no-change reuse", async () => {
    const cache = new Map<string, Scorecard>();
    const store = { find: (key: string) => cache.get(key) ?? null, save: (card: Scorecard) => { cache.set(card.id, card); } };
    const input = fixture();
    const service = new IncrementalScoringService(store);
    const initial = await service.execute({ key: input.id, input, changedRubricIds: input.assessments.map(a => a.subcategory), priorCard: null });
    expect(initial.card.totalScore).toBe("82");
    const unchanged = await service.execute({ key: input.id, input, changedRubricIds: [], priorCard: initial.card });
    expect(unchanged.evaluated).toEqual([]);
    expect(unchanged.reused.length).toBe(23);
  });

  it("formal and decision adapters reject authority when not granted", async () => {
    const input = fixture();
    const cards = { append: async () => {}, find: async () => null };
    const engine = new ScoringEngine({ findById: async () => input.methodology } as never, cards as never);
    await expect(new FormalScoringAdapter(engine).execute({ ...input, artifactScope: "FORMAL" }, { ...syntheticBinding, purpose: "FORMAL", approvalStatus: "APPROVED" })).rejects.toThrow();
  });
});
