import {createHash} from "node:crypto";
import type {PrismaClient} from "@/infrastructure/db/generated/client";
import {PrismaFundamentalDerivation,type PurposeDerivedMetric} from "@/infrastructure/repositories/fundamental-derivation";
import {calculateMetrics,type MetricId,type MetricOperand} from "@/domain/scoring/metrics";

export type AuthorizedMetricPurpose="CURRENT_FORMAL_VALUATION"|"HISTORICAL_REPLAY"|"RESEARCH_ONLY";

export interface MetricQuery {
  readonly securityId:string;
  readonly ticker:string;
  readonly metricId:MetricId|string;
  readonly period:{readonly start:string;readonly end:string};
  readonly cutoff:string;
  readonly knowledgeTime:string;
  readonly methodologyVersion:string;
  readonly authorizedPurpose:AuthorizedMetricPurpose;
  readonly reportingScope:"CONSOLIDATED"| "SEPARATE_STANDALONE";
  readonly authorityReference:string;
  readonly sector:"BANK"|"RETAIL"|"TECHNOLOGY"|"INDUSTRIAL"|"MATERIALS"|"REAL_ESTATE"|"UTILITIES"|"ENERGY"|"SECURITIES"|"INSURANCE"|"CONGLOMERATE";
}

export interface MetricResult {
  readonly id:string;
  readonly metricId:string;
  readonly value:string|null;
  readonly status:"CALCULATED"|"N_R";
  readonly reason:string|null;
  readonly unit:"RATIO"|"CURRENCY"|"CURRENCY_PER_SHARE";
  readonly source:"EXISTING"|"CALCULATED";
  readonly economicVariant:"REPORTED"|"NORMALIZED"|"FORECAST"|"VALUATION_ASSUMPTION";
  readonly purpose:AuthorizedMetricPurpose;
}

type ObservationRow={id:string;body:string;body_hash:string};

/** Shared read/replay/calculate/persist workflow. Authorization is explicit and never inferred by storage. */
export class SharedMetricService {
  constructor(private readonly db:PrismaClient,private readonly derivations:PrismaFundamentalDerivation){}

  private hash(value:unknown){return createHash("sha256").update(JSON.stringify(value)).digest("hex");}

  private dependencyKey(q:MetricQuery){
    return this.hash({
      securityId:q.securityId,ticker:q.ticker,metricId:q.metricId,period:q.period,
      cutoff:q.cutoff,knowledgeTime:q.knowledgeTime,methodologyVersion:q.methodologyVersion,
      authorizedPurpose:q.authorizedPurpose,reportingScope:q.reportingScope,
    });
  }

  async find(q:MetricQuery):Promise<MetricResult|null>{
    const rows=await this.db.$queryRawUnsafe<Array<{id:string;body:string;body_hash:string;economic_cutoff:string;knowledge_time:string;formula_version:string;metric_variant:string}>>(
      `SELECT d.id,d.body,d.body_hash,c.economic_cutoff,c.knowledge_time,c.formula_version,c.metric_variant
       FROM fundamental_derivation d
       JOIN fundamental_derivation_context c ON c.derivation_id=d.id
       JOIN fundamental_derivation_purpose_binding p ON p.derivation_id=d.id
       WHERE c.economic_cutoff=? AND c.knowledge_time=? AND c.formula_version=? AND p.purpose=?`,
      q.cutoff,q.knowledgeTime,q.methodologyVersion,q.authorizedPurpose
    );
    for(const row of rows){
      if(createHash("sha256").update(row.body).digest("hex")!==row.body_hash)continue;
      const body=JSON.parse(row.body) as {contract?:string;metric?:string;value?:string|null;status?:"CALCULATED"|"N_R";reason?:string|null;unit?:"RATIO"|"CURRENCY"|"CURRENCY_PER_SHARE";economicVariant?:"REPORTED"|"NORMALIZED"|"FORECAST"|"VALUATION_ASSUMPTION";period?:{start:string;end:string};securityId?:string;ticker?:string};
      if(body.contract!=="purpose-derived-metric-v1"||body.metric!==q.metricId||body.securityId!==q.securityId||body.ticker!==q.ticker)continue;
      if(body.period?.start!==q.period.start||body.period?.end!==q.period.end)continue;
      return {
        id:row.id,metricId:q.metricId,value:body.value??null,status:body.status==="N_R"?"N_R":"CALCULATED",
        reason:body.reason??null,unit:body.unit??"RATIO",source:"EXISTING",
        economicVariant:body.economicVariant??"REPORTED",purpose:q.authorizedPurpose,
      };
    }
    return null;
  }

  private async observations(q:MetricQuery,itemIds:readonly string[],period?:{start:string;end:string}){
    const placeholders=itemIds.map(()=>"?").join(",");
    const rows=await this.db.$queryRawUnsafe<ObservationRow[]>(
      `SELECT id,body,body_hash FROM fundamental_observation WHERE item_id IN (${placeholders})`,
      ...itemIds
    );
    const selected=rows.map(row=>({row,body:JSON.parse(row.body) as any})).filter(({body})=>{
      if(body.scope!=="CURRENT_PURPOSE"||body.securityId!==q.securityId||body.reportingScope!==q.reportingScope)return false;
      if(period&&body.periodStart!==period.start||period&&body.periodEnd!==period.end)return false;
      if(body.periodStart>q.cutoff.slice(0,10)||body.periodEnd>q.cutoff.slice(0,10))return false;
      return true;
    });
    return selected;
  }

