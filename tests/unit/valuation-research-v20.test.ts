import { createHash } from "node:crypto";
import { execFileSync, spawnSync } from "node:child_process";
import { readFileSync } from "node:fs";
import { expect, it } from "vitest";
import { evaluateAnalystValuation, reconcileValuationForecast, WP5_PROVISIONAL_AMENDMENT, type ForecastRoute, type AnalystValuationPacket } from "@/domain/current-scoring/valuation-research-v20";
import type { ValuationReviewV11 } from "@/domain/current-scoring/valuation-research-v11";
import { valuationMethods } from "@/domain/current-scoring/valuation-research";
import { WP5_FEASIBILITY_AMENDMENT } from "@/domain/current-scoring/valuation-research-v20-campaign";
import { summarizeProvisionalForecastCoverage } from "@/domain/current-scoring/research-effective-score";

const dir = "docs/fundamental-data-engine/fpt-valuation-forward-return/v2.0";
const digest = (data: unknown) => createHash("sha256").update(JSON.stringify(data)).digest("hex");
const cutoff = "2025-12-31";
const refs = ["synthetic"];
const reason = "Synthetic documented earnings, constrained cash realization and bounded adverse case.";
type Id = keyof AnalystValuationPacket["initialReview"]["assessments"];

function fixture() {
  const market: ValuationReviewV11["market"] = { ticker: "TEST", exchange: "HOSE", date: cutoff,
    price: 100, shares: 1000, evidence: "SYNTHETIC_TEST", rawField: "GiaDongCua", shareBasis: "TEST",
    verifiedPrice: true, verifiedShares: true };
  const confidence = { dimensions: [2, 1, 2, 1, 1] as const, rationale: reason };
  const input: ValuationReviewV11 = { ticker: "TEST", exchange: "HOSE", cutoff, sector: "TECHNOLOGY",
    market, confidence, assumptions: [], routes: { A: {}, B: {} },
    modelFresh: true, financialChange: false, corporateAction: false };
  const freeze = "a".repeat(64);
  const initial: AnalystValuationPacket["initial"] = { freeze, revision: 0, ticker: input.ticker, cutoff,
    terminal: "2030-12-31", market: { ...market }, confidence, models: {}, estimates: [],
    returnBasis: { shareBasis: market.shareBasis, proRataNeutral: true, noDoubleDilution: true,
      terminalExtension: reason, cashTiming: reason, refs } };
  const assessments = {} as AnalystValuationPacket["initialReview"]["assessments"];
  for (const [id, values, points, band] of [
    ["VAL-PRIMARY", { normalized_eps: 10, fair_pe: [8, 12] }, 4, "Fair"],
    ["VAL-RET", { normalized_eps: 10, growth: [0, .04], dilution: .01, exit_pe: [6, 10] }, 0, "Below 8%"],
    ["VAL-MOS", { normalized_eps: 8, fair_pe: 8 }, 1, "Thin/meaningful downside"],
  ] as const) {
    const model = `synthetic-${id}`;
    initial.models[id] = { id: model, method: "NORMALIZED_EARNINGS", rubric: id, route: "A", cutoff,
      dependencies: Object.keys(values), qualifiedScope: true,
      proposal: { points, band, basisPrice: 100, basisShares: 1000, rationale: reason, higher: reason,
        lower: reason, strongerEvidence: false },
      crossCheck: { rubric: id, model, status: "RESOLVED", refs, reason },
      counterevidence: { refs, disposition: "BOUNDED_LIMITATION", rationale: reason },
      maximumSupported: false, impairmentReviewed: true,
    };
    for (const [key, value] of Object.entries(values)) {
      initial.estimates.push({ id: key, classification: "ANALYST_ESTIMATE", value, unit: "synthetic",
        cutoff, period: "synthetic", refs, rationale: reason, derivation: reason, materiality: reason,
        downside: reason, counterevidence: reason, sensitivity: reason, scope: reason, commonDependency: key,
        limitations: reason, fresh: true, models: [model], rubrics: [id], alternatives: reason,
        historicalAnchor: reason, externalAnchor: null });
    }
    assessments[id] = { disposition: "ACCEPTED_WITH_LIMITATIONS", dependencies: Object.keys(values),
      blockers: [], limits: reason, dimensions: Array.from({ length: 6 }, (_, i) => ({
        id: `RV0${i + 1}`, challenge: reason, effect: reason, materiality: "MATERIAL", refs: i === 1 ? [] : refs,
        verdict: i === 1 ? "OPTIONAL_ABSENT" : i === 4 ? "LIMITATION" : "SUPPORTED",
      })) };
  }
  const scenarios = [0, .02, .04].map((growth, i) => ({ eps: 10, growth, dilution: .01, payout: 0, exitMultiple: 6 + 2 * i }));
  Object.assign(initial.models["VAL-RET"]!, { dividendCredit: "ZERO_CREDIT",
    scenarios: { downside: scenarios[0], base: scenarios[1], upside: scenarios[2] } });
  const review = { proposal: digest(initial), freeze, revision: 0 as const, assessments };
  return { input, packet: { freeze, initial, initialReview: review, finalReview: structuredClone(review) } as AnalystValuationPacket };
}
type Fixture = ReturnType<typeof fixture>;
const run = ({ input, packet }: Fixture, synthetic = true) =>
  evaluateAnalystValuation(input, packet, digest, ref => refs.includes(ref), synthetic);
