import { createHash } from "node:crypto";
import { DatabaseSync } from "node:sqlite";
import { resolve } from "node:path";
import { openDatabase } from "@/infrastructure/db/client";
import { loadDatabaseConfig } from "@/infrastructure/config/database";
import { PrismaFundamentals } from "@/infrastructure/repositories/fundamentals";
import { loadCanonicalRegistry } from "@/infrastructure/fundamentals/canonical-registry";
import type { FundamentalObservation } from "@/domain/fundamentals/contracts";
import { securityId as brandSecurityId } from "@/domain/portfolio/values";

type LiveFact = {
  id:string;
  ticker:string;
  itemId:string;
  scope:"CONSOLIDATED"| "STANDALONE";
  period:{start:string;end:string};
  value:string;
  unit:"CURRENCY";
  currency:"VND";
  rawHash:string;
  vintage:string;
  raw:{path:string;sha256:string};
  evidence:{
    asOf:string;
    securityId:string;
    receivedAt:string;
    source:string;
    time:{
      authorizationReference:string;
      ingestedAt:string;
      originalReceivedAt:string;
      purpose:string;
      qualificationReference?:string;
    };
  };
};

const root=process.cwd();
const database=resolve(root,"data/vn30.sqlite");
const sqlite=new DatabaseSync(database,{readOnly:true});
const rows=sqlite.prepare("SELECT body FROM current_financial_fact").all() as Array<{body:string}>;
const facts=rows.map(row=>JSON.parse(row.body) as LiveFact);
sqlite.close();

const registry=loadCanonicalRegistry();
const recognized=new Set(registry.manifest.items.map(item=>item.itemId));
const sectorByTicker:Record<string,"BANK"|"RETAIL"|"TECHNOLOGY">={VNM:"RETAIL",FPT:"TECHNOLOGY",ACB:"BANK",TCB:"BANK"};
const config=loadDatabaseConfig({DATABASE_URL:`file:${database}`},root);
const client=await openDatabase(config);
const repository=new PrismaFundamentals(client,registry);
const receipt:unknown[]=[];

