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
const {scoreEconomicQuality}=await load('src/domain/current-scoring/bq-eq-research.ts');
const dir='docs/fundamental-data-engine/tcb-fy2025-bq-eq/2026-12-03/';
const refs=[dir+'TCB_FY2025_EXECUTED_RESULT.json',dir+'TCB_FY2025_SOURCE_MANIFEST.json'];
const topic=(rationale)=>({required:refs,supporting:[],rationale});
const input={
 attempts:[
  {route:'A',status:'UNAVAILABLE',rationale:'Admitted common profit and book do not give a selected sustainable ROE and matching qualified Ke.'},
  {route:'B',status:'UNAVAILABLE',rationale:'BANK-equivalent common return is calculable, but recurring owner economics versus hurdle remains unestablished.'},
  {route:'C',status:'UNAVAILABLE',rationale:'Even before TCBS overlap risk, conservative ROE crosses the gross-yield CAPM and HSC comparator.'},
  {route:'D',status:'UNAVAILABLE',rationale:'Beta and periodic profit increase narrow uncertainty but do not establish a common-owner normalization and hurdle for a defensible band.'}],
 returns:{...topic('FY2025 earnings scenarios and capital basis retained'),measure:'COMBINED',hurdle:'COST_OF_EQUITY',
   comparable:true,leverageReviewed:true,relativeToHurdleEstablished:false},
 persistence:{...topic('Comparable reported parent book ROE retained across four fiscal years'),fiscalYears:[2022,2023,2024,2025],comparable:true},
 cost:{...topic('Bounded research sensitivity, with no selected point'),low:11.306,high:13.866,
    method:'CAPM variants with the same total Vietnam ERP',assumptions:'Beta 1.20, VND nominal auction proxy, January ERP.',
    sensitivity:'Retain unadjusted sovereign-yield result as downside control.',limitations:'A rating spread is not a measured local sovereign decomposition.'},
 margins:{...topic('FY2025 FX and securities gains and observed funding economics retained'),material:true,contradictionResolved:true},
 counter:topic('Consolidated TCBS overlap, hurdle and downside spread challenged'),proposed:null};
const result=scoreEconomicQuality(input,'BANK',p=>refs.includes(p)&&existsSync(resolve(p)));
if(result.points!==null||result.gaps.join(',')!=='RETURNS')throw Error('Unexpected WP1 result');
console.log(JSON.stringify({input,result,disposition:'RETAIN_NR'},null,2));
