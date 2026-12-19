import { readFileSync } from "node:fs";
import { fileURLToPath } from "node:url";
import { PrismaBetterSqlite3 } from "@prisma/adapter-better-sqlite3";
import { expect, it, vi } from "vitest";
import { PrismaClient } from "@/infrastructure/db/generated/client";
import { calculateScorecard } from "@/domain/current-scoring/scorecard";
import { RUBRICS } from "@/domain/scoring/methodology";
import { snapshotHash } from "@/infrastructure/fundamentals/snapshot-hash";
import { createCurrentDatasetConsumer } from "../../tools/scoring/acb-bank-adapter";

vi.mock("server-only", () => ({}));

it("replays every canonical rubric on the exact retained ACB V4 BANK input", async () => {
  const file = new URL("../../docs/fundamental-data-engine/acb-scoring-readiness/2026-11-22-v4/V4_ASSESSMENT.json", import.meta.url);
  const { input, datasetHash } = JSON.parse(readFileSync(file, "utf8"));
  expect(input.currentPurpose.economicCutoff).toBe("2026-10-30");
  expect(input.normalization.sector).toBe("BANK");
  expect(input.securityId).toBe("658fafbe-65b3-4176-999f-d4d32e1bd838");
  const reference = JSON.parse(readFileSync(new URL(
    "../../docs/fundamental-data-engine/acb-scoring-readiness/2026-11-19/assessment/ACB_BANK_SCORING_REFERENCE.json",
    import.meta.url,
  ), "utf8"));
  const root = fileURLToPath(new URL("../../", import.meta.url));
  const db = new PrismaClient({ adapter: new PrismaBetterSqlite3({
    url: fileURLToPath(new URL("../../data/vn30.sqlite", import.meta.url)),
    readonly: true, fileMustExist: true,
  }) });
  try {
    const consumer = createCurrentDatasetConsumer(db, root, {
      ticker: "ACB", sector: "BANK", securityId: input.securityId, cutoff: input.currentPurpose.economicCutoff,
    });
    const dataset = await consumer.resolve(reference, reference.context);
    expect(snapshotHash(dataset)).toBe(datasetHash);
    await expect(consumer.resolve(reference, { ...reference.context, economicCutoff: "2026-11-30" }))
      .rejects.toThrow("BANK_DATASET_IDENTITY");
  } finally {
    await db.$disconnect();
  }
  const card = calculateScorecard(input, snapshotHash);
  expect(card.ticker).toBe("ACB");
  expect(card.subcategories.map(row => row.id)).toEqual(RUBRICS.map(row => row.id));
  expect(card.subcategories.reduce((sum, row) => sum + row.max, 0)).toBe(100);
  const rated = card.subcategories.filter(row => row.points !== null);
  expect(rated).toHaveLength(14);
  expect(rated.reduce((sum, row) => sum + row.max, 0)).toBe(58);
  expect(rated.reduce((sum, row) => sum + (row.points ?? 0), 0)).toBe(18);
  expect(card.totalScore).toBeNull();
  console.log(JSON.stringify({ cutoff: input.currentPurpose.economicCutoff, rubrics: card.subcategories.map(
    row => ({ id: row.id, state: row.status, assessmentPresent: row.assessment !== null }),
  ) }));
});
