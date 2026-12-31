import type { PrismaClient,Prisma } from '@/infrastructure/db/generated/client';
import {createHash} from 'node:crypto';
import type { FundamentalDerivationRepository } from '@/ports/fundamentals';
import { deriveFundamentals } from '@/domain/fundamentals/derivation';
import type { DerivationAssessment } from '@/domain/fundamentals/derivation';
import type { RegistryRelease,RegistryApprovalBinding } from '@/domain/fundamentals/contracts';
import { requireFundamental,fundamentalId } from '@/domain/fundamentals/validation';
import { normalizationHash } from '@/infrastructure/fundamentals/reviewed-statement';
import { loadCanonicalRegistry,verifyRegistryApproval } from '@/infrastructure/fundamentals/canonical-registry';
import { PrismaFundamentals } from './fundamentals';
import { PrismaMethodologyRegistry } from './methodology-registry';
import { methodologyId } from '@/shared/ids';
import { DataIntegrityError } from '@/shared/errors';
export interface FundamentalDerivationContext {
  readonly derivationId:string;
  readonly metricVariant:string;
  readonly economicCutoff:string;
  readonly knowledgeTime:string;
  readonly reportingScope:string;
  readonly formulaVersion:string;
  readonly dependencyIdentity:string;
  readonly supersedesDerivationId:string|null;
}
export interface FundamentalDerivationPurposeBinding {
  readonly derivationId:string;
  readonly purpose:'CURRENT_FORMAL_VALUATION'|'HISTORICAL_REPLAY'|'RESEARCH_ONLY';
  readonly authorizedConsumer:string;
  readonly economicCutoff:string;
  readonly knowledgeTime:string;
  readonly authorityReference:string;
  readonly recordedAt:string;
}

