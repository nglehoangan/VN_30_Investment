// Reuse the registered BANK admission and consumer against an isolated fixture DB.
import assert from "node:assert/strict";
import { createRequire } from "node:module";
import { realpathSync, statSync } from "node:fs";
import { resolve } from "node:path";
import { pathToFileURL } from "node:url";
import { DatabaseSync } from "node:sqlite";

const [target, registrationPath, registrationHash, datasetId] = process.argv.slice(2);
const root = realpathSync(".");
const allowed = resolve(root, "outputs/vn30-rollout/acceptance/full-integration-acb-v1/admission.sqlite");
assert(target === allowed && realpathSync(target) === allowed && statSync(target).nlink === 1,
  "EXACT_ISOLATED_DATABASE_REQUIRED");
const vitest = createRequire(realpathSync(resolve("node_modules/vitest/package.json")));
const vite = createRequire(vitest.resolve("vite/package.json"));
const { createJiti } = await import(pathToFileURL(vite.resolve("jiti")).href);
const jiti = createJiti(import.meta.url, { alias: { "@": resolve(root, "src") }, fsCache: false });
const { companyBankIncremental } = await jiti.import(resolve(root, "src/infrastructure/source-admission/company-bank-incremental.ts"));
const database = new DatabaseSync(target);
try {
  const connection = {
    $queryRawUnsafe: async (sql, ...args) => database.prepare(sql).all(...args),
    $executeRawUnsafe: async (sql, ...args) => database.prepare(sql).run(...args).changes,
    $transaction: async operation => {
      database.exec("BEGIN IMMEDIATE");
      try {
        const value = await operation(connection);
        database.exec("COMMIT");
        return value;
      } catch (error) {
        database.exec("ROLLBACK");
        throw error;
      }
    },
  };
  const consumer = companyBankIncremental(connection, root, { path: registrationPath, sha256: registrationHash });
  const binding = await consumer.admit();
  assert.equal(binding.id, datasetId);
  const consumed = await consumer.consume(datasetId);
  assert.deepEqual(consumed, binding);
  assert.equal(database.prepare("PRAGMA integrity_check").get().integrity_check, "ok");
  assert.equal(database.prepare("PRAGMA foreign_key_check").all().length, 0);
  process.stdout.write(JSON.stringify(binding));
} finally {
  database.close();
}
