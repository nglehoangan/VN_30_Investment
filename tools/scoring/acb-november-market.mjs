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