function rebind({ packet }: Fixture) {
  packet.initialReview.proposal = digest(packet.initial);
  packet.finalReview = structuredClone(packet.initialReview);
}

it.each(Object.entries(valuationMethods).flatMap(([sector, methods]) =>
  methods.map(method => [sector as ValuationReviewV11["sector"], method] as const)))(
  "accepts documented forward inputs for %s / %s across all three rubrics",
  (sector, method) => {
    const f = fixture();
    f.input.sector = sector;
    f.packet.initial.feasibilityAmendment = WP5_FEASIBILITY_AMENDMENT;
    f.packet.initial.models["VAL-MOS"]!.impairmentAssessment = {
      treatment: "REFLECTED_IN_MODEL", lossBridge: "Conservative earnings include the scoped losses once.", refs,
    };
    for (const id of Object.keys(f.packet.initial.models) as Id[]) {
      const model = f.packet.initial.models[id]!;
      model.method = method;
      if (id === "VAL-RET" || method === "NORMALIZED_EARNINGS") continue;
      const template = f.packet.initial.estimates.find(row => row.rubrics.includes(id))!;
      const inputs = { cash_basis: 10, discount_rate: .12, terminal_growth: .03 };
      f.packet.initial.estimates = f.packet.initial.estimates.filter(row => !row.rubrics.includes(id));
      for (const [key, value] of Object.entries(inputs)) {
        f.packet.initial.estimates.push({ ...template, id: key, value, period: "2030",
          commonDependency: key });
      }
      model.dependencies = Object.keys(inputs);
      f.packet.initialReview.assessments[id].dependencies = model.dependencies;
      if (id === "VAL-PRIMARY") model.valueRange = [80, 100, 120];
      if (id === "VAL-MOS") model.conservativeValue = 80;
    }
    rebind(f);
    expect(run(f).map(row => row.points)).toEqual([4, 0, 1]);
  },
);

it("qualifies single-model Method A and rejects material unmodeled impairment", () => {
  const f = fixture();
  f.packet.initial.feasibilityAmendment = WP5_FEASIBILITY_AMENDMENT;
  const mos = f.packet.initial.models["VAL-MOS"]!;
  mos.impairmentAssessment = {
    treatment: "REFLECTED_IN_MODEL", lossBridge: "The conservative forecast embeds the recurring loss once.", refs,
  };
  rebind(f);
  expect(run(f).map(row => row.points)).toEqual([4, 0, 1]);
  mos.impairmentAssessment.treatment = "MATERIAL_UNMODELED";
  rebind(f);
  expect(run(f)[2].routes.A.gaps).toContain("MATERIAL_IMPAIRMENT_ASSESSMENT_REQUIRED");
  expect(run(f)[2].points).toBeNull();
  mos.impairmentAssessment.treatment = "REFLECTED_IN_MODEL";
  mos.impairmentAssessment.incrementalLossPerShare = 2;
  rebind(f);
  expect(run(f)[2].points).toBeNull();
});

it("qualifies reasonable estimates with optional external support absent and retains zero and negative IRR", () => {
  const f = fixture();
  const rows = run(f);
  expect(rows.map(row => row.points)).toEqual([4, 0, 1]);
  expect(rows[1].routes.A.irr).toBeLessThan(0);
  expect(rows[1].routes.A.proposal?.points).toBe(0);
  expect(run(f, false).map(row => row.points)).toEqual([null, null, null]);
});

