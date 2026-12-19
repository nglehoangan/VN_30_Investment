import type { Prisma, PrismaClient } from '@/infrastructure/db/generated/client';
import { canonicalJson } from '@/domain/fundamentals/snapshot';
import { snapshotHash } from '@/infrastructure/fundamentals/snapshot-hash';
import { assertNotRevoked } from '@/infrastructure/repositories/unified-admission';
import { readSealed } from '@/domain/market-boundary/validation';
import { dateOnly, instant } from '@/shared/time';
import { checkedBody } from './current-financial';
import { sha, sourceBytes, type SourcePin } from './registry';

type Identity = {ticker:string; securityId:string; cutoff:string; exchange:'HOSE'; sector:'BANK';
 universe:{version:string;registryEntryHash:string;profile:SourcePin}};
type FactPin = {id:string;hash:string;itemId:string;period:{start:string;end:string};scope:string;unit:string;value:string;raw:SourcePin};
type Plan = {contract:string;identity:Identity;purpose:string;predecessor:{datasetId:string;sqliteBodySha256:string};
 reuseFactsByExactIdAndHash:FactPin[];shareActionAcceptanceHash:string};
type Share = {identity:Identity;purpose:string;value:string;unit:string;reportingDate:string;treasuryCoverage:string;anchor:{source:SourcePin}};
type Registration = {status:string;ownerSource:SourcePin;recordedAt:string;plan:SourcePin;share:SourcePin;
 market:{identityKey:string;id:string;hash:string;rawHash:string};code:SourcePin[];payloadHash:string};
type Row = {body:string;body_hash:string};
const PURPOSE='COMPANY_ASSESSMENT_ONLY';

function requireBinding(value:unknown, code:string):asserts value {if(!value) throw Error(code);}

