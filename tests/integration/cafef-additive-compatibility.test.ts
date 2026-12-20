import {mkdirSync,mkdtempSync,readFileSync,rmSync,writeFileSync} from 'node:fs';
import {execFileSync} from 'node:child_process';
import {tmpdir} from 'node:os';
import {dirname,sep} from 'node:path';
import {beforeAll,afterAll} from 'vitest';
import {resolve} from 'node:path';
import {expect,it} from 'vitest';
import {availability,buildCafefCandidateFromBytes,bytesHash,type StandingProfile} from '@/infrastructure/market-boundary/cafef-standing';
import {buildCafefAdditiveCandidateFromBytes} from '@/infrastructure/market-boundary/cafef-standing-v2';

const repo=process.cwd();
const dir='docs/fundamental-data-engine/acb-formal-blocker-resolution/2026-11-30';
const profile:StandingProfile=JSON.parse(readFileSync(resolve(repo,dir,'ACB_CAFEF_STANDING_PROFILE.json'),'utf8'));
const original=JSON.parse(readFileSync(resolve(repo,dir,'ACB_CAFEF_COLLECTOR_CAPTURE.json'),'utf8'));
const date='2026-11-30';
let root:string;

// Only the historical collector and S4 implementation are read from Git.
// Keep the live profile verifier and all retained evidence checks intact.
beforeAll(()=>{
 root=mkdtempSync(resolve(tmpdir(),'cafef-pinned-replay-'));
 const historical=new Set(['skills/fetch-cafef-price-history/scripts/fetch.py',
  'skills/vn30-market-price-corporate-actions/scripts/runtime.mjs']);
 const auth=JSON.parse(readFileSync(resolve(repo,profile.authorization.path),'utf8'));
 for(const pin of [...profile.code,profile.membership,profile.membership.identitySource,
  profile.unitSource,profile.unitReceipt,...profile.calendarSources,profile.policyFile,profile.authorization,auth.source]){
  const target=resolve(root,pin.path);
  if(!target.startsWith(root+sep)) throw new Error('Invalid replay path');
  const bytes=historical.has(pin.path)
   ? execFileSync('git',['show','f8224bb28f19ea058d5b72f9f9872e565deaf66b:'+pin.path],{cwd:repo})
   : readFileSync(resolve(repo,pin.path));
  expect(bytesHash(bytes),pin.path).toBe(pin.sha256);
  mkdirSync(dirname(target),{recursive:true});
  writeFileSync(target,bytes);
 }
});
afterAll(()=>{if(root) rmSync(root,{recursive:true,force:true});});

function qualify(change?:(row:Record<string,unknown>, collection:typeof original)=>void, duplicate=false) {
 const capture=structuredClone(original);
 const item=capture.prices.find((entry:{date:string})=>entry.date===date);
 const request=capture.requests.find((entry:{sha256:string})=>entry.sha256===item.responseSha256);
 if(change||duplicate){
  const body=JSON.parse(request.rawResponse);
  change?.(item.raw,capture);
  body.Data.Data[0]=item.raw;
  request.rawResponse=JSON.stringify(body);
  if(duplicate) request.rawResponse=request.rawResponse.replace('"GiaDongCua":19.6','"GiaDongCua":19.6,"GiaDongCua":20');
  item.responseSha256=request.sha256=bytesHash(request.rawResponse);
 }
 const bytes=Buffer.from(JSON.stringify(capture));
 return buildCafefAdditiveCandidateFromBytes(root,profile,{ticker:'ACB',exchange:'HOSE',date,
  knownAt:availability(item.receivedAt),raw:{path:dir+'/ACB_CAFEF_COLLECTOR_CAPTURE.json',sha256:bytesHash(bytes)}},bytes);
}

it('replays the real November bytes and keeps the reference price out of scoring',()=>{
 const candidate=qualify();
 expect(qualify()).toEqual(candidate);
 expect(candidate.market.body.observations[0]).toMatchObject({value:'19600',field:'CLOSE',adjustment:'RAW'});
 const observation=candidate.market.body.observations[0];
 expect(observation.pointer).toBe('/prices/'+candidate.provenance.rowIndex+'/raw/GiaDongCua');
 expect(observation.source.hash).toBe(candidate.spec.raw.sha256);
 expect(candidate.provenance.responseSha256).toBe(original.prices[candidate.provenance.rowIndex].responseSha256);
 expect(qualify(row=>{row.GiaDieuChinh=900;}).market.body.observations[0].value).toBe('19600');
 expect(qualify(row=>{delete row.GiaThamChieu;}).market.body.observations[0].value).toBe('19600');
 expect(qualify(row=>{row.GiaThamChieu=900;row.FeedNotes={revision:'A'};}).market.body.observations[0].value).toBe('19600');
});
it('preserves the actual predecessor selected economics',()=>{
 const path='data/market-history/cafef/ACB.json';
 const bytes=readFileSync(resolve(repo,path));
 const spec={ticker:'ACB',exchange:'HOSE',date:'2026-10-30',knownAt:profile.knownAt,raw:{path,sha256:bytesHash(bytes)}};
 const before=buildCafefCandidateFromBytes(root,profile,spec,bytes);
 const after=buildCafefAdditiveCandidateFromBytes(root,profile,spec,bytes);
 expect(after.market.body.observations).toEqual(before.market.body.observations);
});
it.each([
 ['adjusted only',(row:Record<string,unknown>)=>{delete row.GiaDongCua;row.GiaDieuChinh=19.6;}],
 ['missing close',(row:Record<string,unknown>)=>{delete row.GiaDongCua;}],
 ['string close',(row:Record<string,unknown>)=>{row.GiaDongCua='19.6';}],
 ['zero close',(row:Record<string,unknown>)=>{row.GiaDongCua=0;}],
 ['bad ticker',(row:Record<string,unknown>)=>{row.Symbol='FPT';}],
 ['bad date',(row:Record<string,unknown>)=>{row.Ngay='31/11/2026';}],
 ['semantic conflict',(row:Record<string,unknown>)=>{row.RawCloseIsAdjusted=true;}],
 ['changed unit',(_row:Record<string,unknown>,capture:typeof original)=>{capture.units='VND_PER_SHARE';}],
] as const)('rejects %s',(_name,change)=>expect(()=>qualify(change)).toThrow());
it('rejects duplicate economic JSON keys before normalization',()=>expect(()=>qualify(undefined,true)).toThrow('DUPLICATE_JSON_KEY'));
