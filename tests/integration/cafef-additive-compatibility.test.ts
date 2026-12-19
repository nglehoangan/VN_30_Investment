import {readFileSync} from 'node:fs';
import {resolve} from 'node:path';
import {expect,it} from 'vitest';
import {availability,buildCafefCandidate,bytesHash,type StandingProfile} from '@/infrastructure/market-boundary/cafef-standing';
import {buildCafefAdditiveCandidateFromBytes} from '@/infrastructure/market-boundary/cafef-standing-v2';

const root=process.cwd();
const dir='docs/fundamental-data-engine/acb-formal-blocker-resolution/2026-11-30';
const profile:StandingProfile=JSON.parse(readFileSync(resolve(root,dir,'ACB_CAFEF_STANDING_PROFILE.json'),'utf8'));
const original=JSON.parse(readFileSync(resolve(root,dir,'ACB_CAFEF_COLLECTOR_CAPTURE.json'),'utf8'));
const date='2026-11-30';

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
 expect(candidate.market.body.observations[0].pointer).toMatch(/GiaDongCua$/);
 expect(qualify(row=>{delete row.GiaThamChieu;}).market.body.observations[0].value).toBe('19600');
 expect(qualify(row=>{row.GiaThamChieu=900;row.FeedNotes={revision:'A'};}).market.body.observations[0].value).toBe('19600');
});
it('preserves the actual predecessor selected economics',()=>{
 const path='data/market-history/cafef/ACB.json';
 const bytes=readFileSync(resolve(root,path));
 const spec={ticker:'ACB',exchange:'HOSE',date:'2026-10-30',knownAt:profile.knownAt,raw:{path,sha256:bytesHash(bytes)}};
 const before=buildCafefCandidate(root,profile,spec);
 const after=buildCafefAdditiveCandidateFromBytes(root,profile,spec,bytes);
 expect(after.market.body.observations).toEqual(before.market.body.observations);
});
it.each([
 ['missing close',(row:Record<string,unknown>)=>{delete row.GiaDongCua;}],
 ['string close',(row:Record<string,unknown>)=>{row.GiaDongCua='19.6';}],
 ['zero close',(row:Record<string,unknown>)=>{row.GiaDongCua=0;}],
 ['bad ticker',(row:Record<string,unknown>)=>{row.Symbol='FPT';}],
 ['bad date',(row:Record<string,unknown>)=>{row.Ngay='31/11/2026';}],
 ['semantic conflict',(row:Record<string,unknown>)=>{row.RawCloseIsAdjusted=true;}],
 ['changed unit',(_row:Record<string,unknown>,capture:typeof original)=>{capture.units='VND_PER_SHARE';}],
] as const)('rejects %s',(_name,change)=>expect(()=>qualify(change)).toThrow());
it('rejects duplicate economic JSON keys before normalization',()=>expect(()=>qualify(undefined,true)).toThrow('DUPLICATE_JSON_KEY'));
