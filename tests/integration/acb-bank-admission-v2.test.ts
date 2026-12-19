import { readFileSync } from 'node:fs';
import { fileURLToPath } from 'node:url';
import { PrismaBetterSqlite3 } from '@prisma/adapter-better-sqlite3';
import { expect, it } from 'vitest';
import { PrismaClient } from '@/infrastructure/db/generated/client';
import { qualifyAcbBankReceipt, withRegisteredAcbF1Admission } from '../../app/server/acb-bank-admission-v2';
import { instant } from '@/shared/time';

const cutoff = '2026-11-30';
const knownAt = '2026-12-02T07:13:00.000Z';

it('keeps receipt availability exact and marks later acquisition as retrospective', () => {
 expect(qualifyAcbBankReceipt(cutoff, cutoff, '2026-12-02T07:12:28.713034+00:00', knownAt))
  .toEqual({canonicalReceipt:'2026-12-02T07:12:28.714Z',retrospective:true,historicalPITQualified:false});
 expect(qualifyAcbBankReceipt(cutoff, cutoff, '2026-11-30T08:30:00.000Z', knownAt))
  .toEqual({canonicalReceipt:'2026-11-30T08:30:00.000Z',retrospective:false,historicalPITQualified:false});
});
it.each([undefined,'','2026-11-30','2026-11-31T08:30:00.000Z','2026-11-30T25:30:00.000Z'])(
 'rejects unqualified receipt %s', receipt => {
  expect(() => qualifyAcbBankReceipt(cutoff,cutoff,receipt,knownAt)).toThrow();
 },
);
it('rejects an incorrect observation cutoff, a pre-cutoff receipt and knowledge acquired later', () => {
 expect(() => qualifyAcbBankReceipt(cutoff,'2026-11-29',knownAt,knownAt)).toThrow('ACB_BANK_OBSERVATION_CUTOFF');
 expect(() => qualifyAcbBankReceipt(cutoff,cutoff,'2026-11-29T08:30:00.000Z',knownAt)).toThrow('ACB_BANK_RECEIPT_INELIGIBLE');
 expect(() => qualifyAcbBankReceipt(cutoff,cutoff,'2026-12-02T07:13:00.001Z',knownAt)).toThrow('ACB_BANK_RECEIPT_INELIGIBLE');
});
it('consumes the existing approved BANK admission and reproduces the predecessor dataset hash', async () => {
 const root = fileURLToPath(new URL('../../', import.meta.url));
 const reference = JSON.parse(readFileSync(new URL(
  '../../docs/fundamental-data-engine/acb-scoring-readiness/2026-11-19/assessment/ACB_BANK_SCORING_REFERENCE.json',
  import.meta.url,
 ), 'utf8'));
 const version = {
  path:'docs/fundamental-data-engine/acb-scoring-readiness/2026-11-19/f1-successor/F1_RUNTIME_APPROVED_RECOVERY.json',
  sha256:'b16f6b75bf326922e80c73e5e2f773f4152d7b5884bb606c7c81adf0c13f5b9b',
 };
 const db = new PrismaClient({adapter:new PrismaBetterSqlite3({
  url:fileURLToPath(new URL('../../data/vn30.sqlite',import.meta.url)),readonly:true,fileMustExist:true,
 })});
 try {
  await withRegisteredAcbF1Admission(db,root,version,async route=>{
   const [parent] = await db.$queryRaw<{ dataset_id: string; native_manifest_hash: string }[]>`
    SELECT dataset_id, json_extract(body, '$.nativeManifestHash') AS native_manifest_hash
    FROM current_financial_enrichment WHERE id = ${reference.bindingId}
   `;
   const result=await route.consume(parent.dataset_id,reference.context);
   expect(result.datasetHash).toBe(parent.native_manifest_hash);
   expect(result.facts).toHaveLength(14);
   expect(result.price.value).toBe('21000');
  }, {now:()=>instant(reference.context.knownAt)});
 } finally {await db.$disconnect();}
});
