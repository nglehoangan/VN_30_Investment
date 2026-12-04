import "server-only";
import { execFile } from "node:child_process";
import { resolve } from "node:path";
import { promisify } from "node:util";
import { loadDatabaseConfig } from "@/infrastructure/config/database";
import type { PartialCompanyPublication } from "@/ui/partial-company-assessment";

const execute = promisify(execFile);

/** This process is a read-only lookup through the trusted partial release registry. */
export async function loadPartialCompanyAssessment(ticker: string): Promise<PartialCompanyPublication | null> {
  if (!/^[A-Z]{3}$/.test(ticker)) return null;
  const root = process.cwd();
  const database = loadDatabaseConfig(process.env, root);
  const script = resolve(/* turbopackIgnore: true */ root, "tools/scoring/partial_company_assessment.py");
  const { stdout } = await execute("python3", ["-B", script, "--mode", "read", "--ticker", ticker,
    "--database", database.filePath], { cwd: root, encoding: "utf8", maxBuffer: 2_000_000, timeout: 10_000 });
  const data = JSON.parse(stdout) as PartialCompanyPublication | null;
  if (data && (data.card.contract !== "formal-company-assessment-v1" || data.card.identity.ticker !== ticker ||
      data.card.status !== "OFFICIAL_LIMITED" || data.card.companyAssessmentScore !== null ||
      data.card.reconciledResearchPoints !== null || data.card.rankingEligibility !== "INELIGIBLE" ||
      data.card.investmentActionability !== "BLOCKED" || data.publication.scorecardId !== data.card.id ||
      data.publication.rankingEligible !== false || data.publication.investmentActionability !== "BLOCKED")) {
    throw new Error("COMPANY_PARTIAL_WEBSITE_SUBJECT_MISMATCH");
  }
  return data;
}
