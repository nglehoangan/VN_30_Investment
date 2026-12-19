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
const prefix = "src/domain/current-scoring/valuation-research-";
const { evaluateValuationV11 } = await jiti.import(resolve(prefix + "v11.ts"));
const { evaluateBoundedReturn } = await jiti.import(resolve(prefix + "v12.ts"));
const { validateProvisionalForecast } = await jiti.import(resolve(prefix + "v20-campaign.ts"));
const { packets, control } = JSON.parse(readFileSync(0, "utf8"));
const results = {};
for (const [rubric, payload] of Object.entries(packets)) {
  const { baseline, packet } = payload.assessment;
  const input = { ...baseline, routes: { ...baseline.routes, A: packet.initial.models } };
  const usable = ref => payload.refs.includes(ref);
  const direct = evaluateValuationV11(input, usable, false, true).find(row => row.id === rubric);
  const bounded = rubric === "VAL-RET" ? evaluateBoundedReturn(input, packet.initial.boundedReturn, usable, false, true) : null;
  results[rubric] = { direct, bounded };
}
if (control) {
  const { baseline, packet } = control.assessment;
  const model = packet.initial.models["VAL-RET"];
  const refs = control.refs;
  const reason = "Controlled qualified zero on a five-year route with weaker exit multiple.";
  assert(model && packet.initial.boundedReturn?.proposal?.points === 0);
  const candidate = {
    model, boundedReturn: packet.initial.boundedReturn,
    selection: {reference: reason, rationale: reason, alternatives: reason, counterevidence: reason,
      uncertainty: reason, fullQualificationGap: reason, refs, plausibleBands: [packet.initial.boundedReturn.proposal.band], confidence: "MEDIUM"},
    applicability: {expiresOn:"2027-03-01",forecastThrough:"2031-11-30",annualCutoff:"2027-03-31",triggers:[reason]},
  };
  const args = ["VAL-RET", {A:candidate}, baseline, baseline, ref => refs.includes(ref), false,
    row => createHash("sha256").update(JSON.stringify(row)).digest("hex"), undefined, undefined];
  const forecast = validateProvisionalForecast(...args, true, [], true);
  assert.equal(forecast.points, 0, JSON.stringify(forecast));
  assert.equal(forecast.status, "PROPOSED_ONLY");
  const noReview = validateProvisionalForecast(...args, false, [], true);
  assert.equal(noReview.status, "OPEN");
  results.control = { forecast, noReview, candidate };
}
process.stdout.write(JSON.stringify(results));
