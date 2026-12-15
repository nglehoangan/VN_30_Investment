import "server-only";
import { execFile } from "node:child_process";
import { resolve } from "node:path";
import { homedir } from "node:os";
import { promisify } from "node:util";
import { loadDatabaseConfig } from "@/infrastructure/config/database";
import type { CompanyAssessmentPublication } from "@/ui/company-assessment";
import type { PartialCompanyPublication } from "@/ui/partial-company-assessment";

const execute = promisify(execFile);
const historical = {
  FPT: "1aa03435093bd9764d80fcb2b2ff83da63e66c96d9458a1136668449b021c733",
  ACB: "d115ae8ad3b81a802cbfce6e22c17d59895d35cb9484861e5b00dfa69b627064",
  TCB: "1f97f1473a0ea632a6279154394c2099b1f5649a3e9346b40d9de51fd3f9ae15",
} as const;

export async function loadLegacyCompanyPublication(symbol: string) {
  if (process.env.VN30_LEGACY_PUBLICATION_REPLAY !== "1" ||
      (symbol !== "ACB" && symbol !== "FPT" && symbol !== "TCB")) return null;
  const root = process.cwd();
  const cwd = resolve(homedir(), "Library/Application Support/VN30/website/legacy", symbol);
  const { filePath } = loadDatabaseConfig(process.env, root);
  const commands = {
    FPT: ["-m", "tools.scoring.vn30_company_assessment_release", "--mode", "read", "--ticker", "FPT", "--database", filePath],
    ACB: [resolve(root, "tools/scoring/vn30_acb_legacy_read.py"), filePath],
    TCB: ["-m", "tools.scoring.tcb_personal_mac_lifecycle", "--mode", "read"],
  };
  if (symbol === "TCB" && filePath !== resolve(root, "data/vn30.sqlite")) {
    throw new Error("LEGACY_PUBLICATION_DATABASE_SCOPE");
  }
  const { stdout } = await execute("python3", ["-B", ...commands[symbol]], {
    cwd, env: { ...process.env, PYTHONPATH: `${cwd}/tools/scoring:${cwd}` },
    encoding: "utf8", maxBuffer: 2_000_000, timeout: 15_000,
  });
  const result = JSON.parse(stdout) as CompanyAssessmentPublication | PartialCompanyPublication | null;
  if (!result || result.publicationHash !== historical[symbol] ||
      result.card.identity.ticker !== symbol || result.card.investmentActionability !== "BLOCKED" ||
      result.card.rankingEligibility !== "INELIGIBLE" || result.publication.scorecardId !== result.card.id) {
    throw new Error("LEGACY_PUBLICATION_READBACK_MISMATCH");
  }
  return symbol === "TCB"
    ? { kind: "partial" as const, data: result as PartialCompanyPublication }
    : { kind: "full" as const, data: result as CompanyAssessmentPublication };
}