it("binds facts, time-eligible references, review identity and assumption class", () => {
  const f = fixture();
  f.packet.initial.estimates[0].refs = ["outside-freeze"];
  expect(run(f)[0].routes.A.gaps).toContain("DATA_FREEZE_OR_PROPOSAL_REVIEW_BINDING");
  rebind(f);
  expect(run(f).map(row => row.points)).toEqual([null, 0, 1]);
  f.packet.initial.estimates[0].refs = refs;
  Object.assign(f.packet.initial.estimates[0], { classification: "FACT" });
  rebind(f);
  expect(run(f)[0].routes.A.gaps).toContain("ANALYST_ESTIMATE_LINEAGE");
  f.input.market.verifiedPrice = false;
  expect(run(f).map(row => row.points)).toEqual([null, null, null]);
});

it("reuses qualified calculated operands and excludes unsupported or post-cutoff successors", () => {
  const f = fixture();
  const rows = f.packet.initial.estimates;
  const operand = rows.shift()!;
  const retained = { ...operand, classification: "DERIVED" as const, qualification: "FACTUAL" as const };
  f.input.assumptions.push(retained);
  rebind(f);
  expect(run(f)[0].points).toBe(4);
  f.input.assumptions[0] = { ...retained, qualification: "SENSITIVITY_ONLY" };
  expect(run(f)[0].routes.A.gaps).toContain("ASSUMPTION_UNQUALIFIED:normalized_eps");
  f.input.assumptions[0] = { ...retained, cutoff: "2026-01-01" };
  expect(run(f)[0].routes.A.gaps).toContain("ASSUMPTION_UNQUALIFIED:normalized_eps");
  f.input.assumptions[0] = retained;
  rows.push(operand);
  rebind(f);
  expect(run(f)[0].routes.A.gaps).toContain("DUPLICATE_ESTIMATE_OR_FACT_OVERRIDE");
});

it("requires reasoning and rejects incorrect scenario inputs and calculation overrides independently", () => {
  const f = fixture();
  f.packet.initial.estimates[0].rationale = "";
  f.packet.initial.models["VAL-RET"]!.scenarios!.base.growth = .4;
  f.packet.initial.models["VAL-MOS"]!.conservativeValue = 999;
  rebind(f);
  const rows = run(f);
  expect(rows[0].routes.A.gaps).toContain("ASSUMPTION_UNQUALIFIED:normalized_eps");
  expect(rows[1].routes.A.gaps).toContain("QUALIFIED_RETURN_SCENARIOS_REQUIRED");
  expect(rows[2].routes.A.gaps).toContain("NORMALIZED_EARNINGS_OUTPUT_MUST_BE_CALCULATED");
});

it("requires dimension-level challenge and prevents an acceptance label or an unrequested revision from bypassing review", () => {
  const f = fixture();
  f.packet.initialReview.assessments["VAL-PRIMARY"].dimensions.pop();
  f.packet.initialReview.assessments["VAL-MOS"].dimensions[2].verdict = "BLOCKING";
  rebind(f);
  expect(run(f).map(row => row.points)).toEqual([null, 0, null]);
  f.packet.revision = { ...f.packet.initial, revision: 1, previousProposal: digest(f.packet.initial) };
  f.packet.finalReview = { ...f.packet.initialReview, proposal: digest(f.packet.revision), revision: 1 };
  expect(run(f)[1].routes.A.gaps).toContain("ONE_REVISION_CONTRACT");
});

it("allows one requested revision and blocks a second revision", () => {
  const f = fixture();
  const id: Id = "VAL-PRIMARY";
  const challenge = f.packet.initialReview.assessments[id];
  challenge.disposition = "REVISION_REQUIRED";
  challenge.dimensions[4].verdict = "BLOCKING";
  challenge.blockers = [{ code: "RB04", dependency: "fair_pe", detail: reason, simplerModel: reason, range: reason }];
  const revision = structuredClone(f.packet.initial);
  revision.revision = 1;
  revision.previousProposal = digest(f.packet.initial);
  revision.estimates.find(row => row.rubrics.includes(id) && row.id === "fair_pe")!.value = [9, 11];
  f.packet.revision = revision;
  f.packet.finalReview = { ...f.packet.finalReview, revision: 1, proposal: digest(revision) };
  expect(run(f).map(row => row.points)).toEqual([4, 0, 1]);
  Object.assign(revision, { revision: 2 });
  expect(run(f)[0].routes.A.gaps).toContain("ONE_REVISION_CONTRACT");
});

