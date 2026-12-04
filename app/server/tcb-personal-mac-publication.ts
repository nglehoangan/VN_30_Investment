import "server-only";
import { execFile } from "node:child_process";
import { promisify } from "node:util";
import type { PartialCompanyPublication } from "@/ui/partial-company-assessment";

const execute = promisify(execFile);

export async function loadTcbPersonalMacPublication(): Promise<PartialCompanyPublication | null> {
  const { stdout } = await execute("python3", ["-B", "-m", "tools.scoring.tcb_personal_mac_lifecycle",
    "--mode", "read"], { cwd: process.cwd(), encoding: "utf8", maxBuffer: 2_000_000, timeout: 15_000 });
  return JSON.parse(stdout) as PartialCompanyPublication | null;
}
