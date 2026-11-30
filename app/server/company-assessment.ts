import "server-only";
import { execFile } from "node:child_process";
import { resolve } from "node:path";
import { promisify } from "node:util";
import { loadDatabaseConfig } from "@/infrastructure/config/database";
import type { CompanyAssessmentPublication } from "@/ui/company-assessment";

const execute = promisify(execFile);

/** The CLI resolves trusted server pins and replays the publication before returning bytes. */
export async function loadCompanyAssessment(symbol: string): Promise<CompanyAssessmentPublication | null> {
  if (!/^[A-Z]{3}$/.test(symbol)) return null;
  const root = process.cwd();
  const database = loadDatabaseConfig(process.env, root);
  const script = resolve(/* turbopackIgnore: true */ root, "tools/scoring/vn30_company_assessment_release.py");
  const { stdout } = await execute("python3", [
    "-B", script, "--mode", "read", "--ticker", symbol, "--database", database.filePath,
  ], { cwd: root, encoding: "utf8", maxBuffer: 2_000_000, timeout: 10_000 });
  const result = JSON.parse(stdout) as CompanyAssessmentPublication | null;
  if (result && (result.card.contract !== "formal-company-assessment-v1" ||
      result.card.identity.ticker !== symbol || result.card.investmentActionability !== "BLOCKED" ||
      result.card.rankingEligibility !== "INELIGIBLE" || result.publication.scorecardId !== result.card.id)) {
    throw new Error("COMPANY_WEBSITE_SUBJECT_MISMATCH");
  }
  return result;
}
