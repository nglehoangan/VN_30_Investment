// Operator entrypoint for the one pinned CaféF observation. Default is preflight.
import assert from 'node:assert/strict';
import {createHash} from 'node:crypto';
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
const dir='docs/fundamental-data-engine/acb-formal-blocker-resolution/2026-11-30';
const raw={path:dir+'/ACB_CAFEF_COLLECTOR_CAPTURE.json',sha256:'e7ec5cffb189bbba0bb537fcc9f7e1f4d3646667c62c7becd8a59067aabf46a2'};
const profilePin={path:dir+'/ACB_CAFEF_STANDING_PROFILE.json',sha256:'f5918fc636edb5dea221fb3fd09795b9667026e28d960161b1e6e1f0e833b57f'};
const registry={path:'docs/fundamental-data-engine/standing-authority-version/2026-11-12/VERSIONED_SOURCE_REGISTRY.json',sha256:'8846af07ce6ffc13bc016ada5da635e8f964d8f7a6d1c9b8097c448f26336fea'};
const {availability,assertStandingTrust,buildCafefCandidate,retained,cafefIngestIdentity}=await load('src/infrastructure/market-boundary/cafef-standing.ts');
const {VersionStandingAuthority}=await load('src/infrastructure/source-admission/versioned-authority.ts');
const modes=process.argv.slice(2);
if(modes[0]==='--admit-bank') {
 assert.equal(modes.length,1);
 const root=process.cwd();
 const path='docs/fundamental-data-engine/acb-final-admission-infrastructure/2026-11-30/ACB_BANK_REGISTERED_OWNER_DECISION.json';
 assert(existsSync(resolve(root,path)),'COMPANY_BANK_EXACT_ADMISSION_REQUIRED');
 const registration={path,sha256:createHash('sha256').update(readFileSync(resolve(root,path))).digest('hex')};
 const {PrismaClient}=await load('src/infrastructure/db/generated/client.ts');
 const {PrismaBetterSqlite3}=await import('@prisma/adapter-better-sqlite3');
 const {companyBankIncremental}=await load('src/infrastructure/source-admission/company-bank-incremental.ts');
 const db=new PrismaClient({adapter:new PrismaBetterSqlite3({url:resolve(root,'data/vn30.sqlite'),fileMustExist:true})});
 try {
  const consumer=companyBankIncremental(db,root,registration);
  const dataset=await consumer.admit();
  assert.deepEqual(await consumer.consume(dataset.id),dataset);
  console.log(JSON.stringify({status:'ADMITTED_AND_READ_BACK',...dataset},null,2));
 } finally {await db.$disconnect();}
 process.exit(0);
}
if (['--qualify-v2','--admit-v2'].includes(modes[0])) {
 assert.equal(modes.length,1);
 const {buildCafefAdditiveCandidate}=await load('src/infrastructure/market-boundary/cafef-standing-v2.ts');
 const root=process.cwd();
 const profile=JSON.parse(retained(root,profilePin));
 const capture=JSON.parse(retained(root,raw));
 const row=capture.prices.find(price=>price.date==='2026-11-30');
 const candidate=buildCafefAdditiveCandidate(root,profile,{raw,ticker:'ACB',exchange:'HOSE',
  date:row.date,knownAt:availability(row.receivedAt)});
 const replay=buildCafefAdditiveCandidate(root,profile,candidate.spec);
 assert.deepEqual(replay,candidate);
 const [observation]=candidate.market.body.observations;
 assert.equal(observation.value,'19600');
 assert.equal(observation.securityId,'658fafbe-65b3-4176-999f-d4d32e1bd838');
 if(modes[0]==='--admit-v2') {
  const base='docs/fundamental-data-engine/acb-final-admission-infrastructure/2026-11-30';
  const registrationPath=base+'/CAFEF_V2_REGISTERED_OWNER_DECISION.json';
  assert(existsSync(resolve(root,registrationPath)),'CAFEF_V2_EXACT_VERSION_AUTHORITY_REQUIRED');
  const authorityPin={path:registrationPath,sha256:createHash('sha256').update(readFileSync(resolve(root,registrationPath))).digest('hex')};
  const {payload}=JSON.parse(readFileSync(resolve(root,base,'CAFEF_ADDITIVE_V2_AUTHORITY_PROPOSAL.json'),'utf8'));
  assert.deepEqual(payload.predecessorRegistry,registry);
  const authority=new VersionStandingAuthority(root,()=>registry,{
   catalogs:{cafef:[raw],apiReceipts:[],pdfReceipts:[],pdfExtractions:[],financialSemantics:[]},
   marketReferences:{membership:profile.membership,identities:profile.membership.identitySource,
    unitSource:profile.unitSource,unitReceipt:profile.unitReceipt,calendarSources:profile.calendarSources},
  });
  const verifyCapture=()=>assert.equal(authority.classifyEvidence({bytes:Buffer.from(candidate.rawText),
   url:candidate.provenance.sourceUrl,claimedHash:raw.sha256,domain:'F1',knownAt:candidate.spec.knownAt}).classification,
   'APPROVED_STANDING_SOURCE');
  const {PrismaClient}=await load('src/infrastructure/db/generated/client.ts');
  const {PrismaBetterSqlite3}=await import('@prisma/adapter-better-sqlite3');
  const {PrismaBoundaryStore}=await load('src/infrastructure/repositories/market-boundary.ts');
  const {admitCafefAdditiveObservation}=await load('src/infrastructure/market-boundary/cafef-standing-v2-admission.ts');
  const db=new PrismaClient({adapter:new PrismaBetterSqlite3({url:resolve(root,'data/vn30.sqlite'),fileMustExist:true})});
  try {
   const admitted=await admitCafefAdditiveObservation(root,new PrismaBoundaryStore(db),candidate,payload,authorityPin,verifyCapture);
   console.log(JSON.stringify({status:'ADMITTED_STANDING_RAW_CLOSE',...admitted},null,2));
  } finally {await db.$disconnect();}
  process.exit(0);
 }
 console.log(JSON.stringify({status:'QUALIFIED_PENDING_EXACT_VERSION_AUTHORITY',marketId:candidate.market.id,
  marketHash:candidate.market.contentHash,market:observation,provenance:candidate.provenance,
  raw,profile:profilePin,historicalPITQualified:false,admitted:false},null,2));
 process.exit(0);
}
assert(modes.length===0||modes.length===1&&modes[0]==='--admit');
const root=process.cwd(),date='2026-11-30',ticker='ACB',exchange='HOSE';
const profile=JSON.parse(retained(root,profilePin));
const capture=JSON.parse(retained(root,raw));
const row=capture.prices.find(price=>price.date===date);
const request=capture.requests.find(q=>q.sha256===row.responseSha256&&q.receivedAt===row.receivedAt&&q.url===row.sourceUrl);
const knownAt=availability(request.receivedAt);
assert(knownAt<=new Date().toISOString());
const authority=new VersionStandingAuthority(root,()=>registry,{
 catalogs:{cafef:[raw],apiReceipts:[],pdfReceipts:[],pdfExtractions:[],financialSemantics:[]},
 marketReferences:{membership:{path:profile.membership.path,sha256:profile.membership.sha256},
  identities:profile.membership.identitySource,unitSource:profile.unitSource,unitReceipt:profile.unitReceipt,calendarSources:profile.calendarSources},
});
const trust=authority.marketTrust(),candidate=buildCafefCandidate(root,profile,{raw,ticker,exchange,date,knownAt});
assertStandingTrust(root,candidate,trust);
const [obs]=candidate.market.body.observations;
assert.equal(obs.value,'19600');
assert.equal(obs.securityId,'658fafbe-65b3-4176-999f-d4d32e1bd838');
const {rawResponse,...transport}=request;
assert.equal(createHash('sha256').update(rawResponse).digest('hex'),request.sha256);
const receipt={ticker,exchange,date,request:{method:'GET',...transport},
 market:{id:candidate.market.id,hash:candidate.market.contentHash,field:'GiaDongCua',unit:obs.unit,value:obs.value},
 raw,profile:profilePin,standingAuthority:trust.standingAuthority(),historicalPITQualified:false};
if(!modes.length){
 console.log(JSON.stringify({...receipt,status:'VALIDATED_STANDING_PREFLIGHT'},null,2));
} else {
 const {PrismaClient}=await load('src/infrastructure/db/generated/client.ts');
 const {PrismaBetterSqlite3}=await import('@prisma/adapter-better-sqlite3');
 const {PrismaBoundaryStore}=await load('src/infrastructure/repositories/market-boundary.ts');
 const {ingestCafef}=await load('app/server/cafef-standing-services.ts');
 const db=new PrismaClient({adapter:new PrismaBetterSqlite3({url:resolve(root,'data/vn30.sqlite'),fileMustExist:true})});
 try{
  const store=new PrismaBoundaryStore(db);
  const result=await ingestCafef(root,store,'acb-november-raw-close-'+request.sha256,[candidate],trust);
  const link=await store.marketIngestBinding(cafefIngestIdentity(candidate));
  assert(link&&!link.revoked&&link.marketId===candidate.market.id&&link.rawHash===raw.sha256);
  console.log(JSON.stringify({...receipt,status:'ADMITTED_STANDING_RAW_CLOSE',result,link},null,2));
 } finally {await db.$disconnect();}
}
