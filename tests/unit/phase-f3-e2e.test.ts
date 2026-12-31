// @vitest-environment node
import { writeFileSync } from "node:fs";
import { describe, expect, it } from "vitest";
import { ScoringEngine } from "@/application/scoring/engine";
import { FormalScoringAdapter, RankingAdapter, type SnapshotAuthorityBinding } from "@/application/investment-functions";
import { IncrementalScoringService } from "@/application/incremental-scoring-service";
import { fixture, rankingFixture } from "../fixtures/scoring";
import { deepFreeze } from "@/domain/portfolio/transaction";

describe("Phase F3 end-to-end isolated acceptance", () => {
  it("bridges orchestration artifact binding to existing TypeScript engines", async () => {
    const input = fixture();
    const rankInput = rankingFixture(Array.from({ length: 30 }, () => 82));
    const cards = {
      append: async () => {},
      find: async (id: string) => rankInput.cards.find(c => c.id === id) ?? null,
    };
    const registry = { findById: async (id: string) =>
      id === input.methodology.methodologyId ? input.methodology
      : rankInput.cards.find(c => c.methodology.methodologyId === id)?.methodology ?? null };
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
    const scorecard = await new FormalScoringAdapter(engine).execute(input, binding);
    const ranking = await new RankingAdapter(engine).execute(rankInput, binding);
    const cache = new Map<string, typeof scorecard>();
    const incremental = new IncrementalScoringService({
      find: key => cache.get(key) ?? null,
      save: card => { cache.set(card.id, card); },
    }, engine);
    const initial = await incremental.execute({ key: input.id, input, changedRubricIds: input.assessments.map(a => a.subcategory), priorCard: null });
    const unchanged = await incremental.execute({ key: input.id, input, changedRubricIds: [], priorCard: initial.card });
    const elapsed = performance.now() - start;

    expect(scorecard.totalScore).toBe("82");
    expect(ranking.entries).toHaveLength(30);
    expect(initial.evaluated).toHaveLength(23);
    expect(unchanged.reused).toHaveLength(23);

    const reportPath = process.env.PHASE_F3_REPORT;
    if (reportPath) writeFileSync(reportPath, JSON.stringify({
      status: "PASS",
      scorecardId: scorecard.id,
      rankingEntries: ranking.entries.length,
      initialRubricCalls: initial.evaluated.length,
      unchangedReused: unchanged.reused.length,
      unchangedRubricCalls: unchanged.evaluated.length,
      serviceInvocations: 3,
      wallClockMs: Math.round(elapsed * 1000) / 1000,
    }));
  });
});
