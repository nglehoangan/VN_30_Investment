import { BoundaryLifecycle } from '@/application/market-boundary/lifecycle';
import { requireBoundary, same } from '@/domain/market-boundary/validation';
import { RetainedMarketAuthority } from '@/infrastructure/market-boundary-authority';
import type { PrismaBoundaryStore } from '@/infrastructure/repositories/market-boundary';
import { systemClock } from '@/infrastructure/runtime';
import { snapshotHash } from '@/infrastructure/fundamentals/snapshot-hash';
import { sourceBytes, type SourcePin } from '@/infrastructure/source-admission/registry';
import { instant } from '@/shared/time';
import type { Candidate } from './cafef-standing';
import { buildCafefAdditiveCandidateFromBytes, createCafefAdditiveAdapter } from './cafef-standing-v2';

export const CAFEF_V2_SCOPE = 'CAFEF_RAW_CLOSE_VALUATION_ADDITIVE_SCHEMA_V2';

type VersionPayload = {
 predecessorRegistry: SourcePin;
 code: SourcePin[];
 purpose: typeof CAFEF_V2_SCOPE;
 grantsHistoricalPIT: false;
};
type OwnerDecision = {status:string; scope:string; payloadHash:string; recordedAt:string; ownerSource:SourcePin};

/** Compose only with the host's exact registered owner decision and trusted capture catalog. */
export async function admitCafefAdditiveObservation(
 root:string, store:PrismaBoundaryStore, candidate:Candidate, payload:VersionPayload,
 registration:SourcePin, verifyCapture:()=>void,
) {
 const decision:OwnerDecision=JSON.parse(sourceBytes(root,registration).toString());
 const payloadHash=snapshotHash(payload);
 requireBoundary(payload.purpose===CAFEF_V2_SCOPE&&payload.grantsHistoricalPIT===false&&
  decision.status==='APPROVED'&&decision.scope===payload.purpose&&decision.payloadHash===payloadHash&&
  instant(decision.recordedAt)<=systemClock.now(),'CAFEF_V2_EXACT_VERSION_AUTHORITY_REQUIRED');
 requireBoundary(sourceBytes(root,decision.ownerSource).toString().split(/\r?\n/).includes(
  `Approve exact CaféF additive schema version ${payloadHash} for ${CAFEF_V2_SCOPE}`),
  'CAFEF_V2_OWNER_SOURCE_REQUIRED');
 sourceBytes(root,payload.predecessorRegistry);
 const files = payload.code.map(pin=>pin.path);
 requireBoundary(new Set(files).size===files.length&&[
  'src/domain/market-boundary/additive-schema-compatibility-v1.json',
  'src/infrastructure/market-boundary/cafef-additive-compatibility.ts',
  'src/infrastructure/market-boundary/cafef-standing-v2.ts',
  'src/infrastructure/market-boundary/cafef-standing-v2-admission.ts',
 ].every(path=>files.includes(path)), 'CAFEF_V2_CODE_SCOPE');
 for(const pin of payload.code) sourceBytes(root,pin);
 verifyCapture();

 const {spec,capability,market,provenance}=candidate;
 requireBoundary(spec.knownAt<=systemClock.now(),'FUTURE_INGESTION_KNOWLEDGE');
 const identityKey=snapshotHash({version:payloadHash,ticker:spec.ticker,exchange:spec.exchange,
  date:spec.date,field:'CLOSE',adjustment:'RAW'});
 const raw={hash:spec.raw.sha256,provider:'CAFEF_PRICE_HISTORY',path:spec.raw.path,text:candidate.rawText};
 const result=await store.commitMarketIngest('cafef-v2:'+market.id,raw,[{identityKey,capability,market,
  provenance:{...provenance,versionPayloadHash:payloadHash,registration,historicalPIT:false}}],async(db,reader)=>{
  const bytes=await reader(market.body.sources[0]);
  requireBoundary(same(buildCafefAdditiveCandidateFromBytes(root,candidate.profile,spec,bytes),candidate),
   'CANDIDATE_REPLAY_MISMATCH');
  const b=capability.body;
  const authority=new RetainedMarketAuthority(root,{policies:[candidate.policy],
   approvals:[b.sourceContract,b.corporateActionPolicy,b.freshnessPolicy,b.calendar,b.negativeValidation,
    ...b.rawSamples.map(source=>source.request),market.body.universe],
   adapters:[createCafefAdditiveAdapter(candidate.profile,spec)],retainedRawReader:reader,
   marketCurrent:async()=>{throw Error('CAFEF_NOT_LIVE_PRODUCTION_ACTIVATED');},
   initializationCurrent:async()=>{throw Error('F2_INITIALIZATION_AUTHORITY_NOT_GRANTED');},
   portfolioCurrent:async()=>{throw Error('PORTFOLIO_AUTHORITY_NOT_GRANTED');},
   prerequisite:async()=>{throw Error('ANALYSIS_PREREQUISITE_NOT_GRANTED');},
   currentDependencies:async()=>{throw Error('PRODUCTION_DEPENDENCY_AUTHORITY_NOT_GRANTED');}});
  const lifecycle=new BoundaryLifecycle(db,authority,systemClock);
  await lifecycle.qualifyCapability(capability);
  await lifecycle.acceptMarket(market);
 });
 const link=await store.marketIngestBinding(identityKey);
 requireBoundary(link&&!link.revoked&&link.marketId===market.id&&link.rawHash===raw.hash,
  'CAFEF_V2_ACCEPTED_LINK_REQUIRED');
 return {result,link,payloadHash,historicalPIT:false};
}
