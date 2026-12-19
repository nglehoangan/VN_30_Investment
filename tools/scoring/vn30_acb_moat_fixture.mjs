// Exact ACB BQ-MOAT input and expected result are verified by the fixture controller.
import assert from "node:assert/strict";
import { createRequire } from "node:module";
import { readFileSync, realpathSync } from "node:fs";
import { resolve } from "node:path";
import { pathToFileURL } from "node:url";

const { input, evidence, expected } = JSON.parse(readFileSync(0, "utf8"));
const vitest = createRequire(realpathSync(resolve("node_modules/vitest/package.json")));
const vite = createRequire(vitest.resolve("vite/package.json"));
const { createJiti } = await import(pathToFileURL(vite.resolve("jiti")).href);
const jiti = createJiti(import.meta.url, { alias: { "@": resolve("src") }, fsCache: false });
const { scoreIncrementalCompetitiveAdvantage } = await jiti.import(resolve("src/domain/current-scoring/bq-moat-incremental.ts"));
const actual = scoreIncrementalCompetitiveAdvantage({ ...input, evidence });
assert.deepEqual(actual, expected);
process.stdout.write(JSON.stringify(actual.effectiveScore));
