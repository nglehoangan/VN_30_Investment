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
  const snapshot = await execute("python3", [
    "-B", "-m", "tools.scoring.vn30_snapshot_release", "--mode", "read",
    "--ticker", symbol, "--database", database.filePath,
  ], { cwd: root, encoding: "utf8", maxBuffer: 2_000_000, timeout: 10_000 });
  const response = JSON.parse(snapshot.stdout) as {
    registered: boolean;
    result: CompanyAssessmentPublication | null;
  };
  if (response.registered) return checkPublication(response.result, symbol);
  const { stdout } = await execute("python3", [
    "-B", script, "--mode", "read", "--ticker", symbol, "--database", database.filePath,
  ], { cwd: root, encoding: "utf8", maxBuffer: 2_000_000, timeout: 10_000 });
  return checkPublication(JSON.parse(stdout) as CompanyAssessmentPublication | null, symbol);
}

function checkPublication(result: CompanyAssessmentPublication | null, symbol: string) {
  if (result && (result.card.contract !== "formal-company-assessment-v1" ||
      result.card.identity.ticker !== symbol || result.card.investmentActionability !== "BLOCKED" ||
      result.card.rankingEligibility !== "INELIGIBLE" || result.publication.scorecardId !== result.card.id)) {
    throw new Error("COMPANY_WEBSITE_SUBJECT_MISMATCH");
  }
  return result;
}

// Separate from the formal reader. Never fall back between the two contracts.
export async function loadResearchDisplay() {
  const root = process.cwd();
  const database = loadDatabaseConfig(process.env, root);
  if (database.filePath !== resolve(root, "data/vn30.sqlite")) return null;
  const {stdout} = await execute("python3", [
    "-B", "-c", "from tools.scoring.vn30_lifecycle import read_display; import json; print(json.dumps(read_display()))",
  ], { cwd: root, encoding: "utf8", maxBuffer: 2_000_000, timeout: 30000 });
  const result = JSON.parse(stdout) as import("@/ui/company-assessment").ResearchDisplay | null;
  if (result && (result.contract !== "vn30-research-display-v1" || result.formal !== false ||
      result.downstreamAllowed !== false || result.effectiveSnapshot.identity.ticker !== "VCB" ||
      result.effectiveSnapshot.identity.cutoff !== "2026-11-30")) throw Error("RESEARCH_SCOPE");
  return result;
}
