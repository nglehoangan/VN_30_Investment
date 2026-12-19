// Operator for the exact owner-approved TCB CaféF v2 observation. Default is preflight.
import assert from 'node:assert/strict';
import {registerHooks} from 'node:module';
import {existsSync,readFileSync,statSync} from 'node:fs';
import {resolve} from 'node:path';
import {fileURLToPath,pathToFileURL} from 'node:url';
registerHooks({
 resolve(specifier,context,next){
  if(specifier==='server-only')return next(pathToFileURL(resolve('node_modules/next/dist/compiled/server-only/empty.js')).href,context);
  const url=specifier.startsWith('@/')?pathToFileURL(resolve('src',specifier.slice(2))):
   specifier.startsWith('.')&&context.parentURL?new URL(specifier,context.parentURL):null;
  if(url?.protocol==='file:'){
   if(specifier.startsWith('@/') && existsSync(fileURLToPath(url)) && statSync(fileURLToPath(url)).isFile())return next(url.href,context);
   for(const suffix of ['.ts','/index.ts'])if(existsSync(fileURLToPath(url)+suffix))return next(url.href+suffix,context);
  }
  return next(specifier,context);
 },
 load(url,context,next){
  if(url.startsWith(pathToFileURL(resolve('src')+'/').href)&&url.endsWith('.json')&&
    !context.importAttributes?.type){
   return {format:'module',source:'export default '+readFileSync(new URL(url),'utf8'),shortCircuit:true};
  }
  return next(url,context);
 },
});
const load=p=>import(pathToFileURL(resolve(p)));
const root=process.cwd();
const directory='outputs/vn30-rollout/acceptance/tcb-2026-11-30/trusted-host-admission';
const bindingHash='b338057a9cb3d4716d2bdecfa5ac91fa90046f192cd9da4f1df070d6f0a3a964';
const ownerPin={
 path:directory+'/TCB_CAFEF_V2_HOST_OWNER_APPROVAL.txt',
 sha256:'96710e9fddad7a46cf0139c92df122c32f1185655283e3bc28f3b8cbd97de505',
};
const [mode,...extra]=process.argv.slice(2);
assert(extra.length===0&&[undefined,'--admit-v2','--readback'].includes(mode));

const {snapshotHash}=await load('src/infrastructure/fundamentals/snapshot-hash.ts');
const {availability,retained}=await load('src/infrastructure/market-boundary/cafef-standing.ts');
const {buildCafefAdditiveCandidate}=await load('src/infrastructure/market-boundary/cafef-standing-v2.ts');
const {VersionStandingAuthority}=await load('src/infrastructure/source-admission/versioned-authority.ts');
const binding=JSON.parse(readFileSync(resolve(root,directory,'TCB_CAFEF_V2_HOST_BINDING.json'),'utf8'));
assert.equal(snapshotHash(binding),bindingHash);
assert(retained(root,ownerPin).toString().includes('trusted-host binding `'+bindingHash+'`'));
retained(root,binding.existingOperator);
const {registration,payloadHash}=binding.versionAuthority;
const proposalPath=resolve(root,registration.path,'../CAFEF_ADDITIVE_V2_AUTHORITY_PROPOSAL.json');
const {payload}=JSON.parse(readFileSync(proposalPath,'utf8'));
const decision=JSON.parse(retained(root,registration));
assert.equal(snapshotHash(payload),payloadHash);
assert.equal(decision.payloadHash,payloadHash);
assert.equal(decision.status,'APPROVED');
assert.equal(decision.scope,binding.versionAuthority.scope);
assert.equal(payload.grantsHistoricalPIT,false);
for(const pin of [...payload.code,payload.predecessorRegistry,decision.ownerSource]) retained(root,pin);

const {source:raw,ticker,exchange,session:date,knownAt,market}=binding;
const profile=JSON.parse(retained(root,binding.profile));
const capture=JSON.parse(retained(root,raw));
const row=capture.prices.find(price=>price.date===date);
assert.equal(row.receivedAt,binding.originalReceivedAt);
assert.equal(availability(row.receivedAt),knownAt);
const candidate=buildCafefAdditiveCandidate(root,profile,{raw,ticker,exchange,date,knownAt});
const [observation]=candidate.market.body.observations;
assert.equal(candidate.market.body.observations.length,1);
assert.deepEqual(
 [observation.ticker,observation.exchange,observation.tradingDate,observation.securityId,observation.value,
  observation.unit,observation.adjustment,observation.field,observation.availableAt],
 [ticker,exchange,date,binding.securityId,binding.value,binding.unit,'RAW','CLOSE',knownAt],
);
assert.equal(candidate.provenance.originalReceivedAt,binding.originalReceivedAt);
assert.deepEqual({
 id:candidate.market.id,hash:candidate.market.contentHash,rawHash:raw.sha256,
 identityKey:snapshotHash({version:payloadHash,ticker,exchange,date,field:'CLOSE',adjustment:'RAW'}),
},market);
const authority=new VersionStandingAuthority(root,()=>payload.predecessorRegistry,{
 catalogs:{cafef:[raw],apiReceipts:[],pdfReceipts:[],pdfExtractions:[],financialSemantics:[]},
 marketReferences:{membership:profile.membership,identities:profile.membership.identitySource,
  unitSource:profile.unitSource,unitReceipt:profile.unitReceipt,calendarSources:profile.calendarSources},
});
const verifyCapture=()=>assert.equal(authority.classifyEvidence({bytes:Buffer.from(candidate.rawText),
 url:candidate.provenance.sourceUrl,claimedHash:raw.sha256,domain:'F1',knownAt}).classification,
 'APPROVED_STANDING_SOURCE');
verifyCapture();
const receipt={bindingHash,ownerPin,market,payloadHash,observation,originalReceivedAt:row.receivedAt,historicalPIT:false};
if(!mode){
 console.log(JSON.stringify({status:'QUALIFIED_EXACT_HOST_BINDING',...receipt},null,2));
 process.exit(0);
}

const {PrismaClient}=await load('src/infrastructure/db/generated/client.ts');
const {PrismaBetterSqlite3}=await import('@prisma/adapter-better-sqlite3');
const {PrismaBoundaryStore}=await load('src/infrastructure/repositories/market-boundary.ts');
const {admitCafefAdditiveObservation}=await load('src/infrastructure/market-boundary/cafef-standing-v2-admission.ts');
const db=new PrismaClient({adapter:new PrismaBetterSqlite3({url:resolve(root,'data/vn30.sqlite'),fileMustExist:true})});
try {
 const store=new PrismaBoundaryStore(db);
 const admission=mode==='--admit-v2'
  ? await admitCafefAdditiveObservation(root,store,candidate,payload,registration,verifyCapture)
  : undefined;
 const link=await store.marketIngestBinding(market.identityKey);
 assert.deepEqual(link,{marketId:market.id,rawHash:market.rawHash,revoked:false});
 const record=await store.find({id:market.id,hash:market.hash},'MARKET');
 assert.deepEqual(record,candidate.market);
 const [stored]=await db.$queryRaw`SELECT provenance FROM market_boundary_ingest_link WHERE identity_key=${market.identityKey}`;
 assert.deepEqual(JSON.parse(stored.provenance),{...candidate.provenance,versionPayloadHash:payloadHash,registration,historicalPIT:false});
 console.log(JSON.stringify({status:'ACTIVE_STANDING_RAW_CLOSE_LINK',...receipt,admission,link},null,2));
} finally {await db.$disconnect();}
