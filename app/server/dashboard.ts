import "server-only";
import {registeredCurrentPublications} from "@/infrastructure/source-admission/pub04-registration";
import { latestDirectMarketPrices } from "@/infrastructure/repositories/direct-market-prices";
import { readPersonalAccount } from "@/infrastructure/personal-account";
import {readRetainedResearch} from "@/infrastructure/fundamentals/retained-research";
import {readDataFreshness,type DataFreshnessServices} from "@/infrastructure/repositories/data-freshness";
import {emptyDataFreshness} from "@/domain/fundamentals/freshness";
import { currentServices } from "./current";
import { loadBrokerSnapshot } from "@/infrastructure/broker-snapshot";
import { latestBrokerSnapshot, latestBrokerApiData } from "@/infrastructure/repositories/broker-observations";
import { unavailableCurrent } from "@/application/current/read-model";
import { existingDatabase } from "@/infrastructure/dashboard-support";
import { loadDatabaseConfig } from "@/infrastructure/config/database";
import { openDatabase } from "@/infrastructure/db/client";
import { PrismaPortfolioLedger } from "@/infrastructure/repositories/portfolio-ledger";
import { PrismaAnalyticalArtifacts } from "@/infrastructure/repositories/analytical-artifacts";
import { PrismaDecisionArtifacts } from "@/infrastructure/repositories/decision-artifacts";
import { PrismaWorkflowArtifacts } from "@/infrastructure/repositories/workflow-artifacts";
import { PrismaMethodologyRegistry } from "@/infrastructure/repositories/methodology-registry";
import { PortfolioEngine } from "@/application/portfolio/engine";
import { portfolioId } from "@/domain/portfolio/values";
import { methodologyId } from "@/shared/ids";
import { toPublicError } from "@/shared/errors";
import { runtime } from "./runtime";
import { emptyDashboard } from "@/application/dashboard/model";
import type { DashboardModel } from "@/application/dashboard/model";
import type { PrismaClient } from "@/infrastructure/db/generated/client";
/** Bounded catalog queries select IDs only. Existing adapters remain decoding/integrity authority. */
export async function readDashboard(client: PrismaClient, screen = "audit", reference?: string, data?: {services?:DataFreshnessServices;acceptanceId?:string;viewedAt?:string;currentPublications?:import("@/ports/current-publication").CurrentPublishedScores}): Promise<DashboardModel> {
  if(screen==="data"){const dataFreshness=await readDataFreshness(client,data?.viewedAt??runtime.clock.now(),reference,data?.services,data?.acceptanceId);return {...emptyDashboard(),dataFreshness,status:dataFreshness.status==="VERIFIED"?"SUCCESS":dataFreshness.status};}
  const result = emptyDashboard();
  const portfolios = await client.portfolio.findMany({ take: 2, orderBy: { id: "asc" }, select: { id: true, name: true } });
  if (portfolios.length > 1) return { ...result, status: "BLOCKED", message: "Multiple portfolios require an explicit portfolio-selection contract. Capital actions are unavailable." };
  result.portfolio = portfolios[0] ?? null;
  if (result.portfolio) {
    const ledger = new PrismaPortfolioLedger(client);
    const read = await ledger.read(portfolioId(result.portfolio.id));
    result.state = await new PortfolioEngine(ledger, runtime.clock).reconstruct(portfolioId(result.portfolio.id), runtime.clock.now());
    result.transactions = [...read.transactions].sort((a, b) => b.facts.eventAt.localeCompare(a.facts.eventAt)).filter(t => screen !== "transactions" || !reference || t.facts.id === reference).slice(0, 100);
    result.truncated = read.transactions.length > 100;
    try { result.current = (await currentServices(client).current.capture(result.portfolio.id)).model; }
    catch { result.current = unavailableCurrent("INVALID_SOURCE_DATA"); }
  }
  const needAnalytics = ["audit", "dashboard", "holdings", "vn30", "ranking", "scoring", "data", "settings", "imports"].includes(screen);
  const needDecisions = ["audit", "dashboard", "holdings", "decisions", "risk"].includes(screen);
  const needReviews = ["audit", "dashboard", "reviews", "dca", "journal"].includes(screen);
  const needMethods = screen === "audit";
  const needExecutions = ["audit", "dca", "journal"].includes(screen);
  const analytics = needAnalytics ? await client.analyticalArtifact.findMany({ take: 101,
    where: { NOT: { methodologyId: { startsWith: "current-company-assessment-" } },
      ...(["scoring", "ranking"].includes(screen) && reference ? { id: reference } : {}) },
    orderBy: [{ asOf: "desc" }, { calculatedAt: "desc" }, { id: "asc" }], select: { id: true, kind: true, body:true } }) : [];
  const filteredAnalytics = ["dashboard", "data", "settings", "imports"].includes(screen)
    ? [analytics.find(a => a.kind === "SCORECARD"), analytics.find(a => a.kind === "RANKING")].filter(a => a !== undefined) : analytics;
  const [decisions, reviews, methods, executions, audits] = await Promise.all([
    needDecisions ? client.decisionArtifact.findMany({ take: screen === "dashboard" ? 5 : 101, where: screen === "decisions" && reference ? { id: reference } : undefined, orderBy: [{ asOf: "desc" }, { id: "asc" }], select: { id: true } }) : [],
    needReviews ? client.workflowReview.findMany({ take: screen === "dashboard" ? 5 : 101, where: reference && ["reviews", "journal", "dca"].includes(screen) ? { OR: [{ id: reference }, { proposals: { some: { id: reference } } }] } : undefined, orderBy: [{ recordedAt: "desc" }, { id: "asc" }], select: { id: true } }) : [],
    needMethods ? client.methodologyRecord.findMany({ take: 101, orderBy: { effectiveDate: "desc" }, select: { methodologyId: true } }) : [],
    needExecutions ? client.workflowExecution.findMany({ take: 101, orderBy: { id: "asc" }, select: { id: true } }) : [],
    needExecutions ? client.workflowAudit.findMany({ take: 101, orderBy: { id: "asc" }, select: { id: true } }) : [],
  ]);
  const analytical = new PrismaAnalyticalArtifacts(client), decision = new PrismaDecisionArtifacts(client), workflow = new PrismaWorkflowArtifacts(client), registry = new PrismaMethodologyRegistry(client);
  for (const row of filteredAnalytics.slice(0, 100)) {
    if(row.kind==="SCORECARD"&&JSON.parse(row.body).contract==="current-read-only-publication-v1"){
      if(!data?.currentPublications)throw new Error("CURRENT_PUBLICATION_CONSUMER_NOT_CONFIGURED");
      if(!reference)continue;
      const c=await data.currentPublications.find(row.id);if(c)result.cards=[...result.cards,c];continue;
    }
    const a = await analytical.find(row.id);
    if (a && "totalScore" in a) result.cards = [...result.cards, a];
    else if (a) result.rankings = [...result.rankings, a];
  }
  if(data?.currentPublications&&!reference&&needAnalytics){const latest=await data.currentPublications.latest();result.cards=[...latest,...result.cards.filter(c=>!("contract" in c&&c.contract==="personal-ai-current-scorecard-v1"))].sort((a,b)=>b.asOf.localeCompare(a.asOf)||b.calculatedAt.localeCompare(a.calculatedAt)||a.id.localeCompare(b.id));}
  for (const row of decisions.slice(0, 100)) { const a = await decision.find(row.id); if (a && (!result.portfolio || a.input.portfolio.integrity.portfolioId === result.portfolio.id)) result.decisions = [...result.decisions, a]; }
  for (const row of reviews.slice(0, 100)) { const a = await workflow.find(row.id); if (a && (!result.portfolio || a.command.portfolioId === result.portfolio.id)) result.reviews = [...result.reviews, a]; }
  for (const row of methods.slice(0, 100)) { const a = await registry.findById(methodologyId(row.methodologyId)); if (a) result.methods = [...result.methods, a]; }
  for (const row of executions.slice(0, 100)) { const a = await workflow.findExecution(row.id); if (a) result.executions = [...result.executions, a]; }
  for (const row of audits.slice(0, 100)) { const a = await workflow.findFollowUp(row.id); if (a) result.followUps = [...result.followUps, a]; }
  result.truncated ||= [analytics, decisions, reviews, methods, executions, audits].some(rows => rows.length > 100);
  result.status = result.portfolio || result.cards.length || result.reviews.length || result.decisions.length ? "SUCCESS" : "EMPTY";
  return result;
}
export async function loadDashboard(screen = "dashboard", reference?: string,acceptanceId?:string,research?:{variant?:string;page?:string},serverServices?:{currentPublications?:import("@/ports/current-publication").CurrentPublishedScores}): Promise<DashboardModel> {
  let client: PrismaClient | undefined;
  try {
    // Optional research must not hide separately verified ledger or sealed snapshot data.
    let retainedResearch: DashboardModel["retainedResearch"];
    let manualFundamentals: DashboardModel["manualFundamentals"];
    let manualFundamentalsIssue: string | undefined;
    if (["data", "vn30", "scoring"].includes(screen)) {
      try { retainedResearch = await readRetainedResearch(process.cwd(),screen==="vn30"?reference:undefined,research?.variant,research?.page,runtime.clock.now()); }
      catch { manualFundamentalsIssue = "Retained financial research could not be verified for this selection. Values are unavailable; portfolio accounting and production gates are independent."; }
    }
    const config = loadDatabaseConfig(process.env, process.cwd());
    if (!existingDatabase(config.filePath)) {
      if(screen==="data")return {...emptyDashboard(),retainedResearch,manualFundamentals,manualFundamentalsIssue,dataFreshness:emptyDataFreshness(runtime.clock.now())};
      const brokerSnapshot = await loadBrokerSnapshot(process.env.VN30_BROKER_SNAPSHOT_FILE);
      return { ...emptyDashboard(), retainedResearch, manualFundamentals, manualFundamentalsIssue, status: brokerSnapshot ? "SUCCESS" : "EMPTY", brokerSnapshot: brokerSnapshot ?? undefined };
    }
    client = await openDatabase(config);
    if(screen==="data")return {...await readDashboard(client,screen,reference,{acceptanceId}),retainedResearch,manualFundamentals,manualFundamentalsIssue};
    const brokerSnapshot = await latestBrokerSnapshot(client) ?? await loadBrokerSnapshot(process.env.VN30_BROKER_SNAPSHOT_FILE);
    const brokerApiData = await latestBrokerApiData(client);
    const dashboard = await readDashboard(client, screen, reference,{currentPublications:serverServices?.currentPublications??registeredCurrentPublications(client)});
    let personalAccount: DashboardModel["personalAccount"];
    let personalAccountIssue: string | undefined;
    if (dashboard.state) {
      try {
        const prices = await latestDirectMarketPrices(client, dashboard.state.positions.map(p => p.securityId), runtime.clock.now());
        personalAccount = await readPersonalAccount(process.cwd(), dashboard.state, brokerSnapshot ?? undefined, prices);
      }
      catch { personalAccountIssue = "Dữ liệu danh mục cá nhân chưa khớp ngày, phiên bản hoặc vị thế trong sổ. Không sử dụng số liệu này; cần đối chiếu lại nguồn."; }
    }
    return { ...dashboard,personalAccount,personalAccountIssue,retainedResearch,manualFundamentals,manualFundamentalsIssue, brokerApiData, status: dashboard.status === "EMPTY" && brokerSnapshot ? "SUCCESS" : dashboard.status, brokerSnapshot: brokerSnapshot ?? undefined };
  } catch (error) { return { ...emptyDashboard(), status: "BLOCKED", message: toPublicError(error).message, ...(screen==="data"?{dataFreshness:emptyDataFreshness(runtime.clock.now(),"BLOCKED",["BLOCKED_DATA_READ"])}:{}) }; }
  finally { await client?.$disconnect(); }
}