try{
  for(const fact of facts){
    if(!recognized.has(fact.itemId)||!sectorByTicker[fact.ticker])continue;
    await client.security.upsert({
      where:{id:fact.evidence.securityId},
      create:{id:fact.evidence.securityId,name:fact.ticker},
      update:{name:fact.ticker},
    });
    const existing=await repository.findObservation(`canonical-current-${fact.id}`);
    if(existing){
      receipt.push({id:fact.id,status:"ALREADY_CANONICAL",observationId:existing.id});
      continue;
    }
    const sourceId=`current-source-${fact.ticker}-${fact.rawHash}`;
    const batchId=`current-import-${fact.id}`;
    const captureId=`current-capture-${fact.id}`;
    const payload=JSON.stringify(fact);
    const payloadHash=createHash("sha256").update(payload).digest("hex");
    const retrievedAt=fact.evidence.time.originalReceivedAt||fact.evidence.receivedAt;
    const ingestedAt=fact.evidence.time.ingestedAt||fact.evidence.receivedAt;

    if(!await repository.findSource(sourceId))await repository.appendSource({
      id:sourceId,
      provider:"RETAINED_CURRENT_FINANCIAL_SOURCE",
      documentationReference:fact.evidence.time.authorizationReference,
      termsReference:fact.evidence.time.authorizationReference,
      adapterVersion:"standing-financial-current-v1",
      schemaVersion:"current-purpose-observation-v1",
      coverageLimitations:["CURRENT_PURPOSE_ONLY","NO_HISTORICAL_PIT_AUTHORITY","NO_FORMAL_SCORING_AUTHORITY"],
      temporalLimitations:[`economicCutoff:${fact.evidence.asOf?.slice(0,10)??""}`],
      recordedAt:ingestedAt,
    });
    if(!await repository.findImport(batchId))await repository.appendImport({
      id:batchId,
      sourceVersionId:sourceId,
      requestFingerprint:createHash("sha256").update(JSON.stringify({factId:fact.id,rawHash:fact.rawHash})).digest("hex"),
      startedAt:retrievedAt,
      completedAt:retrievedAt,
      ingestedAt,
      completion:"COMPLETE",
      captureIds:[captureId],
      errors:[],
    },[{
      id:captureId,
      sourceVersionId:sourceId,
      importExecutionId:batchId,
      requestFingerprint:createHash("sha256").update(JSON.stringify({factId:fact.id,rawHash:fact.rawHash})).digest("hex"),
      resourceReference:fact.raw.path,
      sourceRecordId:fact.id,
      sourceRecordVersion:fact.vintage,
      retrievedAt,
      mediaType:"application/pdf",
      responseStatus:200,
      payload,
      payloadHash,
    }]);

    const item=registry.manifest.items.find(candidate=>candidate.itemId===fact.itemId)!;
    const instant=fact.period.start===fact.period.end;
    const periodType=instant?"INSTANT":fact.period.end.slice(5)==="-06-30"||fact.period.end.slice(5)==="-09-30"?"YTD":"ANNUAL";
    const fiscalQuarterValue=periodType==="YTD"?Math.floor((Number(fact.period.end.slice(5,7))+2)/3):null;
    const fiscalQuarter=fiscalQuarterValue===1||fiscalQuarterValue===2||fiscalQuarterValue===3||fiscalQuarterValue===4?fiscalQuarterValue:null;
    const observation:FundamentalObservation={
      id:`canonical-current-${fact.id}`,
      scope:"CURRENT_PURPOSE",
      securityId:brandSecurityId(fact.evidence.securityId),
      ticker:fact.ticker,
      identifierReference:`current-fact:${fact.id}`,
      sourceVersionId:sourceId,
      rawCaptureId:captureId,
      itemId:fact.itemId,
      registryVersion:registry.manifest.registryVersion,
      registryHash:registry.registryHash,
      itemDefinitionVersion:item.itemDefinitionVersion,
      statementType:item.statementType,
      measurementSemantic:item.measurementSemantic,
      sector:sectorByTicker[fact.ticker],
      reportingScope:fact.scope==="CONSOLIDATED"?"CONSOLIDATED":"SEPARATE_STANDALONE",
      segment:null,
      accountingBasis:"ISSUER_REPORTED",
      auditStatus:"UNKNOWN",
      periodStart:fact.period.start,
      periodEnd:fact.period.end,
      periodType,
      fiscalYear:Number(fact.period.end.slice(0,4)),
      fiscalQuarter,
      fiscalCalendarReference:"ISSUER_RETAINED_CURRENT_FACT",
      reportDate:null,
      reportDateReference:null,
      publication:{publishedAt:null,publicationDate:null,publicationPrecision:"UNKNOWN",publicationStatus:"UNKNOWN",timezone:null,evidenceReference:null},
      providerReceivedAt:retrievedAt,
      providerReceiptReference:fact.raw.path,
      retrievedAt,
      ingestedAt,
      availability:{availableAt:null,status:"UNKNOWN",policyReference:null,mode:null,provenanceReferences:[fact.evidence.time.authorizationReference]},
      raw:{fieldId:fact.itemId,label:fact.itemId,fieldLocator:`source:${fact.raw.path}`,lexicalValue:fact.value,unit:"CURRENCY",multiplier:"1",currency:"VND"},
      normalized:{value:fact.value,unit:"CURRENCY",currency:"VND"},
      mappingVersion:"retained-current-purpose-v1",
      transformationReferences:[fact.evidence.time.qualificationReference||fact.evidence.time.authorizationReference],
      dataPresence:"AVAILABLE",
      quality:"VALID",
      applicability:"APPLICABLE",
      applicabilityReference:"CURRENT_PURPOSE_DIRECT_RETAINED_FACT",
      scopeFallback:null,
      fxLineageReference:null,
      revisionKind:"ORIGINAL",
      recordVersion:"1",
      supersedesObservationId:null,
      revisionReason:null,
      revisionEvidenceReference:null,
      correctionKnownAt:null,
      ancestorReferences:[],
    };
    await repository.appendObservation(observation);
    await repository.appendObservationPurposeBinding?.({
      observationId:observation.id,
      purpose:"CURRENT_FORMAL_VALUATION",
      authorizedConsumer:"CURRENT_FINANCIAL_DATA",
      economicCutoff:fact.evidence.asOf?.slice(0,10)??fact.period.end,
      knowledgeTime:ingestedAt,
      authorityReference:fact.evidence.time.authorizationReference,
      recordedAt:ingestedAt,
    });
    receipt.push({id:fact.id,status:"MIGRATED",observationId:observation.id,itemId:fact.itemId,value:fact.value,unit:"VND",ticker:fact.ticker,period:fact.period});
  }
  console.log(JSON.stringify({contract:"canonical-current-fact-population-v1",receipt},null,2));
}finally{
  await client.$disconnect();
}
