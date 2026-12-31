import { resolve } from "node:path";
import { createHash } from "node:crypto";
import { openDatabase } from "@/infrastructure/db/client";
import { loadDatabaseConfig } from "@/infrastructure/config/database";
import { PrismaFundamentalDerivation } from "@/infrastructure/repositories/fundamental-derivation";
import { calculateMetrics } from "@/domain/scoring/metrics";
import type { MetricOperand } from "@/domain/scoring/metrics";

const root=process.cwd();
const database=resolve(root,"data/vn30.sqlite");
const client=await openDatabase(loadDatabaseConfig({DATABASE_URL:`file:${database}`},root));
const derivations=new PrismaFundamentalDerivation(client);
const receipt:unknown[]=[];

const known={
  VNM:"a243cd90-95b8-44f0-96a5-b6be0defeb87",
};

try{
  const cfo2025="canonical-current-current-fact:d4abed334db284cd98c64839de5955e597eda052b8cd640b14413eb8df4a2c5b";
  const net2025="canonical-current-current-fact:68644f03014630c60072d2a82b8716178cabcef755e45931b5d172f3da0087e6";
  const cfo2026="canonical-current-current-fact:6fd228ae8ea4b9530287c4a745144e2ef66bd74728c0eb39506a06b60fa50680";
  const net2026="canonical-current-current-fact:538a01b6f423bcfe0d39b340b20dc75b8df01ee9e5e0cedff179c7ea359aef61";

  const rows=await client.$queryRawUnsafe<Array<{id:string;body:string;body_hash:string}>>(
    "SELECT id,body,body_hash FROM fundamental_observation WHERE id IN (?,?,?,?)",
    cfo2025,net2025,cfo2026,net2026
  );
  const observed=new Map(rows.map(row=>[row.id,JSON.parse(row.body) as {normalized:{value:string;unit:'CURRENCY';currency:'VND'};periodStart:string;periodEnd:string}]));

  for(const [year,cfoId,netId] of [["2025",cfo2025,net2025],["2026",cfo2026,net2026]] as const){
    const cfo=observed.get(cfoId),net=observed.get(netId);
    if(!cfo||!net)continue;
    const evidence:MetricOperand[]=[
      {id:"a",value:cfo.normalized.value,unit:"VND",periodStart:cfo.periodStart,periodEnd:cfo.periodEnd,quality:"VALID",validThrough:"2026-10-30T23:59:59.999Z"},
      {id:"b",value:net.normalized.value,unit:"VND",periodStart:net.periodStart,periodEnd:net.periodEnd,quality:"VALID",validThrough:"2026-10-30T23:59:59.999Z"},
    ];
    const result=calculateMetrics([{
      id:`purpose-cfo-conversion-VNM-${year}`,
      metric:"CFO_CONVERSION",
      evidenceRefs:["a","b"],
      years:null,
      comparable:true,
      normalization:{kind:"AS_REPORTED",rationale:"Retained reported CFO and net income under current-purpose scope",evidenceRefs:["a","b"]},
    }],evidence,"RETAIL","2026-10-30T23:59:59.999Z",[],false)[0];
    if(result.value===null)continue;
    const id=`purpose-cfo-conversion-VNM-${year}`;
    const existing=await client.$queryRawUnsafe<Array<{n:number}>>("SELECT count(*) n FROM fundamental_derivation WHERE id=?",id);
    if(existing[0]?.n>0){receipt.push({id,value:result.value,status:"ALREADY_CANONICAL"});continue;}
    await derivations.appendPurposeDerivedMetric({
      id,
      securityId:known.VNM,
      ticker:"VNM",
      metric:"CFO_CONVERSION",
      economicVariant:"REPORTED",
      value:result.value,
      status:"CALCULATED",
      reason:null,
      unit:"RATIO",
      formulaVersion:"existing-metrics-v1:cfo/net-income:purpose-only",
      period:{start:cfo.periodStart,end:cfo.periodEnd},
      reportingScope:"CONSOLIDATED",
      economicCutoff:"2026-10-30",
      knowledgeTime:"2026-11-18T00:52:58.768Z",
      calculatedAt:"2026-11-18T00:52:58.768Z",
      observationIds:[cfoId,netId],
      sourceHash:createHash("sha256").update(JSON.stringify([cfo,net])).digest("hex"),
      authorityReference:"docs/fundamental-data-engine/unified-source-admission/2026-11-12/SOURCE_POLICY_AUTHORIZATIONS.json",
    });
    receipt.push({id,value:result.value,status:"MIGRATED",period:result.operands.map((operand:any)=>operand?.periodEnd)});
  }
  console.log(JSON.stringify({contract:"purpose-cfo-conversion-population-v1",receipt},null,2));
}finally{
  await client.$disconnect();
}
