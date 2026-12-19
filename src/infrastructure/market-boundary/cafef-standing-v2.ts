import policy from '@/domain/market-boundary/cafef-standing-policy-v1.json';
import type { Evidence, RawSource } from '@/domain/market-boundary/contracts';
import { normalizeCafefRawClose } from '@/domain/market-boundary/cafef-raw-close';
import { eodPolicy, isHoseSession } from '@/domain/market-boundary/hose-calendar';
import { seal, reference, requireBoundary, same } from '@/domain/market-boundary/validation';
import { instant, dateOnly } from '@/shared/time';
import { snapshotHash as hash } from '@/infrastructure/fundamentals/snapshot-hash';
import type { QualifiedMarketAdapter } from '@/infrastructure/market-boundary-authority';
import { exactJson } from './exact-json';
import {availability, bytesHash, checkProfile, retained, POLICY_HASH, type Candidate, type IngestSpec, type StandingProfile} from './cafef-standing';
import rules from '@/domain/market-boundary/additive-schema-compatibility-v1.json';
import {qualifyCafefAdditiveFields, qualifyCafefAdditiveRow} from './cafef-additive-compatibility';

function evidence(id:string,body:unknown,at:string):Evidence{return {id,hash:hash(body),knownAt:at,effectiveAt:at};}

const collectionFields=new Set(['schemaVersion','provider','symbol','exchange','units','prices','requests','conflicts']);
const responseFields=new Set(['Success','Message','Data']);
const responseDateFields=new Set(['ChgIndex','ClosePriceIndex','Data','DateIndex','Index','PctIndex','TotalCount','TradingReport']);