  async getOrCalculate(q:MetricQuery):Promise<MetricResult>{
    if(q.authorizedPurpose==="HISTORICAL_REPLAY"&&q.cutoff>q.knowledgeTime)throw new Error("HISTORICAL_REPLAY_KNOWLEDGE_BOUNDARY");
    const existing=await this.find(q);
    if(existing)return existing;

    let status:"CALCULATED"|"N_R"="N_R";
    let value:string|null=null;
    let reason:string|null="N/R - NOT_IMPLEMENTED_OR_INSUFFICIENT_DATA";
    let unit:"RATIO"|"CURRENCY"|"CURRENCY_PER_SHARE"="RATIO";
    let economicVariant:"REPORTED"|"NORMALIZED"|"FORECAST"|"VALUATION_ASSUMPTION"="REPORTED";
    let observationIds:string[]=[];
    let sourceHash=this.hash({q});

    if(q.metricId==="CFO_CONVERSION"){
      const cfoRows=await this.observations(q,["CFO"],q.period);
      const netRows=await this.observations(q,["NET_INCOME"],q.period);
      if(cfoRows.length===1&&netRows.length===1){
        const cfo=cfoRows[0],net=netRows[0];
        const evidence:MetricOperand[]=[
          {id:cfo.row.id,value:cfo.body.normalized.value,unit:"VND",periodStart:cfo.body.periodStart,periodEnd:cfo.body.periodEnd,quality:"VALID",validThrough:q.knowledgeTime},
          {id:net.row.id,value:net.body.normalized.value,unit:"VND",periodStart:net.body.periodStart,periodEnd:net.body.periodEnd,quality:"VALID",validThrough:q.knowledgeTime},
        ];
        const result=calculateMetrics([{
          id:`metric-request:${this.dependencyKey(q)}`,
          metric:"CFO_CONVERSION",evidenceRefs:[cfo.row.id,net.row.id],years:null,comparable:true,
          normalization:{kind:"AS_REPORTED",rationale:"Purpose-bound retained reported CFO and net income",evidenceRefs:[cfo.row.id,net.row.id]},
        }],evidence,q.sector,q.cutoff+"T23:59:59.999Z",[],false)[0];
        value=result.value;reason=result.reason;status=result.value===null?"N_R":"CALCULATED";
        observationIds=[cfo.row.id,net.row.id];sourceHash=this.hash([cfo.body,net.body]);
      }
    }else if(q.metricId==="REVENUE_CAGR"){
      const rows=await this.observations(q,["REVENUE"]);
      const end=rows.find(({body})=>body.periodEnd===q.period.end);
      const start=rows.find(({body})=>body.periodEnd===q.period.start);
      if(end&&start){
        const evidence:MetricOperand[]=[
          {id:end.row.id,value:end.body.normalized.value,unit:"VND",periodStart:end.body.periodStart,periodEnd:end.body.periodEnd,quality:"VALID",validThrough:q.knowledgeTime},
          {id:start.row.id,value:start.body.normalized.value,unit:"VND",periodStart:start.body.periodStart,periodEnd:start.body.periodEnd,quality:"VALID",validThrough:q.knowledgeTime},
        ];
        const result=calculateMetrics([{
          id:`metric-request:${this.dependencyKey(q)}`,metric:"REVENUE_CAGR",evidenceRefs:[end.row.id,start.row.id],
          years:5,comparable:true,growthOperands:[
            {evidenceRef:end.row.id,scope:"CONSOLIDATED",revisionPolicy:"CURRENT_PURPOSE_RETAINED",periodType:"ANNUAL",periodStart:end.body.periodStart,periodEnd:end.body.periodEnd,sourceReference:"retained-current-financial-fact"},
            {evidenceRef:start.row.id,scope:"CONSOLIDATED",revisionPolicy:"CURRENT_PURPOSE_RETAINED",periodType:"ANNUAL",periodStart:start.body.periodStart,periodEnd:start.body.periodEnd,sourceReference:"retained-current-financial-fact"},
          ],
          normalization:{kind:"AS_REPORTED",rationale:"Purpose-bound retained revenue endpoints",evidenceRefs:[end.row.id,start.row.id]},
        }],evidence,q.sector==="BANK"?"BANK":"RETAIL",q.cutoff+"T23:59:59.999Z",[],false)[0];
        value=result.value;reason=result.reason;status=result.value===null?"N_R":"CALCULATED";
        observationIds=[end.row.id,start.row.id];sourceHash=this.hash([end.body,start.body]);
      }
    }

    const dependencyIdentity=this.dependencyKey(q);
    const id=`purpose-metric:${dependencyIdentity}`;
    const derived:PurposeDerivedMetric={
      id,securityId:q.securityId,ticker:q.ticker,metric:q.metricId,economicVariant,
      value,status,reason,unit,formulaVersion:q.methodologyVersion,
      period:q.period,reportingScope:q.reportingScope,economicCutoff:q.cutoff,
      knowledgeTime:q.knowledgeTime,calculatedAt:q.knowledgeTime,
      observationIds,sourceHash,authorityReference:q.authorityReference,
    };
    await this.derivations.appendPurposeDerivedMetric(derived);
    return {id,metricId:q.metricId,value,status,reason,unit,source:"CALCULATED",economicVariant,purpose:q.authorizedPurpose};
  }
}