it("prioritizes a qualified Method B, enforces A ceilings, and blocks relevant adverse veto only", () => {
  const f = fixture();
  const model = structuredClone(f.packet.initial.models["VAL-PRIMARY"]!);
  f.input.routes.B["VAL-PRIMARY"] = { ...model, route: "B", proposal: { ...model.proposal!, points: 3, band: "Slightly expensive" } };
  f.input.assumptions = f.packet.initial.estimates.filter(row => row.rubrics.includes("VAL-PRIMARY"))
    .map(row => ({ ...row, classification: "ESTIMATE", qualification: "QUALIFIED_ESTIMATE" }));
  expect(run(f)[0]).toMatchObject({ points: 3, routeQualification: { route: "B" } });
  f.input.routes.B["VAL-PRIMARY"].counterevidence.disposition = "MATERIAL_CONTRADICTION";
  f.input.routes.B["VAL-PRIMARY"].counterevidence.commonDependency = "normalized_eps";
  expect(run(f).map(row => row.points)).toEqual([null, null, null]);
  f.input.routes.B["VAL-PRIMARY"].counterevidence.commonDependency = "discount_rate";
  Object.assign(f.packet.initial.models["VAL-PRIMARY"]!.proposal!, { points: 7, band: "Very attractive" });
  rebind(f);
  expect(run(f)[0].routes.A.gaps).toContain("CANONICAL_BAND_OR_CEILING");
  expect(run(f)[2].points).toBe(1);
});

it("binds share entitlement, terminal stub and pricing refresh, and invalidates on material financial change", () => {
  const f = fixture();
  f.packet.initial.returnBasis!.noDoubleDilution = false;
  rebind(f);
  expect(run(f)[1].routes.A.gaps).toContain("INVESTOR_ENTITLEMENT_OR_TERMINAL_BASIS_UNQUALIFIED");
  f.packet.initial.returnBasis!.noDoubleDilution = true;
  f.packet.initial.terminal = "2030-10-31";
  rebind(f);
  expect(run(f)[1].routes.A.gaps).toContain("FIVE_YEAR_HORIZON_REQUIRED");
  f.packet.initial.terminal = "2030-12-31";
  f.input.market.price = 102;
  rebind(f);
  expect(run(f)[1].points).toBeNull();
  f.packet.initial.market.price = 102;
  for (const row of Object.values(f.packet.initial.models)) row.proposal!.basisPrice = 102;
  rebind(f);
  expect(run(f).map(row => row.points)).toEqual([4, 0, 1]);
  f.input.financialChange = true;
  expect(run(f).map(row => row.points)).toEqual([null, null, null]);
});

it("replays frozen FPT through the real research entrypoint and rejects publication switches", () => {
  const command = ["tools/scoring/validate_fpt_analyst_valuation.mjs", "--ticker", "FPT"];
  const result = execFileSync(process.execPath, command, { encoding: "utf8" });
  const data = JSON.parse(result);
  const sealed = readFileSync(`${dir}/FPT_VALUATION_RESULT.json`, "utf8");
  const current = data.executables[0];
  const historic = JSON.parse(sealed).executables[0];
  expect(current.path).toBe(historic.path);
  expect(current.sha256).toBe(createHash("sha256").update(readFileSync(current.path)).digest("hex"));
  expect(result.replace(current.sha256, historic.sha256)).toBe(sealed);
  expect(data.aggregation).toMatchObject({ assessedPoints: 39, ratedWeight: 85, formalScore: null,
    coverage: { effective: { count: 16, weight: 85 } } });
  expect(data.aggregation.routeQualifications.filter((row: { id: string }) => row.id.startsWith("VAL-"))
    .map((row: { route: string }) => row.route)).toEqual(["A", "A", "A"]);
  expect(data.investmentDecisionInput.formalDecisionAuthorized).toBe(false);
  expect(Object.keys(JSON.parse(readFileSync(`${dir}/DATA_FREEZE_ANNUAL.json`, "utf8")).researchDocuments))
    .toEqual(["ERE04", "ERE06"]);
  expect(spawnSync(process.execPath, [...command, "--publish"]).status).toBe(1);
});


