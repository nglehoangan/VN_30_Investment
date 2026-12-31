import { resolve } from "node:path";
import { openDatabase } from "@/infrastructure/db/client";
import { loadDatabaseConfig } from "@/infrastructure/config/database";
import { PrismaIncrementalScoringCache } from "@/infrastructure/repositories/incremental-scoring-cache";

const root = process.cwd();
const database = resolve(root, "data/vn30.sqlite");
const client = await openDatabase(loadDatabaseConfig({ DATABASE_URL: `file:${database}` }, root));
const cache = new PrismaIncrementalScoringCache(client);
const ids = [
  "VNM-current-remediation-unadopted",
  "acb-official-limited-v3-20261030-f545916a91a1",
  "acb-official-limited-v4-20261030-60771d30b8aa",
  "fpt-limited-v8-2026-11-13",
];
const receipt = [];
try {
  for (const id of ids) {
    const card = await cache.findByKey(`published-scorecard:${id}`);
    receipt.push({
      id,
      found: card !== null,
      idMatch: card?.id === id,
      hasTotalScore: typeof card?.totalScore === "string",
    });
  }
  console.log(JSON.stringify({ contract: "separate-process-cache-reuse-v1", receipt }, null, 2));
} finally {
  await client.$disconnect();
}
