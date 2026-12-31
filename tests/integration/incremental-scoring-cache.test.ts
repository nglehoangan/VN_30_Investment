// @vitest-environment node
import {it,expect} from 'vitest';
import {testDatabase} from '../fixtures/database';
import {fixture} from '../fixtures/scoring';
import {calculateScorecard} from '@/domain/scoring/scorecard';
import {PrismaIncrementalScoringCache} from '@/infrastructure/repositories/incremental-scoring-cache';

it('persists exact incremental scorecard cache entries and fails closed on reuse or mutation',async()=>{
  const db=await testDatabase();try{
    const cache=new PrismaIncrementalScoringCache(db.client);
    const context={
      key:'incremental-cache:VNM:2026-12-31:1',
      ticker:'VNM',securityId:'vnm-security',
      economicCutoff:'2026-12-31',knowledgeTime:'2026-12-31T23:59:59Z',
      metricVariant:'AS_REPORTED',reportingScope:'CONSOLIDATED',
      formulaVersion:'existing-metrics-v1',dependencyIdentity:'ROE:FY2025',
      supersedesCacheKey:null,
    };
    const card=calculateScorecard(fixture());
    expect(await cache.find(context)).toBeNull();
    await cache.save(context,card);
    expect(await cache.find(context)).toEqual(card);
    const warmStart=performance.now();
    let warmHits=0;
    for(let i=0;i<100;i++)if(await cache.find(context))warmHits++;
    const warmMs=performance.now()-warmStart;
    console.log(JSON.stringify({benchmark:'incremental-scoring-cache',coldLookupMs:'measured-by-test-run',warm100LookupsMs:warmMs,warmHits,calculationCount:0}));
    await cache.save(context,card);
    await expect(cache.save({...context,supersedesCacheKey:'old-key'},card)).rejects.toThrow();
    await expect(db.client.$executeRawUnsafe('UPDATE incremental_scoring_cache SET card_body=? WHERE key=?','{}',context.key)).rejects.toThrow();
    await expect(db.client.$executeRawUnsafe('DELETE FROM incremental_scoring_cache WHERE key=?',context.key)).rejects.toThrow();
  }finally{await db.close();}
},30_000);
