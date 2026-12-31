import {createHash} from 'node:crypto';
import type {PrismaClient} from '@/infrastructure/db/generated/client';
import type {Scorecard} from '@/domain/scoring/scorecard';

export interface IncrementalCacheContext {
  readonly key:string;
  readonly ticker:string;
  readonly securityId:string;
  readonly economicCutoff:string;
  readonly knowledgeTime:string;
  readonly metricVariant:string;
  readonly reportingScope:string;
  readonly formulaVersion:string;
  readonly dependencyIdentity:string;
  readonly supersedesCacheKey:string|null;
}

type CacheRow={
  key:string;ticker:string;security_id:string;economic_cutoff:string;knowledge_time:string;
  metric_variant:string;reporting_scope:string;formula_version:string;dependency_identity:string;
  supersedes_cache_key:string|null;card_body:string;card_hash:string;
};

/** SQLite-backed append-only cache. Hash mismatch, unknown keys and replacement fail closed. */
export class PrismaIncrementalScoringCache {
  constructor(private readonly client:PrismaClient) {}
  private hash(value:unknown){return createHash('sha256').update(JSON.stringify(value)).digest('hex');}

  async find(keyOrContext:string|IncrementalCacheContext):Promise<Scorecard|null>{
    if(typeof keyOrContext==='string')return this.findByKey(keyOrContext);
    return this.findContext(keyOrContext);
  }

  async save(contextOrCard:IncrementalCacheContext|Scorecard,card?:Scorecard):Promise<void>{
    if('key' in contextOrCard)return this.saveContext(contextOrCard,card as Scorecard);
    return this.saveByKey(contextOrCard.id,contextOrCard);
  }

  async findByKey(key:string):Promise<Scorecard|null>{
    const rows=await this.client.$queryRawUnsafe<CacheRow[]>(
      'SELECT * FROM incremental_scoring_cache WHERE key=?',key);
    if(!rows.length)return null;
    const row=rows[0];
    if(row.key!==key||createHash('sha256').update(row.card_body).digest('hex')!==row.card_hash)throw Error('INCREMENTAL_CACHE_INTEGRITY');
    const card=JSON.parse(row.card_body) as Scorecard;
    if(this.hash(card)!==row.card_hash)throw Error('INCREMENTAL_CACHE_CARD_HASH');
    return card;
  }

  async saveByKey(key:string,card:Scorecard):Promise<void>{
    const body=JSON.stringify(card),hash=this.hash(card);
    await this.client.$transaction(async tx=>{
      const existing=await tx.$queryRawUnsafe<CacheRow[]>(
        'SELECT * FROM incremental_scoring_cache WHERE key=?',key);
      if(existing.length){
        if(createHash('sha256').update(existing[0].card_body).digest('hex')!==existing[0].card_hash||
          JSON.stringify(JSON.parse(existing[0].card_body))!==body)throw Error('INCREMENTAL_CACHE_REUSE_MISMATCH');
        return;
      }
      await tx.$executeRawUnsafe(
        `INSERT INTO incremental_scoring_cache
         (key,ticker,security_id,economic_cutoff,knowledge_time,metric_variant,reporting_scope,formula_version,dependency_identity,supersedes_cache_key,card_body,card_hash,recorded_at)
         VALUES(?,?,?,?,?,?,?,?,?,?,?,?,?)`,
        key,card.securityId,card.securityId,card.asOf,card.calculatedAt,'SCORECARD','ALL',card.methodology.semanticVersion,
        'scorecard:'+key,null,body,hash,new Date().toISOString());
    });
  }

  async findContext(context:IncrementalCacheContext):Promise<Scorecard|null>{
    const rows=await this.client.$queryRawUnsafe<CacheRow[]>(
      'SELECT * FROM incremental_scoring_cache WHERE key=?',context.key);
    if(!rows.length)return null;
    const row=rows[0];
    if(row.key!==context.key||createHash('sha256').update(row.card_body).digest('hex')!==row.card_hash)throw Error('INCREMENTAL_CACHE_INTEGRITY');
    if(row.ticker!==context.ticker||row.security_id!==context.securityId||
      row.economic_cutoff!==context.economicCutoff||row.knowledge_time!==context.knowledgeTime||
      row.metric_variant!==context.metricVariant||row.reporting_scope!==context.reportingScope||
      row.formula_version!==context.formulaVersion||row.dependency_identity!==context.dependencyIdentity||
      row.supersedes_cache_key!==context.supersedesCacheKey)throw Error('INCREMENTAL_CACHE_CONTEXT_MISMATCH');
    const card=JSON.parse(row.card_body) as Scorecard;
    if(this.hash(card)!==row.card_hash)throw Error('INCREMENTAL_CACHE_CARD_HASH');
    return card;
  }

  async saveContext(context:IncrementalCacheContext,card:Scorecard):Promise<void>{
    const body=JSON.stringify(card),hash=this.hash(card);
    await this.client.$transaction(async tx=>{
      const existing=await tx.$queryRawUnsafe<CacheRow[]>(
        'SELECT * FROM incremental_scoring_cache WHERE key=?',context.key);
      if(existing.length){
        if(existing[0].key!==context.key||createHash('sha256').update(existing[0].card_body).digest('hex')!==existing[0].card_hash||JSON.stringify(JSON.parse(existing[0].card_body))!==body)throw Error('INCREMENTAL_CACHE_REUSE_MISMATCH');
        if(existing[0].ticker!==context.ticker||existing[0].security_id!==context.securityId||
          existing[0].economic_cutoff!==context.economicCutoff||existing[0].knowledge_time!==context.knowledgeTime||
          existing[0].metric_variant!==context.metricVariant||existing[0].reporting_scope!==context.reportingScope||
          existing[0].formula_version!==context.formulaVersion||existing[0].dependency_identity!==context.dependencyIdentity||
          existing[0].supersedes_cache_key!==context.supersedesCacheKey)throw Error('INCREMENTAL_CACHE_CONTEXT_MISMATCH');
        return;
      }
      await tx.$executeRawUnsafe(
        `INSERT INTO incremental_scoring_cache
         (key,ticker,security_id,economic_cutoff,knowledge_time,metric_variant,reporting_scope,formula_version,dependency_identity,supersedes_cache_key,card_body,card_hash,recorded_at)
         VALUES(?,?,?,?,?,?,?,?,?,?,?,?,?)`,
        context.key,context.ticker,context.securityId,context.economicCutoff,context.knowledgeTime,
        context.metricVariant,context.reportingScope,context.formulaVersion,context.dependencyIdentity,
        context.supersedesCacheKey,body,hash,new Date().toISOString());
    });
  }
}
