import { execFileSync, spawnSync } from "node:child_process";
import { createHash } from "node:crypto";
import { readFileSync } from "node:fs";
import { expect, it } from "vitest";
import { evaluateBoundedReturn, type BoundedReturn } from "@/domain/current-scoring/valuation-research-v12";
import { proposeAnalystValuation, WP5_PROVISIONAL_AMENDMENT } from "@/domain/current-scoring/valuation-research-v20-campaign";
import { evaluateAnalystValuation, type AnalystValuationPacket } from "@/domain/current-scoring/valuation-research-v20";
import type { ValuationReviewV11 } from "@/domain/current-scoring/valuation-research-v11";

const dir = "docs/fundamental-data-engine/fpt-valuation-forward-return";
const read = (path: string) => JSON.parse(readFileSync(`${dir}/${path}`, "utf8"));
const packet = read("v1.2/FPT_BOUNDED_RETURN_ASSESSMENT.json");
const retained = read("v1.1/FPT_VALUATION_RESULT.json");
const command = ["tools/scoring/validate_fpt_bounded_return.mjs", "--ticker", "FPT"];
function fixture(lo: number, mid: number, hi: number, points: number, band: string) {
  const assessment = structuredClone(packet.boundedAssessment.current) as BoundedReturn;
  const input = {
    ...structuredClone(packet.stages.current),
    market: { ...retained.financialEvidence.markets.current, evidence: "SYNTHETIC_TEST" },
  } as ValuationReviewV11;
  input.routes.A["VAL-RET"]!.qualifiedScope = true;
  for (const row of Object.values(assessment.dependencies)) if (row.material) row.status = "QUALIFIED";
  assessment.dependencies.growth.bounds = [-.5, .6];
  const path = (id: string, role: BoundedReturn["paths"][number]["role"], irr: number, multipleFactor: number) => ({
    id, role, multipleFactor, terminalFactor: 1, equivalentDps: [0, 0, 0, 0, 0],
    years: Array.from({ length: 5 }, () => ({ growth: (1 + irr) / multipleFactor ** .2 - 1, dilution: 0 })),
  });
  assessment.paths = [path("low", "LOWER", lo, .8), path("mid", "INTERIOR", mid, 1), path("high", "UPPER", hi, 1)];
  assessment.counter.status = "QUALIFIED";
  assessment.uncertainty.status = "QUALIFIED";
  assessment.uncertainty.complete = true;
  assessment.uncertainty.excluded = [];
  assessment.investorEntitlement.comparableBasis = true;
  assessment.proposal = { points, band, basisPrice: assessment.marketPrice, basisShares: assessment.shares,
    rationale: "Supported synthetic test", higher: "Higher unsupported", lower: "Lower unrepresentative", strongerEvidence: false };
  return { input, assessment };
}
const score = ({ input, assessment }: ReturnType<typeof fixture>) => evaluateBoundedReturn(input, assessment, () => true, true);