export interface PurposeDerivedMetric {
  readonly id:string;
  readonly securityId:string;
  readonly ticker:string;
  readonly metric:string;
  readonly economicVariant:'REPORTED'|'NORMALIZED'|'FORECAST'|'VALUATION_ASSUMPTION';
  readonly value:string|null;
  readonly status:'CALCULATED'|'N_R';
  readonly reason:string|null;
  readonly unit:'RATIO'|'CURRENCY'|'CURRENCY_PER_SHARE';
  readonly formulaVersion:string;
  readonly period:{readonly start:string;readonly end:string};
  readonly reportingScope:'CONSOLIDATED'|'SEPARATE_STANDALONE';
  readonly economicCutoff:string;
  readonly knowledgeTime:string;
  readonly calculatedAt:string;
  readonly observationIds:readonly string[];
  readonly sourceHash:string;
  readonly authorityReference:string;
}
/** Append-only arithmetic artifacts. No fact selection, availability evaluator or scoring integration. */
export class PrismaFundamentalDerivation implements FundamentalDerivationRepository {
  constructor(private readonly client:PrismaClient|Prisma.TransactionClient,private readonly registry:RegistryRelease=loadCanonicalRegistry(),private readonly binding:RegistryApprovalBinding|null=null){}
  private async replay(client:Prisma.TransactionClient,result:DerivationAssessment){
    requireFundamental(normalizationHash(result.registry)===normalizationHash(this.registry),'DERIVATION_REGISTRY_BINDING');
    if(result.request.scope==='FORMAL'){
      const method=await new PrismaMethodologyRegistry(client).findById(methodologyId(this.registry.manifest.methodologyIdentity));
      verifyRegistryApproval(this.registry,this.binding,method);
      requireFundamental(this.registry.manifest.recordedAt<=result.recordedAt&&method!.recordedAt<=result.recordedAt,'DERIVATION_GOVERNANCE_AFTER_EXECUTION');
    }
    const facts=new PrismaFundamentals(client,this.registry,this.binding);
    const observations=await Promise.all(result.observations.map(async ref=>{const o=await facts.findObservation(ref.id);requireFundamental(o!==null,'DERIVATION_INPUT_NOT_FOUND');return o!;}));
    const replay=deriveFundamentals({request:result.request,recordedAt:result.recordedAt,registry:this.registry,crosswalk:result.crosswalk,
      crosswalkHash:result.crosswalkHash,observations,hash:normalizationHash});
    requireFundamental(normalizationHash(replay)===normalizationHash(result),'DERIVATION_REPLAY_MISMATCH');return replay;
  }
  async append(result:DerivationAssessment){
    requireFundamental(result.request.scope!=='REVIEW_CANDIDATE','CANDIDATES_REQUIRE_ISOLATED_STAGING');
    fundamentalId(result.id);
    try{requireFundamental('$transaction' in this.client,'DERIVATION_APPEND_TRANSACTION_OWNER');await this.client.$transaction(async tx=>{
      const checked=await this.replay(tx,result),body=JSON.stringify(checked);
      requireFundamental(Buffer.byteLength(body,'utf8')<=4_000_000,'BOUNDED_DERIVATION');
      await tx.fundamentalDerivation.create({data:{id:checked.id,securityId:checked.request.securityId,recordedAt:checked.recordedAt,status:checked.status,body,bodyHash:normalizationHash(checked)}});
      for(const [operand,spec] of checked.request.operands.entries())for(const [position,observationId] of spec.observationIds.entries())await tx.fundamentalDerivationInput.create({data:{derivationId:checked.id,operand,position,observationId}});
    });}catch(error){throw new DataIntegrityError({cause:error});}
  }
  async appendContext(context:FundamentalDerivationContext){
    for(const value of [context.derivationId,context.metricVariant,context.economicCutoff,context.knowledgeTime,context.reportingScope,context.formulaVersion,context.dependencyIdentity]){
      if(typeof value!=='string'||!value.trim())throw new DataIntegrityError({cause:new Error('DERIVATION_CONTEXT_REQUIRED')});
    }
    try{await this.client.$transaction(async tx=>{
      await tx.fundamentalDerivationContext.create({data:{
        derivationId:context.derivationId,metricVariant:context.metricVariant,
        economicCutoff:context.economicCutoff,knowledgeTime:context.knowledgeTime,
        reportingScope:context.reportingScope,formulaVersion:context.formulaVersion,
        dependencyIdentity:context.dependencyIdentity,supersedesDerivationId:context.supersedesDerivationId,
      }});
    });}catch(error){throw new DataIntegrityError({cause:error});}
  }
  async findContext(derivationId:string){
    fundamentalId(derivationId);
    try{
      const row=await this.client.fundamentalDerivationContext.findUnique({where:{derivationId}});
      return row?{
        derivationId:row.derivationId,metricVariant:row.metricVariant,economicCutoff:row.economicCutoff,
        knowledgeTime:row.knowledgeTime,reportingScope:row.reportingScope,formulaVersion:row.formulaVersion,
        dependencyIdentity:row.dependencyIdentity,supersedesDerivationId:row.supersedesDerivationId,
      }:null;
    }catch(error){throw new DataIntegrityError({cause:error});}
  }
  async appendDerivationPurposeBinding(binding:FundamentalDerivationPurposeBinding){
    requireFundamental(['CURRENT_FORMAL_VALUATION','HISTORICAL_REPLAY','RESEARCH_ONLY'].includes(binding.purpose),'DERIVATION_PURPOSE_UNSUPPORTED');
    requireFundamental(binding.authorizedConsumer.trim().length>0&&binding.authorityReference.trim().length>0,'DERIVATION_PURPOSE_REFERENCE_REQUIRED');
    fundamentalId(binding.derivationId);
    const derivation=await this.find(binding.derivationId);
    requireFundamental(derivation,'DERIVATION_PURPOSE_DERIVATION_REQUIRED');
    requireFundamental(binding.purpose==='HISTORICAL_REPLAY'?derivation.request.scope==='FORMAL':derivation.request.scope!=='FORMAL'||binding.purpose==='CURRENT_FORMAL_VALUATION','DERIVATION_PURPOSE_SCOPE_BOUNDARY');
    const body=JSON.stringify(binding),bodyHash=normalizationHash(binding);
    try{await this.client.$executeRawUnsafe('INSERT INTO fundamental_derivation_purpose_binding VALUES(?,?,?,?,?,?,?,?,?)',binding.derivationId,binding.purpose,binding.authorizedConsumer,binding.economicCutoff,binding.knowledgeTime,binding.authorityReference,binding.recordedAt,body,bodyHash);}
    catch(error){throw new DataIntegrityError({cause:error});}
  }
  async findDerivationPurposeBinding(derivationId:string,purpose:string,authorizedConsumer:string,economicCutoff:string,knowledgeTime:string){
    fundamentalId(derivationId);
    try{
      const rows=await this.client.$queryRawUnsafe('SELECT * FROM fundamental_derivation_purpose_binding WHERE derivation_id=? AND purpose=? AND authorized_consumer=? AND economic_cutoff=? AND knowledge_time=?',derivationId,purpose,authorizedConsumer,economicCutoff,knowledgeTime) as Array<{derivation_id:string;purpose:string;authorized_consumer:string;economic_cutoff:string;knowledge_time:string;authority_reference:string;recorded_at:string;body:string;body_hash:string}>;
      const row=rows[0];
      if(!row)return null;
      requireFundamental(createHash('sha256').update(row.body).digest('hex')===row.body_hash,'DERIVATION_PURPOSE_BODY_HASH');
      const binding=JSON.parse(row.body) as FundamentalDerivationPurposeBinding;
      requireFundamental(binding.derivationId===row.derivation_id&&binding.purpose===row.purpose&&binding.authorizedConsumer===row.authorized_consumer&&binding.economicCutoff===row.economic_cutoff&&binding.knowledgeTime===row.knowledge_time&&binding.authorityReference===row.authority_reference&&binding.recordedAt===row.recorded_at,'DERIVATION_PURPOSE_METADATA_MISMATCH');
      return binding;
    }catch(error){throw new DataIntegrityError({cause:error});}
  }
  async appendPurposeDerivedMetric(metric:PurposeDerivedMetric){
    fundamentalId(metric.id);
    requireFundamental(typeof metric.metric==='string'&&metric.metric.trim().length>0,'PURPOSE_DERIVATION_METRIC_REQUIRED');
    requireFundamental(metric.status==='CALCULATED'?metric.value!==null&&metric.reason===null:metric.value===null&&typeof metric.reason==='string','PURPOSE_DERIVATION_VALUE_STATUS');
    requireFundamental(metric.observationIds.length===2?new Set(metric.observationIds).size===2:true,'PURPOSE_DERIVATION_OPERAND_UNIQUE');
    for(const observationId of metric.observationIds)fundamentalId(observationId);
    const body=JSON.stringify({contract:'purpose-derived-metric-v1',...metric});
    const bodyHash=normalizationHash(JSON.parse(body));
    try{await this.client.$transaction(async tx=>{
      await tx.fundamentalDerivation.create({data:{id:metric.id,securityId:metric.securityId,recordedAt:metric.calculatedAt,status:metric.status==='CALCULATED'?'CALCULATED':'N_R',body,bodyHash}});
      for(const [operand,observationId] of metric.observationIds.entries()){
        await tx.fundamentalDerivationInput.create({data:{derivationId:metric.id,operand,position:0,observationId}});
      }
      await tx.fundamentalDerivationContext.create({data:{
        derivationId:metric.id,metricVariant:metric.economicVariant,economicCutoff:metric.economicCutoff,
        knowledgeTime:metric.knowledgeTime,reportingScope:metric.reportingScope,
        formulaVersion:metric.formulaVersion,dependencyIdentity:`purpose:${metric.metric}:${metric.sourceHash}`,
        supersedesDerivationId:null,
      }});
      await tx.$executeRawUnsafe('INSERT INTO fundamental_derivation_purpose_binding VALUES(?,?,?,?,?,?,?,?,?)',
        metric.id,'CURRENT_FORMAL_VALUATION','CURRENT_FINANCIAL_DATA',metric.economicCutoff,metric.knowledgeTime,
        metric.authorityReference,metric.calculatedAt,body,bodyHash);
    });}catch(error){throw new DataIntegrityError({cause:error});}
  }
  async find(id:string){
    fundamentalId(id);try{
      const row=await this.client.fundamentalDerivation.findUnique({where:{id},include:{inputs:{orderBy:[{operand:'asc'},{position:'asc'}]}}});if(!row)return null;
      const result=JSON.parse(row.body) as DerivationAssessment;
      requireFundamental(result.id===row.id&&result.recordedAt===row.recordedAt&&result.status===row.status&&result.request.securityId===row.securityId&&normalizationHash(result)===row.bodyHash,'DERIVATION_STORED_INTEGRITY');
      const expected=result.request.operands.flatMap((s,operand)=>s.observationIds.map((observationId,position)=>({derivationId:id,operand,position,observationId})));
      requireFundamental(normalizationHash(expected)===normalizationHash(row.inputs.map(p=>({derivationId:p.derivationId,operand:p.operand,position:p.position,observationId:p.observationId}))),'DERIVATION_INPUT_LINK_MANIFEST');
      return await this.replay(this.client,result);
    }catch(error){throw new DataIntegrityError({cause:error});}
  }
}