it("invokes the native compound bridge on controlled fixture inputs", () => {
  const runner = "tools/scoring/vn30_wr01_native.mjs";
  const { input, packet } = fixture();
  input.market.evidence = "RETAINED_RAW_CLOSE";
  packet.initial.market.evidence = "RETAINED_RAW_CLOSE";
  rebind({ input, packet });
  for (const [rubric, points] of [["VAL-PRIMARY", 4], ["VAL-RET", 0], ["VAL-MOS", 1]]) {
    const options = { modulePath: "src/domain/current-scoring/valuation-research-v20.ts", entry: "evaluateAnalystValuation",
      assessment: { baseline: input, packet, marketRef: refs[0] }, sector: input.sector, refs, rubric,
      identity: { ticker: input.ticker, cutoff: input.cutoff }, locators: {} };
    const result = JSON.parse(execFileSync(process.execPath, [runner], { input: JSON.stringify(options), encoding: "utf8" }));
    expect(result).toMatchObject({ rubricId: rubric, points });
    expect(result.band).toBeTruthy();
  }
}, 30_000);

function forecastFixture(id: Id) {
  const f = fixture();
  const model = f.packet.initial.models[id]!;
  delete f.packet.initial.models[id];
  const candidate: ForecastRoute = {
    model,
    selection: { reference: "Conservative", rationale: reason, alternatives: reason,
      counterevidence: reason, uncertainty: reason, fullQualificationGap: reason, refs,
      plausibleBands: [model.proposal!.band], confidence: "LOW" },
    applicability: { expiresOn: "2026-06-30", forecastThrough: "2030-12-31",
      annualCutoff: "2026-12-31", triggers: ["Audited statements"] },
  };
  f.packet.initial.provisionalForecast = { amendment: WP5_PROVISIONAL_AMENDMENT, rows: { [id]: { A: candidate } } };
  f.packet.forecastContext = { asOf: "2026-02-01", materialInvalidation: false };
  const sign = (selected = candidate) => {
    f.packet.initialReview.assessments[id].provisionalForecast = {
      candidate: digest(selected), disposition: "ACCEPTED_WITH_LIMITATIONS", reviewedOn: "2026-01-15",
    };
    rebind(f);
  };
  sign();
  return { f, candidate, sign };
}

it("keeps confirmed precedence and independently reviewed provisional zero separate from official scoring", () => {
  const { f, candidate, sign } = forecastFixture("VAL-RET");
  candidate.selection.plausibleBands.push("8% to below 12%");
  const bandNames = ["Below 8%", "8% to below 12%"];
  expect(candidate.selection.plausibleBands).toEqual(bandNames);
  sign();
  const accepted = run(f)[1];
  expect(accepted.provisionalForecast).toMatchObject({ status: "PROVISIONAL", points: 0,
    formalScore: null, rankingEligible: false, confidence: "LOW" });
  candidate.selection.confidence = "HIGH";
  sign();
  expect(run(f)[1].provisionalForecast).toMatchObject({ points: 0, confidence: "HIGH" });
  f.packet.initial.models["VAL-RET"] = candidate.model;
  sign();
  expect(run(f)[1]).toMatchObject({ points: 0 });
  expect(run(f)[1].provisionalForecast).toBeUndefined();
});

it("requires independent review and expires or invalidates forecasts", () => {
  const { f } = forecastFixture("VAL-MOS");
  expect(run(f)[2].provisionalForecast).toMatchObject({ status: "PROVISIONAL", points: 1 });
  f.packet.forecastContext!.asOf = "2026-07-01";
  expect(run(f)[2].provisionalForecast?.status).toBe("OPEN");
  f.packet.forecastContext!.asOf = "2026-02-01";
  f.packet.forecastContext!.materialInvalidation = true;
  expect(run(f)[2].provisionalForecast?.status).toBe("OPEN");
  f.packet.forecastContext!.materialInvalidation = false;
  delete f.packet.finalReview.assessments["VAL-MOS"].provisionalForecast;
  expect(run(f)[2].provisionalForecast?.status).toBe("OPEN");
});