it.each(["qualified", "unqualified", "adverse", "absent", "absent key"] as const)(
  "keeps Campaign V2 bounded return working with Method B %s",
  kind => {
    const { input, assessment } = fixture(.09, .10, .11, 2, "8% to below 12%");
    input.market.evidence = "RETAINED_RAW_CLOSE";
    const model = { ...input.routes.A["VAL-RET"]!, dependencies: [] };
    input.routes.B = {};
    if (kind === "absent key") input.routes.B["VAL-RET"] = undefined;
    if (kind === "qualified" || kind === "unqualified" || kind === "adverse") {
      const directId = "detailed-return";
      const scenario = { eps: input.market.price / 10, growth: 0, payout: 0, dilution: 0, exitMultiple: 10 };
      input.routes.B["VAL-RET"] = {
        ...model, id: directId, route: "B", qualifiedScope: kind === "qualified",
        returnForm: "ORDINARY", scenarios: { base: scenario, downside: scenario, upside: scenario },
        crossCheck: { ...model.crossCheck, model: directId },
        proposal: { ...assessment.proposal!, points: 0, band: "Below 8%" },
      };
      if (kind === "adverse") {
        input.routes.B["VAL-RET"].counterevidence = {
          ...model.counterevidence, disposition: "MATERIAL_CONTRADICTION", commonDependency: "funding_downside",
        };
      }
      for (const [id, value] of Object.entries({
        normalized_eps: scenario.eps, growth: 0, dilution: 0, exit_pe: 10,
      })) {
        const anchor = input.assumptions.find(row => row.id === id)!;
        input.assumptions = input.assumptions.filter(row => row.id !== id);
        input.assumptions.push({
          ...anchor, value, qualification: "FACTUAL", classification: "FACT", fresh: true,
          models: [directId], rubrics: ["VAL-RET"],
        });
      }
    }
    const freeze = "a".repeat(64);
    const initial: AnalystValuationPacket["initial"] = {
      ticker: input.ticker, cutoff: input.cutoff, terminal: assessment.terminal,
      market: input.market, confidence: input.confidence, freeze, revision: 0,
      models: { "VAL-RET": model }, estimates: [], boundedReturn: assessment,
      returnBasis: { shareBasis: input.market.shareBasis, proRataNeutral: true, noDoubleDilution: true,
        terminalExtension: "Matched five-year basis", cashTiming: "Zero dividend credit", refs: ["test"] },
    };
    const result = proposeAnalystValuation(input, initial, freeze, () => freeze, () => true)
      .find(row => row.id === "VAL-RET")!;
    const dimensions = Array.from({ length: 6 }, (_, i) => ({
      id: `RV0${i + 1}`, challenge: "Synthetic test", effect: "Reviewed", materiality: "MATERIAL",
      refs: ["test"], verdict: "SUPPORTED" as const,
    }));
    const check = { disposition: "ACCEPTED" as const, dimensions, limits: "Synthetic scope", dependencies: [], blockers: [] };
    const review = { proposal: freeze, freeze, revision: 0 as const, assessments: {
      "VAL-PRIMARY": check, "VAL-RET": check, "VAL-MOS": check,
    } };
    const signed = evaluateAnalystValuation(input, { freeze, initial, initialReview: review, finalReview: review },
      () => freeze, () => true).find(row => row.id === "VAL-RET")!;
    expect(signed.points).toBe(result.points);
    expect(signed.routes).toEqual(result.routes);
    if (kind === "qualified") {
      expect(result.points).toBe(0);
      expect(result.routeQualification.route).toBe("B");
    } else if (kind === "adverse") {
      expect(result.points).toBeNull();
      expect(result.routes.A.boundedReturn?.gaps).toContain("MATERIAL_COMMON_DEPENDENCY_ADVERSE_VETO");
    } else {
      expect(result.points).toBe(2);
      expect(result.routeQualification.route).toBe("A");
      expect(result.routes.A.boundedReturn?.qualification).toBe("QUALIFIED_IRR_RANGE");
    }
  },
);

it.each([
  [.03, .05, .07, 0, "Below 8%"],
  [-.15, -.08, -.02, 0, "Below 8%"],
  [.09, .10, .11, 2, "8% to below 12%"],
  [.125, .135, .145, 4, "12% to below 15%"],
  [.16, .17, .175, 6, "15% to below 18%"],
  [.20, .21, .215, 6, "15% to below 18%"],
] as const)("scores a qualified range %s–%s independently of investor hurdle", (lo, mid, hi, points, band) => {
  const row = score(fixture(lo, mid, hi, points, band));
  expect(row).toMatchObject({ points, validity: "CONFIRMED_CURRENT", boundedReturn: { qualification: "QUALIFIED_IRR_RANGE" } });
  expect(row.boundedReturn.qualifiedRange?.[0]).toBeCloseTo(lo);
  expect(row.boundedReturn.qualifiedRange?.[1]).toBeCloseTo(hi);
});

