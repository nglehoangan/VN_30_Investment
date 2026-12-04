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
  {route:'A',status:'UNAVAILABLE',rationale:'Direct reported ROE is available; the representative economic comparison uses normalized BANK common-owner ROE.'},
  {route:'B',status:'SUPPORTED',rationale:'Comparable normalized consolidated common-owner ROE exceeds the documented rating-adjusted nominal VND equity hurdle in both selected cases.'}],
 returns:{...topic('FY2025 normalized common-owner ROE 15.1049% central and 13.7135% conservative versus estimated Ke 11.164538%'),measure:'ROE_ROTE',hurdle:'COST_OF_EQUITY',
   comparable:true,leverageReviewed:true,relativeToHurdleEstablished:true},
 persistence:{...topic('Comparable reported parent book ROE retained across four fiscal years'),fiscalYears:[2022,2023,2024,2025],comparable:true},
 cost:{...topic('Documented rating-adjusted nominal VND CAPM estimate'),low:11.164538,high:11.164538,
    method:'Nominal VND sovereign auction proxy less rating-derived default proxy plus beta times total Vietnam ERP',
    assumptions:'4.11% nominal VND proxy, 2.56 percentage point default-risk proxy, reconstructed December 36-month beta 1.1826, total Vietnam ERP 8.13%.',
    sensitivity:'Gross-yield CAPM at the same beta is 13.724538%; MBS and HSC values are alternative model checks.',
    limitations:'Rating spread is a proxy, and the VN-Index benchmark is a price index. The gross-yield scenario retains sovereign compensation.'},
 margins:{...topic('FY2025 FX and securities gains and observed funding economics retained'),material:true,contradictionResolved:true},
 counter:topic('Credit and income normalization, historical ROE variation, sovereign proxy and separate TCBS overlap sensitivity constrain the band.'),
 proposed:{band:'Average economics',points:3,strongerEvidence:'',exceptionalJustification:'',durableSuperior:false}};
const result=scoreEconomicQuality(input,'BANK',p=>refs.includes(p)&&existsSync(resolve(p)));
if(result.points!==3||result.route!=='B'||result.gaps.length)throw Error('Unexpected WP1 result');
console.log(JSON.stringify({input,result,disposition:'NUMERIC_BAND_SUPPORTED'},null,2));