it("rejects arbitrary probabilities, unsupported assumptions and missing impairment review", () => {
  const { f, candidate, sign } = forecastFixture("VAL-MOS");
  Object.assign(candidate.selection, { probabilities: [0.8, 0.2] });
  sign();
  expect(run(f)[2].provisionalForecast?.gaps).toContain("A:REFERENCE_SCENARIO_UNQUALIFIED");
  Reflect.deleteProperty(candidate.selection, "probabilities");
  candidate.model.impairmentReviewed = false;
  sign();
  expect(run(f)[2].provisionalForecast?.status).toBe("OPEN");
  candidate.model.impairmentReviewed = true;
  f.packet.initial.estimates.find(value => value.rubrics.includes("VAL-MOS"))!.refs = ["outside-freeze"];
  sign();
  expect(run(f)[2].provisionalForecast?.status).toBe("OPEN");
});

it("tries provisional detailed B before bounded A and falls back only on a qualification gap", () => {
  const id = "VAL-PRIMARY";
  const { f, candidate, sign } = forecastFixture(id);
  const detailed = structuredClone(candidate);
  detailed.model.route = "B";
  f.packet.initial.provisionalForecast!.rows[id]!.B = detailed;
  sign();
  expect(run(f)[0].provisionalForecast).toMatchObject({ status: "PROVISIONAL", route: "A", points: 4 });
  const retained = f.packet.initial.estimates.filter(row => row.rubrics.includes(id));
  f.packet.initial.estimates = f.packet.initial.estimates.filter(row => !row.rubrics.includes(id));
  f.input.assumptions.push(...retained.map(row => ({ ...row, classification: "FACT" as const, qualification: "FACTUAL" as const })));
  sign(detailed);
  expect(run(f)[0].provisionalForecast).toMatchObject({ status: "PROVISIONAL", route: "B", points: 4 });
  sign();
  expect(run(f)[0].provisionalForecast?.status).toBe("OPEN");
  f.input.routes.B[id] = { ...detailed.model, proposal: undefined, counterevidence: {
    refs, disposition: "MATERIAL_CONTRADICTION", rationale: reason, commonDependency: "normalized_eps",
  } };
  sign(detailed);
  expect(run(f)[0].provisionalForecast?.gaps).toContain("B:MATERIAL_COMMON_DEPENDENCY_ADVERSE_VETO");
});

it("reconciles comparable later actuals in a linked successor without amending the original forecast", () => {
  const forecast = { proposalHash: "a".repeat(64), asOf: cutoff, periodEnd: "2026-12-31",
    metric: "EPS", unit: "VND", basis: "ordinary", estimate: 100 };
  const actual = { availableBy: "2027-03-31", periodEnd: forecast.periodEnd, metric: forecast.metric,
    unit: forecast.unit, basis: forecast.basis, value: 95, ref: refs[0] };
  const successor = { cutoff: "2027-03-31", assessmentHash: "b".repeat(64), explanation: reason };
  expect(reconcileValuationForecast(forecast, actual, successor, ref => refs.includes(ref)))
    .toMatchObject({ forecast, successor, error: -5 });
  expect(reconcileValuationForecast(forecast, actual, { ...successor, cutoff: forecast.periodEnd }, () => true)).toBeNull();
  expect(reconcileValuationForecast(forecast, { ...actual, basis: "diluted" }, successor, () => true)).toBeNull();
});

it("keeps proposals, accepted provisional coverage, official totals and rank distinct", () => {
  const rows = [
    { id: "VAL-PRIMARY", status: "CONFIRMED_CURRENT", points: 4 },
    { id: "VAL-RET", status: "PROVISIONAL", points: 0, expiresOn: "2026-06-30", materialInvalidation: false },
    { id: "VAL-MOS", status: "PROPOSED_ONLY", points: 1 },
  ] as const;
  expect(summarizeProvisionalForecastCoverage(rows, "2026-02-01")).toMatchObject({
    confirmed: { weight: 8, points: 4 }, provisional: { weight: 8, points: 0 },
    proposed: { weight: 4, points: 1 }, effective: { weight: 16, points: 4 },
    formalScore: null, confirmedFullResearchScore: null, provisionalFullResearchScore: null, rankingEligible: false,
  });
  expect(summarizeProvisionalForecastCoverage(rows, "2026-07-01").effective.weight).toBe(8);
});