/** An exact registered consumer for incremental BANK facts, without authority to issue scores. */
export function companyBankIncremental(db:PrismaClient, root:string, registration:SourcePin) {
 const approval:Registration=JSON.parse(sourceBytes(root,registration).toString());
 const plan:Plan=JSON.parse(sourceBytes(root,approval.plan).toString());
 const share:Share=JSON.parse(sourceBytes(root,approval.share).toString());
 const {identity}=plan;
 const payload={plan:approval.plan,share:approval.share,market:approval.market,code:approval.code,purpose:PURPOSE};
 const digest=snapshotHash(payload);
 requireBinding(approval.status==='APPROVED'&&digest===approval.payloadHash&&
  instant(approval.recordedAt)<=new Date().toISOString(),'COMPANY_BANK_EXACT_ADMISSION_REQUIRED');
 const statements=sourceBytes(root,approval.ownerSource).toString().split(/\r?\n/);
 requireBinding(statements.includes(`Approve exact BANK Company Assessment dataset admission ${digest}`)&&
  statements.includes(`Approve exact ${identity.ticker} BANK share-action acceptance ${plan.shareActionAcceptanceHash} for ${identity.cutoff} under ${PURPOSE}.`),
  'COMPANY_BANK_OWNER_SCOPE');
 requireBinding(plan.contract==='acb-bank-incremental-successor-plan-v1'&&plan.purpose===PURPOSE&&
  share.purpose===PURPOSE&&snapshotHash(share)===plan.shareActionAcceptanceHash&&
  snapshotHash(share.identity)===snapshotHash(identity)&&identity.sector==='BANK'&&identity.exchange==='HOSE'&&
  share.unit==='SHARES'&&/^[1-9]\d*$/.test(share.value)&&dateOnly(share.reportingDate)<=dateOnly(identity.cutoff)&&
  share.treasuryCoverage==='COVERAGE_INCOMPLETE','COMPANY_BANK_PLAN_SCOPE');
 const requiredCode=['src/infrastructure/source-admission/company-bank-incremental.ts','app/server/acb-bank-admission-v2.ts'];
 requireBinding(approval.code.length===requiredCode.length&&requiredCode.every(path=>
  approval.code.some(pin=>pin.path===path)), 'COMPANY_BANK_CODE_REQUIRED');
 for(const pin of approval.code) sourceBytes(root,pin);
 sourceBytes(root,share.anchor.source);
 sourceBytes(root,identity.universe.profile);
 const {market}=approval;

 async function assemble(client:Prisma.TransactionClient) {
  await assertNotRevoked(client,registration.sha256);
  await assertNotRevoked(client,plan.predecessor.datasetId);
  const [parent]=await client.$queryRawUnsafe<Row[]>('SELECT body,body_hash FROM current_financial_dataset WHERE id=?',plan.predecessor.datasetId);
  const predecessor=checkedBody<{manifest:{facts:{id:string;hash:string}[]}}>(parent);
  requireBinding(parent.body_hash===plan.predecessor.sqliteBodySha256,'COMPANY_BANK_PREDECESSOR_DRIFT');
  const [link]=await client.$queryRawUnsafe<{market_id:string;raw_hash:string}[]>(
   'SELECT market_id,raw_hash FROM market_boundary_ingest_link WHERE identity_key=? AND NOT EXISTS (SELECT 1 FROM market_boundary_ingest_revocation WHERE identity_key=?)',
   market.identityKey,market.identityKey);
  requireBinding(link?.market_id===market.id&&link.raw_hash===market.rawHash,'COMPANY_BANK_ACCEPTED_MARKET_LINK_REQUIRED');
  const [record]=await client.$queryRawUnsafe<Row[]>('SELECT body,body_hash FROM market_boundary_record WHERE id=?',market.id);
  requireBinding(record?.body_hash===market.hash,'COMPANY_BANK_MARKET_HASH');
  const sealed=readSealed(JSON.parse(record.body),'MARKET',snapshotHash);
  const [obs]=sealed.body.observations;
  requireBinding(sealed.id===market.id&&sealed.contentHash===market.hash&&sealed.body.observations.length===1&&
   obs.securityId===identity.securityId&&obs.ticker===identity.ticker&&obs.exchange===identity.exchange&&
   obs.tradingDate===identity.cutoff&&obs.field==='CLOSE'&&obs.adjustment==='RAW'&&obs.unit==='VND_PER_SHARE'&&
   obs.source.hash===market.rawHash&&obs.availableAt<=approval.recordedAt,'COMPANY_BANK_MARKET_SCOPE');
  requireBinding(plan.reuseFactsByExactIdAndHash.length>0&&new Set(plan.reuseFactsByExactIdAndHash.map(f=>f.id)).size===
   plan.reuseFactsByExactIdAndHash.length,'COMPANY_BANK_FACT_SET');
  for (const pin of plan.reuseFactsByExactIdAndHash) {
   await assertNotRevoked(client,pin.id);
   const [row]=await client.$queryRawUnsafe<Row[]>('SELECT body,body_hash FROM current_financial_fact WHERE id=?',pin.id);
   const fact=checkedBody<Omit<FactPin,'unit'|'raw'>&{evidence:{classification:string;securityId:string;unit:string}}>(row);
   requireBinding(row.body_hash===pin.hash&&fact.id===pin.id&&fact.itemId===pin.itemId&&
    fact.value===pin.value&&fact.scope===pin.scope&&snapshotHash(fact.period)===snapshotHash(pin.period)&&
    fact.evidence.classification==='FACT'&&fact.evidence.securityId===identity.securityId&&
    fact.evidence.unit===pin.unit&&dateOnly(fact.period.end)<=identity.cutoff,'COMPANY_BANK_FACT_SCOPE');
   requireBinding(predecessor.manifest.facts.some(f=>f.id===pin.id&&f.hash===pin.hash),
    'COMPANY_BANK_FACT_NOT_IN_PREDECESSOR');
   sourceBytes(root,pin.raw);
  }
  const manifest={contract:'company-bank-incremental-dataset-v1',identity,purpose:PURPOSE,
   knownAt:approval.recordedAt,admissionPayloadHash:digest,market,share:approval.share,
   facts:plan.reuseFactsByExactIdAndHash.map(({id,hash})=>({id,hash})),historicalPitGranted:false,grantsScoring:false};
  const datasetHash=snapshotHash(manifest);
  return {id:'company-bank-dataset:'+datasetHash,datasetHash,manifest};
 }

 return {
  async admit() {
   return db.$transaction(async tx=>{
    const binding=await assemble(tx);
    const body=canonicalJson(binding),bodyHash=sha(body);
    const admissionId='company-bank-admission:'+digest;
    for (const [table,id] of [['current_financial_admission',admissionId],['current_financial_dataset',binding.id]] as const) {
     const [existing]=await tx.$queryRawUnsafe<Row[]>(`SELECT body,body_hash FROM ${table} WHERE id=?`,id);
     if(existing) requireBinding(existing.body===body&&existing.body_hash===bodyHash,'COMPANY_BANK_IMMUTABLE_CONFLICT');
     else await tx.$executeRawUnsafe(`INSERT INTO ${table} VALUES(?,?,?,?,?,?,?)`,id,identity.ticker,
      identity.securityId,identity.cutoff,approval.recordedAt,body,bodyHash);
    }
    return binding;
   });
  },
  async consume(id:string) {
   await assertNotRevoked(db,id);
   const binding=await assemble(db);
   const [row]=await db.$queryRawUnsafe<Row[]>('SELECT body,body_hash FROM current_financial_dataset WHERE id=?',id);
   requireBinding(id===binding.id&&canonicalJson(checkedBody(row))===canonicalJson(binding),'COMPANY_BANK_DATASET_REPLAY');
   return binding;
  },
 };
}