it("keeps a crossing range N/R unless an independently supported conservative case qualifies", () => {
  const f = fixture(.04, .09, .13, 2, "8% to below 12%");
  expect(score(f).points).toBeNull();
  f.assessment.conservativeCase = { scenarioId: "mid", independentlySupported: false,
    status: "QUALIFIED", refs: ["test"], rationale: "Numerical midpoint is not economic qualification" };
  expect(score(f).points).toBeNull();
  f.assessment.conservativeCase.independentlySupported = true;
  expect(score(f)).toMatchObject({ points: 2, boundedReturn: { qualification: "QUALIFIED_CONSERVATIVE_CASE" } });
  f.assessment.conservativeCase.scenarioId = "low";
  expect(score(f).points).toBeNull();
});

it("requires material qualification and completeness while leaving nonmaterial CoE unresolved", () => {
  const f = fixture(.03, .05, .07, 0, "Below 8%");
  f.assessment.dependencies.exact_marginal_funding_quote = {
    status: "UNBOUNDED", material: false, refs: [],
    rationale: "No dependence on an exact quote after the material funding downside is bounded.",
  };
  expect(score(f).points).toBe(0);
  f.assessment.uncertainty.excluded = [{ scenario: "distribution", material: true, reason: "Not reviewed" }];
  expect(score(f).boundedReturn.gaps).toContain("ECONOMIC_UNCERTAINTY_SET_UNQUALIFIED");
  f.assessment.uncertainty.excluded = [];
  f.assessment.dependencies.growth.status = "SENSITIVITY_ONLY";
  expect(score(f).points).toBeNull();
  expect(score(f).boundedReturn.gaps).toContain("BOUNDED_DEPENDENCY_UNQUALIFIED:growth");
});

it("rejects a mutually inconsistent funded case despite qualified individual assumptions", () => {
  const f = fixture(.04, .09, .13, 2, "8% to below 12%");
  f.assessment.conservativeCase = {
    scenarioId: "mid", independentlySupported: true,
    status: "QUALIFIED", refs: ["test"], rationale: "Analyst forecast grounded in eligible public evidence",
  };
  expect(score(f).points).toBe(2);
  f.assessment.counter = {
    status: "QUALIFIED", refs: ["test"], materialContradiction: true,
    rationale: "The retained earnings and funding path cannot finance the same asset growth at this payout.",
  };
  const result = score(f);
  expect(result.points).toBeNull();
  expect(result.boundedReturn.gaps).toContain("BOUNDED_COUNTEREVIDENCE_UNRESOLVED");
  expect(result.boundedReturn.gaps).not.toContain("BOUNDED_DEPENDENCY_UNQUALIFIED:growth");
});

it("checks zero-credit, exact horizon, comparable entitlements and terminal economics", () => {
  const f = fixture(.03, .05, .07, 0, "Below 8%");
  f.assessment.paths[1].equivalentDps[0] = 100;
  expect(score(f).boundedReturn.gaps).toContain("RETURN_PATHS_OR_BOUNDARIES_UNQUALIFIED");
  f.assessment.terminal = "2030-12-31";
  f.assessment.investorEntitlement.noDoubleDilution = false;
  f.assessment.dependencies.terminal_stub.status = "UNBOUNDED";
  expect(score(f).boundedReturn.gaps).toEqual(expect.arrayContaining(["FIVE_YEAR_HORIZON_REQUIRED",
    "INVESTOR_ENTITLEMENT_OR_DILUTION_UNALIGNED", "BOUNDED_DEPENDENCY_UNQUALIFIED:terminal_stub"]));
});

it("rejects a stale price proposal and propagates only relevant adverse evidence", () => {
  const f = fixture(.03, .05, .07, 0, "Below 8%");
  f.input.market.price += 100;
  expect(score(f).points).toBeNull();
  f.input.market.price -= 100;
  const counter = f.input.routes.B["VAL-PRIMARY"]!.counterevidence;
  counter.disposition = "MATERIAL_CONTRADICTION";
  counter.commonDependency = "discount_rate";
  expect(score(f).points).toBe(0);
  counter.commonDependency = "funding_downside";
  expect(score(f).boundedReturn.gaps).toContain("MATERIAL_COMMON_DEPENDENCY_ADVERSE_VETO");
});

