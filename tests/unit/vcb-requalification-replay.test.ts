import { createHash } from "node:crypto";
import { readFileSync } from "node:fs";
import { describe, expect, it } from "vitest";

import { aggregateResearchEffectiveScores } from "@/domain/current-scoring/research-effective-score";
import { evaluateValuationV11, type ValuationReviewV11 } from "@/domain/current-scoring/valuation-research-v11";
import { evaluateBoundedReturn, type BoundedReturn } from "@/domain/current-scoring/valuation-research-v12";
import { evaluateAnalystValuation, type AnalystValuationPacket } from "@/domain/current-scoring/valuation-research-v20";

const VCB_SUBJECT = {
  ticker: "VCB",
  cutoff: "2026-11-30",
  sector: "BANK",
  securityId: "32002fe9-b6cd-4760-91ba-8b7a59d4758e",
  universeVersion: "vn30-20260803-lifecycle-20261130",
};

const VCB_MODULES = [
  ["src/domain/current-scoring/research-effective-score.ts", "342459ec46a954a89f8bce33a7b66ce0f2c772c22d7a7586e56875bb33490c4d"],
  ["src/domain/current-scoring/valuation-research-v20.ts", "2f462432ff03b2c5942a236bd1b193d5b404445cb2f2d620216ac925076e5006"],
  ["src/domain/current-scoring/valuation-research-v11.ts", "e3f41855d0b2ef58f5deed91e85576702a02d37e5aeebb9cb86ef484d52f0dfd"],
  ["src/domain/current-scoring/valuation-research-v12.ts", "32d5b0c0fd14923153ffde68867f68dded5a3950a7400d5a4bfd447724c6a9c1"],
] as const;

