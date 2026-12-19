// Execute only the registered WP input contracts. Existing selectors own scoring and fallback.
import assert from "node:assert/strict";
import { createHash } from "node:crypto";
import { readFileSync, realpathSync } from "node:fs";
import { createRequire } from "node:module";
import { resolve } from "node:path";
import { pathToFileURL } from "node:url";

const requireVitest = createRequire(realpathSync(resolve("node_modules/vitest/package.json")));
const requireVite = createRequire(requireVitest.resolve("vite/package.json"));
const { createJiti } = await import(pathToFileURL(requireVite.resolve("jiti")).href);
const jiti = createJiti(import.meta.url, { alias: { "@": resolve("src") }, fsCache: false });

const { modulePath, entry, assessment, sector, refs, rubric, identity, locators, proposalOnly = false } =
  JSON.parse(readFileSync(0, "utf8"));
const eligible = new Set(refs);
const module = await jiti.import(resolve(modulePath));
const evaluator = module[entry];
const usable = ref => eligible.has(ref);
const digest = value => createHash("sha256").update(JSON.stringify(value)).digest("hex");
const known = (ref, pointer) => usable(ref) && Object.hasOwn(locators, ref) && locators[ref] === pointer;
const reviewed = assessment.packet;
let result;
if (entry === "evaluateAnalystValuation") {
  const { baseline } = assessment;
  assert.equal(baseline.ticker, identity.ticker);
  assert.equal(baseline.cutoff, identity.cutoff);
  assert.equal(baseline.sector, sector);
  assert(usable(assessment.marketRef));
  result = compoundRow(proposalOnly
    ? module.proposeAnalystValuation(baseline, reviewed.initial, reviewed.freeze, digest, usable)
    : evaluator(baseline, reviewed, digest, usable));
} else if (["evaluateRiskGovernance", "assessCapitalAllocation"].includes(entry)) {
  const { nativeFreeze } = assessment;
  assert.equal(nativeFreeze.ticker, identity.ticker);
  assert.equal(nativeFreeze.cutoff, identity.cutoff);
  assert(nativeFreeze.informationCutoff <= identity.cutoff);
  if (entry === "assessCapitalAllocation") {
    assert.equal(nativeFreeze.sector, sector);
    result = compoundRow(proposalOnly
      ? module.proposeCapitalAllocation(nativeFreeze, reviewed.initial, digest, known)
      : evaluator(nativeFreeze, reviewed, digest, known));
  } else {
    assert(module.riskIds.includes(rubric));
    // Keep the complete signed packet intact. Absent sensitivity cannot qualify
    // RG-UNC in the grouped evaluator and is irrelevant to the other WP6 rows.
    let sensitivity = { rows: [], joint: { downside: null, base: null, upside: null } };
    if (rubric === "RG-UNC") {
      const { price, priceRef, scenarios } = assessment;
      assert(usable(priceRef) && Number.isFinite(price) && price > 0, "RG-UNC requires a qualified market price");
      assert(scenarios?.downside && scenarios?.base && scenarios?.upside, "RG-UNC requires joint scenarios");
      sensitivity = module.thesisSensitivity(price, scenarios);
    }
    result = compoundRow(proposalOnly
      ? module.proposeRiskGovernance(nativeFreeze, reviewed.initial, sensitivity, digest, known)
      : evaluator(nativeFreeze, reviewed, sensitivity, digest, known));
  }
} else {
  result = entry === "scoreCompetitiveAdvantage"
    ? evaluator(assessment, usable)
    : evaluator(assessment, sector, usable);
}

function compoundRow(rows) {
  const row = rows.find(item => item.id === rubric);
  assert(row);
  const route = row.routeQualification?.route;
  const selected = route ? row.routes[route] : null;
  if (row.provisionalForecast?.status === "PROVISIONAL") {
    // The historical receipt contract cannot represent freshly provisional
    // effective coverage. Keep it in the explicit research result.
    return { ...row, points: null, rubricId: rubric, route, band: null };
  }
  return { ...row, rubricId: rubric, route, band: selected?.band ?? selected?.model?.band ?? null };
}

process.stdout.write(JSON.stringify(result));