it("replays actual FPT and leaves the other valuation rubrics byte-identical", () => {
  const out = execFileSync(process.execPath, command, { encoding: "utf8" });
  const r = JSON.parse(out);
  const sealed = readFileSync(`${dir}/v1.2/FPT_VALUATION_RESULT.json`, "utf8");
  const current = r.executables[0];
  const historic = JSON.parse(sealed).executables[0];
  expect(current.path).toBe(historic.path);
  expect(current.sha256).toBe(createHash("sha256").update(readFileSync(current.path)).digest("hex"));
  expect(out.replace(current.sha256, historic.sha256)).toBe(sealed);
  for (const period of ["annual", "current"]) {
    expect(r.valuation[period][0]).toEqual(retained.valuation[period][0]);
    expect(r.valuation[period][2]).toEqual(retained.valuation[period][2]);
    expect(r.valuation[period][1].points).toBeNull();
  }
  expect(r.valuation.current[1].boundedReturn).toMatchObject({ qualification: "SENSITIVITY_ONLY_RANGE",
    coveredBands: ["Below 8%", "8% to below 12%"], qualifiedRange: null });
  expect(r.aggregation).toMatchObject({ assessedPoints: 34, ratedWeight: 65, formalScore: null });
  expect(r.investmentDecisionInput.formalDecisionAuthorized).toBe(false);
  expect(spawnSync(process.execPath, [...command, "--publish"]).status).toBe(1);
});

it.each([[.08, 2, "8% to below 12%"], [.12, 4, "12% to below 15%"], [.15, 6, "15% to below 18%"]] as const)
("assigns the exact lower boundary %s to its canonical band", (lo, points, band) => {
  expect(score(fixture(lo, lo + .005, lo + .01, points, band)).points).toBe(points);
});

it("qualifies an independently supported bounded conservative zero through the provisional entry point", () => {
  const { input, assessment } = fixture(.01, .05, .11, 0, "Below 8%");
  input.market.evidence = "RETAINED_RAW_CLOSE";
  input.routes.B = {};
  const model = { ...input.routes.A["VAL-RET"]!, dependencies: [] };
  assessment.conservativeCase = { scenarioId: "mid", independentlySupported: true, status: "QUALIFIED",
    refs: ["test"], rationale: "Funded operations and documented exit reflect an independent conservative case." };
  const rationale = "Independently supported conservative case within a material cross-band valuation range.";
  const freeze = "c".repeat(64);
  const expiry = new Date(input.cutoff + "T00:00:00Z");
  expiry.setUTCDate(expiry.getUTCDate() + 30);
  const until = expiry.toISOString().slice(0, 10);
  const initial: AnalystValuationPacket["initial"] = {
    ticker: input.ticker, cutoff: input.cutoff, terminal: assessment.terminal,
    market: input.market, confidence: input.confidence, freeze, revision: 0,
    models: {}, estimates: [],
    returnBasis: { shareBasis: input.market.shareBasis, proRataNeutral: true, noDoubleDilution: true,
      terminalExtension: rationale, cashTiming: rationale, refs: ["test"] },
    provisionalForecast: { amendment: WP5_PROVISIONAL_AMENDMENT, rows: { "VAL-RET": { A: {
      model, boundedReturn: assessment,
      selection: { reference: "Conservative", rationale, alternatives: rationale, counterevidence: rationale,
        uncertainty: rationale, fullQualificationGap: rationale, refs: ["test"],
        plausibleBands: ["Below 8%", "8% to below 12%"], confidence: "LOW" },
      applicability: { expiresOn: until, forecastThrough: assessment.terminal,
        annualCutoff: until, triggers: ["Later annual release"] },
    } } } },
  };
  const run = () => proposeAnalystValuation(input, initial, freeze, () => freeze, () => true)
    .find(row => row.id === "VAL-RET")!;
  expect(run().provisionalForecast?.gaps).toEqual([]);
  expect(run().provisionalForecast).toMatchObject({ status: "PROPOSED_ONLY", points: 0, band: "Below 8%" });
  assessment.dependencies.dilution.status = "SENSITIVITY_ONLY";
  expect(run().provisionalForecast).toMatchObject({ status: "OPEN", points: null,
    gaps: expect.arrayContaining(["A:BOUNDED_DEPENDENCY_UNQUALIFIED:dilution"]) });
});