describe("VCB executable requalification replay", () => {
  it("binds the exact VCB/BANK subject and universe", () => {
    expect(VCB_SUBJECT).toEqual({
      ticker: "VCB",
      cutoff: "2026-11-30",
      sector: "BANK",
      securityId: "32002fe9-b6cd-4760-91ba-8b7a59d4758e",
      universeVersion: "vn30-20260803-lifecycle-20261130",
    });
  });

  it("reproduces all four Windows module pins from a uniform LF or CRLF checkout", () => {
    for (const [path, expected] of VCB_MODULES) {
      const raw = readFileSync(path);
      // Preserve the original Windows replay pins. Reject mixed endings and all other edits.
      const windowsBytes = raw.includes(13) ? raw : Buffer.from(raw.toString("utf8").replaceAll("\n", "\r\n"));
      expect(createHash("sha256").update(windowsBytes).digest("hex")).toBe(expected);
    }
  });

  it("runs research effective aggregation with VCB N/R coverage and no formal score", () => {
    const bqEq = {
      id: "BQ-EQ" as const,
      points: null,
      validity: "N/R" as const,
      basis: null,
      financialPeriod: null,
      latestValidPoints: null,
      currentReassessmentPoints: null,
      currentConfirmedPoints: null,
      currentComparableRoic: null,
      reviewedFinancialPeriod: "2025-12-31",
      reviewCutoff: VCB_SUBJECT.cutoff,
      updateStatus: "REVIEW_REQUIRED",
      confidence: { total: 0, dimensions: [0, 0, 0, 0, 0] as const, rationale: "VCB isolated replay gap" },
      materialDependencies: [],
      reassessmentTriggers: [],
      limitations: ["No formal VCB assessment authority"],
      certificationGaps: ["VCB_EXECUTABLE_REQUALIFICATION_PENDING"],
    };
    const result = aggregateResearchEffectiveScores(bqEq);
    expect(result.formalScore).toBeNull();
    expect(result.coverage.genuineNR.count).toBeGreaterThan(0);
    expect(result.investmentActionable).toBe(false);
  });

  it("runs V11 and V12 in VCB/BANK isolated mode as genuine N/R", () => {
    const market = {
      ticker: VCB_SUBJECT.ticker,
      exchange: "HOSE",
      date: VCB_SUBJECT.cutoff,
      price: 49.7,
      shares: 8355675094,
      evidence: "SYNTHETIC_TEST",
      rawField: "GiaDongCua",
      shareBasis: "VCB_ISOLATED_REPLAY",
      verifiedPrice: true,
      verifiedShares: true,
    };
    const input = {
      ticker: VCB_SUBJECT.ticker,
      exchange: "HOSE",
      cutoff: VCB_SUBJECT.cutoff,
      sector: "BANK",
      market,
      confidence: { total: 0, dimensions: [0, 0, 0, 0, 0] as const, rationale: "VCB isolated replay" },
      assumptions: [],
      routes: { A: {}, B: {} },
      modelFresh: false,
      financialChange: true,
      corporateAction: false,
    } as ValuationReviewV11;

    const v11 = evaluateValuationV11(input, () => false, true);
    expect(v11.every(row => row.points === null && row.validity === "N/R")).toBe(true);

    const assessment = {
      issuer: VCB_SUBJECT.ticker,
      cutoff: VCB_SUBJECT.cutoff,
      informationCutoff: VCB_SUBJECT.cutoff,
      model: "VCB_ISOLATED_REPLAY",
      terminal: "2031-11-30",
      marketPrice: market.price,
      shares: market.shares,
      shareBasis: market.shareBasis,
      distribution: "ZERO_CREDIT",
      dependencies: {},
      uncertainty: { status: "UNBOUNDED", refs: [], rationale: "VCB replay", complete: false, boundaryLogic: "UNBOUND", coherence: "UNBOUND", excluded: [] },
      investorEntitlement: { comparableBasis: false, noDoubleDilution: false, rationale: "VCB replay" },
      counter: { status: "UNBOUNDED", refs: [], rationale: "VCB replay", materialContradiction: false },
      paths: [],
      proposal: null,
    } as unknown as BoundedReturn;

    const v12 = evaluateBoundedReturn(input, assessment, () => false, true);
    expect(v12.points).toBeNull();
  });

  it("runs the V20 campaign evaluator with VCB N/R and no publication authority", () => {
    const market = {
      ticker: VCB_SUBJECT.ticker,
      exchange: "HOSE",
      date: VCB_SUBJECT.cutoff,
      price: 49.7,
      shares: 8355675094,
      evidence: "SYNTHETIC_TEST",
      rawField: "GiaDongCua",
      shareBasis: "VCB_ISOLATED_REPLAY",
      verifiedPrice: true,
      verifiedShares: true,
    };
    const baseline = {
      ticker: VCB_SUBJECT.ticker,
      exchange: "HOSE",
      cutoff: VCB_SUBJECT.cutoff,
      sector: "BANK",
      market,
      confidence: { total: 0, dimensions: [0, 0, 0, 0, 0] as const, rationale: "VCB isolated replay" },
      assumptions: [],
      routes: { A: {}, B: {} },
      modelFresh: false,
      financialChange: true,
      corporateAction: false,
    } as ValuationReviewV11;
    const freeze = "a".repeat(64);
    const initial = {
      freeze,
      revision: 0,
      ticker: VCB_SUBJECT.ticker,
      cutoff: VCB_SUBJECT.cutoff,
      terminal: "2031-11-30",
      market,
      confidence: baseline.confidence,
      models: {},
      estimates: [],
      returnBasis: {
        shareBasis: market.shareBasis,
        proRataNeutral: true,
        noDoubleDilution: true,
        terminalExtension: "VCB isolated replay",
        cashTiming: "VCB isolated replay",
        refs: [],
      },
    };
    const packet = { freeze, initial } as unknown as AnalystValuationPacket;
    const rows = evaluateAnalystValuation(
      baseline,
      packet,
      value => createHash("sha256").update(JSON.stringify(value)).digest("hex"),
      () => false,
      true,
    );
    expect(rows.every(row => row.points === null)).toBe(true);
  });
});
