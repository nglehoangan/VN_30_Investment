import {resolve} from "node:path";
import {performance} from "node:perf_hooks";
import {openDatabase} from "@/infrastructure/db/client";
import {loadDatabaseConfig} from "@/infrastructure/config/database";
import {PrismaFundamentalDerivation} from "@/infrastructure/repositories/fundamental-derivation";
import {SharedMetricService,type MetricQuery} from "@/application/fundamentals/shared-metric-service";

const root=process.cwd();
const database=resolve(root,"data/vn30.sqlite");
const client=await openDatabase(loadDatabaseConfig({DATABASE_URL:`file:${database}`},root));
const derivations=new PrismaFundamentalDerivation(client);
const service=new SharedMetricService(client,derivations);
const query:MetricQuery={
  securityId:"a243cd90-95b8-44f0-96a5-b6be0defeb87",
  ticker:"VNM",
  metricId:"CFO_CONVERSION",
  period:{start:"2025-01-01",end:"2025-09-30"},
  cutoff:"2026-10-30",
  knowledgeTime:"2026-11-18T00:52:58.768Z",
  methodologyVersion:"existing-metrics-v1:cfo/net-income:purpose-only",
  authorizedPurpose:"CURRENT_FORMAL_VALUATION",
  reportingScope:"CONSOLIDATED",
  authorityReference:"docs/fundamental-data-engine/unified-source-admission/2026-11-12/SOURCE_POLICY_AUTHORIZATIONS.json",
  sector:"RETAIL",
};

try{
  const coldStart=performance.now();
  const cold=await service.getOrCalculate(query);
  const coldMs=performance.now()-coldStart;
  const warmStart=performance.now();
  const warm=await service.getOrCalculate(query);
  const warmMs=performance.now()-warmStart;
  console.log(JSON.stringify({
    contract:"shared-metric-runtime-reuse-v1",
    cold:{...cold,coldMs},
    warm:{...warm,warmMs},
    separateProcess:true,
  },null,2));
}finally{
  await client.$disconnect();
}
