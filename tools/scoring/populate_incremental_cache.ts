import { DatabaseSync } from "node:sqlite";
import { createHash } from "node:crypto";
import { resolve } from "node:path";
import { openDatabase } from "@/infrastructure/db/client";
import { loadDatabaseConfig } from "@/infrastructure/config/database";
import { PrismaIncrementalScoringCache } from "@/infrastructure/repositories/incremental-scoring-cache";
import type { Scorecard } from "@/domain/scoring/scorecard";

type ScoreRow = {
  id: string;
  binding_id: string;
  body: string;
  body_hash: string;
};

function findScorecard(value:unknown):Scorecard|null{
  if(!value||typeof value!=="object")return null;
  const record=value as Record<string,unknown>;
  if(typeof record.id==="string"&&Object.hasOwn(record,"totalScore")&&typeof record.securityId==="string"&&typeof record.methodology==="object")return record as unknown as Scorecard;
  for(const child of Object.values(record)){const found=findScorecard(child);if(found)return found;}
  return null;
}

const root = process.cwd();
const database = resolve(root, "data/vn30.sqlite");
const source = new DatabaseSync(database, { readOnly: true });
const rows = source.prepare(
  "SELECT id, binding_id, body, body_hash FROM current_score_artifact",
).all() as ScoreRow[];
source.close();

const config = loadDatabaseConfig({ DATABASE_URL: `file:${database}` }, root);
const client = await openDatabase(config);
const cache = new PrismaIncrementalScoringCache(client);
const receipt: unknown[] = [];

try {
  for (const row of rows) {
    const recomputed = createHash("sha256").update(row.body).digest("hex");
    if (recomputed !== row.body_hash) {
      receipt.push({ id: row.id, status: "BLOCKED", reason: "CURRENT_SCORE_BODY_HASH_MISMATCH" });
      continue;
    }
    const wrapper = JSON.parse(row.body) as { card?: Scorecard; authorization?: unknown };
    const card = wrapper.card??findScorecard(wrapper);
    if (!card || !card.id || card.id !== row.id || !card.securityId || !card.asOf || !card.calculatedAt || !card.methodology) {
      receipt.push({ id: row.id, status: "BLOCKED", reason: "CURRENT_SCORE_METADATA_MISSING" });
      continue;
    }
    const context = {
      key: `published-scorecard:${row.id}`,
      ticker: card.securityId,
      securityId: card.securityId,
      economicCutoff: card.asOf,
      knowledgeTime: card.calculatedAt,
      metricVariant: "PUBLISHED_SCORECARD",
      reportingScope: "ALL",
      formulaVersion: card.methodology.semanticVersion,
      dependencyIdentity: `current_score_artifact:${row.id}:${row.body_hash}`,
      supersedesCacheKey: null,
    };
    await cache.save(context, card);
    receipt.push({
      id: row.id,
      status: "MIGRATED",
      bodyHash: row.body_hash,
      cacheKey: context.key,
    });
  }
  console.log(JSON.stringify({ contract: "published-scorecard-cache-population-v1", receipt }, null, 2));
} finally {
  await client.$disconnect();
}