function rawSelection(rawText:string,spec:IngestSpec) {
 const collection=exactJson(rawText) as {schemaVersion:string;provider:string;symbol:string;exchange:string;units:unknown;prices:Record<string,unknown>[];requests:Record<string,unknown>[]};
 requireBoundary(collection.schemaVersion===policy.collectionSchemaVersion&&collection.provider==='CAFEF','SCHEMA_VERSION_MISMATCH');
 requireBoundary(collection.symbol===spec.ticker&&collection.exchange===spec.exchange&&spec.exchange===policy.exchange,'COLLECTION_IDENTITY');
 requireBoundary(collection.units===null||collection.units==='THOUSAND_VND_PER_SHARE','ORIGINAL_UNITS_CONTRADICT_STANDING_CONTRACT');
 requireBoundary(Array.isArray(collection.prices)&&Array.isArray(collection.requests),'COLLECTION_SCHEMA');
 qualifyCafefAdditiveFields(collection,collectionFields);
 const indexed=collection.prices.map((r,i)=>({r,i})).filter(({r})=>r.date===spec.date);requireBoundary(indexed.length===1,'MISSING_OR_DUPLICATE_PRICE_DATE');
 const {r,i}=indexed[0];const qi=collection.requests.findIndex(q=>q.sha256===r.responseSha256&&q.url===r.sourceUrl&&q.receivedAt===r.receivedAt);
 requireBoundary(qi>=0,'ORIGINAL_REQUEST_MISSING');const q=collection.requests[qi];
 requireBoundary(q.httpStatus==='200'&&typeof q.rawResponse==='string'&&bytesHash(q.rawResponse)===q.sha256,'RAW_RESPONSE_HASH_OR_STATUS');
 const url=new URL(String(q.url)),params=q.parameters as Record<string,string>;
 requireBoundary(url.origin===policy.apiOrigin&&url.pathname===policy.apiPath&&!url.username&&!url.password&&url.searchParams.getAll('Symbol').length===1&&url.searchParams.getAll('ExchangeType').length===1,'API_IDENTITY_MISMATCH');
 requireBoundary(params.Symbol===spec.ticker&&params.ExchangeType===spec.exchange&&url.searchParams.get('Symbol')===spec.ticker&&url.searchParams.get('ExchangeType')===spec.exchange,'REQUEST_TICKER_EXCHANGE');
 requireBoundary(Object.keys(params).sort().join('|')==='EndDate|ExchangeType|PageIndex|PageSize|StartDate|Symbol'&&Object.entries(params).every(([k,v])=>String(v)===url.searchParams.get(k))&&[...url.searchParams.keys()].length===6,'REQUEST_SCHEMA_MISMATCH');
 requireBoundary(/^[1-9]\d*$/.test(String(params.PageIndex))&&String(params.PageSize)==='30','REQUEST_PAGINATION_SCHEMA');
 const us=(v:string)=>{const parts=/^(\d{1,2})\/(\d{1,2})\/(\d{4})$/.exec(v);requireBoundary(parts,'REQUEST_DATE_FORMAT');return dateOnly(parts[3]+'-'+parts[1].padStart(2,'0')+'-'+parts[2].padStart(2,'0'));};
 const start=us(params.StartDate),end=us(params.EndDate);requireBoundary(start<=spec.date&&spec.date<=end&&Date.parse(end)-Date.parse(start)<=366*86400000,'REQUEST_DATE_SCOPE');
 const body=exactJson(q.rawResponse) as {Data:{Data:Record<string,unknown>[]}};requireBoundary(body&&body.Data&&Array.isArray(body.Data.Data),'PRICE_RESPONSE_SCHEMA');
 // The duplicate-aware parser protects lexical integrity. Native JSON checks required field types.
 const native=JSON.parse(q.rawResponse) as {Success?:unknown; Data:{Data:Record<string,unknown>[]} };
 requireBoundary(native.Success===true,'PRICE_RESPONSE_STATUS');
 const nativeRow=native.Data.Data.find(value=>value.Ngay===spec.date.slice(8)+'/'+spec.date.slice(5,7)+'/'+spec.date.slice(0,4));
 requireBoundary(nativeRow&&typeof nativeRow.Symbol==='string'&&typeof nativeRow.Ngay==='string'&&
  typeof nativeRow.GiaDongCua==='number'&&Number.isFinite(nativeRow.GiaDongCua),'RAW_REQUIRED_FIELD_TYPE');
 qualifyCafefAdditiveFields(body,responseFields);
 qualifyCafefAdditiveFields(body.Data,responseDateFields);
 const rows=body.Data.Data.filter(row=>row.Ngay===spec.date.slice(8)+'/'+spec.date.slice(5,7)+'/'+spec.date.slice(0,4));
 requireBoundary(rows.length===1&&rows[0].Symbol===spec.ticker,'RAW_TICKER_DATE');
 // The source pointer addresses the retained collector row; selected field must agree with original body.
 requireBoundary(policy.requiredRowFields.every(k=>Object.hasOwn(rows[0],k)),'MISSING_REQUIRED_RAW_CLOSE_FIELDS');
 qualifyCafefAdditiveRow(rows[0]);
 const display=r.raw as Record<string,unknown>;requireBoundary(display&&same(display,rows[0]),'COLLECTOR_ROW_RAW_MISMATCH');
 return {collection,q,qi,row:rows[0],index:i};
}
export function createCafefAdditiveAdapter(profile:StandingProfile,spec:IngestSpec):QualifiedMarketAdapter {
 const identities=profile.membership.members.map(m=>({...m,from:profile.membership.from,to:nextDate(profile.membership.through),knownAt:profile.membership.knownAt}));
 return {sourceId:policy.sourceId,schemaVersion:policy.schemaVersion,normalizerVersion:policy.normalizerVersion,identityVersion:hash(profile.membership),semanticsVersion:policy.normalizerVersion,identities,field:'CLOSE',adjustment:'RAW',
 normalize:(bytes,source)=>{
  dateOnly(spec.date);instant(spec.knownAt);
  requireBoundary(source.sourceId===policy.sourceId&&source.schemaVersion===policy.schemaVersion&&source.rawPath===spec.raw.path&&source.hash===bytesHash(bytes),'RAW_SOURCE_SCOPE');
  const matches=identities.filter(m=>m.ticker===spec.ticker&&m.exchange===spec.exchange&&m.from<=spec.date&&spec.date<m.to);requireBoundary(matches.length===1,'VN30_MEMBERSHIP_OUTSIDE_VERIFIED_INTERVAL');
  requireBoundary(isHoseSession(spec.date,profile.calendar),'NON_TRADING_DATE');
  const selected=rawSelection(new TextDecoder('utf-8',{fatal:true}).decode(bytes),spec),available=availability(String(selected.q.receivedAt));
  requireBoundary(available<=spec.knownAt&&source.retrievedAt===available,'LATER_KNOWLEDGE_NOT_AVAILABLE');
  const units=evidence('cafef-history-unit-declaration',profile.unitSource,profile.knownAt);
  const actions=evidence('cafef-raw-only-no-action-adjustment',policy,profile.knownAt);
  return [normalizeCafefRawClose(selected.row,source,{securityId:matches[0].securityId,ticker:spec.ticker,exchange:spec.exchange,tradingDate:spec.date,observedAt:spec.date+'T08:00:00.000Z',session:'HOSE_DAILY_COMPLETED',sourceUnit:policy.sourceUnit as 'THOUSAND_VND_PER_SHARE',unitEvidence:units,corporateActionPolicy:actions,rowPointer:'/prices/'+selected.index+'/raw'})];
 }};
}
function nextDate(date:string){return new Date(Date.parse(date+'T00:00:00.000Z')+86400000).toISOString().slice(0,10);}
export function buildCafefAdditiveCandidateFromBytes(root:string,profile:StandingProfile,spec:IngestSpec,bytes:Uint8Array):Candidate {
 const materialHash=hash({predecessor:checkProfile(root,profile),compatibility:rules});instant(spec.knownAt);dateOnly(spec.date);requireBoundary(profile.knownAt<=spec.knownAt,'MATERIAL_KNOWLEDGE');
 requireBoundary(bytesHash(bytes)===spec.raw.sha256,'RAW_HASH_MISMATCH');requireBoundary(bytes.length<=4_000_000,'RAW_SIZE_LIMIT');const rawText=new TextDecoder('utf-8',{fatal:true}).decode(bytes);
 const selected=rawSelection(rawText,spec),available=availability(String(selected.q.receivedAt));
 const request=evidence('cafef-request:'+hash(selected.q),selected.q,spec.knownAt);
 const source:RawSource={id:'cafef-raw:'+spec.raw.sha256,hash:spec.raw.sha256,sourceId:policy.sourceId,request,rawPath:spec.raw.path,retrievedAt:available,providerAt:null,schemaVersion:policy.schemaVersion,origin:'REAL_SOURCE'};
 const adapter=createCafefAdditiveAdapter(profile,spec),rows=adapter.normalize(bytes,source),at=spec.knownAt;
 const body=eodPolicy(spec.date,profile.calendar,evidence('cafef-hose-session:'+spec.date,{},at));
 const {id:_id,hash:_hash,...policyBody}=body;const sessionPolicy={...body,hash:hash(policyBody)};void _id;void _hash;
 const calendar=profile.calendar.evidence,sourceContract=evidence(policy.version,{policy:POLICY_HASH,authorization:profile.authorization,materialHash},at);
 const capability=seal('CAPABILITY','cafef-cap:'+hash({materialHash,date:spec.date,raw:spec.raw,request,at}),at,at,{sourceContract,sourceId:policy.sourceId,sourceSchema:policy.schemaVersion,normalizerVersion:policy.normalizerVersion,identityVersion:adapter.identityVersion,semanticsVersion:adapter.semanticsVersion,corporateActionPolicy:rows[0].corporateActions,freshnessPolicy:{id:sessionPolicy.id,hash:sessionPolicy.hash,knownAt:at,effectiveAt:at},calendar,rawSamples:[source],normalizedSampleHash:hash(rows),negativeValidation:evidence('cafef-negative-cases:'+materialHash,materialHash,at),missingBehavior:'BLOCK',duplicateBehavior:'BLOCK_CONFLICT'},hash);
 const universe=evidence('vn30-membership:'+hash(profile.membership),profile.membership,at);
 const market=seal('MARKET','cafef-market:'+hash({capability:reference(capability),rows}),at,at,{capability:reference(capability),universe,requestedAsOf:spec.date+'T08:00:00.000Z',purpose:'VALUATION',acceptedTradingDate:spec.date,session:'HOSE_DAILY_COMPLETED',observations:rows,sources:[source],normalizationVersion:policy.normalizerVersion,freshnessPolicy:capability.body.freshnessPolicy,calendar},hash);
 return {spec,profile,materialHash,rawText,capability,market,policy:sessionPolicy,provenance:{provider:policy.sourceId,sourceSchemaVersion:policy.schemaVersion,adapterVersion:rules.cafef.adapterVersion,normalizerVersion:policy.normalizerVersion,knownAt:at,originalReceivedAt:String(selected.q.receivedAt),canonicalAvailability:available,canonicalization:'CEIL_TO_MILLISECOND_FOR_DOMAIN_CONTRACT_ORIGINAL_TEXT_PRESERVED',originalUnits:selected.collection.units,unitSource:profile.unitSource,unitReceipt:profile.unitReceipt,responseSha256:String(selected.q.sha256),sourceUrl:String(selected.q.url),providerTimestamp:null,observationTimeConvention:policy.observationTimeConvention,policyVersion:policy.version,materialHash,requestIndex:selected.qi,rowIndex:selected.index}};
}
export function buildCafefAdditiveCandidate(root:string,profile:StandingProfile,spec:IngestSpec):Candidate {return buildCafefAdditiveCandidateFromBytes(root,profile,spec,retained(root,spec.raw));}
