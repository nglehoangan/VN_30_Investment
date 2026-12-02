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

const [database]=process.argv.slice(2);
if(!database || process.argv.length!==3) throw Error('HISTORICAL_DATABASE_REQUIRED');
const {PrismaClient}=await load('src/infrastructure/db/generated/client.ts');
const {PrismaBetterSqlite3}=await import('@prisma/adapter-better-sqlite3');
const {acbPublications,ACB_PUBLICATION_ID}=await load('src/infrastructure/source-admission/acb-publication.ts');
const db=new PrismaClient({adapter:new PrismaBetterSqlite3({url:database,readonly:true,fileMustExist:true})});
try {
 const published=await acbPublications(db,process.cwd()).find(ACB_PUBLICATION_ID);
 if(!published) throw Error('HISTORICAL_PUBLICATION_NOT_FOUND');
 console.log(JSON.stringify(published));
} finally {await db.$disconnect();}
