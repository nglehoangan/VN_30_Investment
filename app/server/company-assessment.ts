import "server-only";
import { execFile } from "node:child_process";
import { resolve } from "node:path";
import { promisify } from "node:util";
import { loadDatabaseConfig } from "@/infrastructure/config/database";
import type { CompanyAssessmentPublication, ResearchDisplay } from "@/ui/company-assessment";
import type { PartialCompanyPublication } from "@/ui/partial-company-assessment";

const execute = promisify(execFile);
type Publication = {
  contract: "vn30-publication-v1";
  identity: {ticker: string; cutoff: string};
  eligibility: {formal: boolean; downstreamAllowed: false; investmentActionability: false};
} & ({kind:"research"; data: ResearchDisplay} |
     {kind:"partial"; data: PartialCompanyPublication} |
     {kind:"formal"; data: CompanyAssessmentPublication});

export async function loadCompanyAssessment(symbol: string, view?: string): Promise<Publication | null> {
  if (!/^[A-Z]{3}$/.test(symbol) || (view !== undefined && !["company","research"].includes(view))) return null;
  const root = process.cwd();
  if (loadDatabaseConfig(process.env,root).filePath !== resolve(root,"data/vn30.sqlite")) return null;
  const {stdout} = await execute("python3", ["-B","-c",
    "from tools.scoring.vn30_lifecycle import publication; import sys,json; print(json.dumps(publication(sys.argv[1],sys.argv[2] or None)))",
    symbol,view ?? ""], {cwd:root,encoding:"utf8",maxBuffer:2000000,timeout:30000});
  const result = JSON.parse(stdout) as Publication | null;
  if (!result) return null;
  if (result.contract !== "vn30-publication-v1" || result.identity.ticker !== symbol ||
      result.eligibility.downstreamAllowed !== false || result.eligibility.investmentActionability !== false ||
      result.eligibility.formal !== (result.kind === "formal")) throw Error("PUBLICATION_SCOPE");
  if (result.kind === "research") {
    if (result.data.formal !== false || result.data.downstreamAllowed !== false ||
        result.data.effectiveSnapshot.companyAssessmentScore !== null) throw Error("RESEARCH_SCOPE");
  } else if (result.data.card.identity.ticker !== symbol || result.data.publication.scorecardId !== result.data.card.id ||
      result.data.card.investmentActionability !== "BLOCKED" || result.data.card.rankingEligibility !== "INELIGIBLE") {
    throw Error("COMPANY_SCOPE");
  }
  return result;
}
