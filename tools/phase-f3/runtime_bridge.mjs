import { spawnSync } from "node:child_process";
import { existsSync, readFileSync } from "node:fs";
import path from "node:path";

const root = process.cwd();
const tsx = path.join(root, "node_modules", "tsx", "dist", "cli.mjs");
if (!existsSync(tsx)) {
  console.error("RUNTIME_BRIDGE_TSX_MISSING");
  process.exit(2);
}
const bridge = path.join(root, "tools", "phase-f3", "runtime_bridge.ts");
const result = spawnSync(process.execPath, [tsx, bridge], {
  cwd: root,
  env: process.env,
  encoding: "utf8",
  timeout: 120000,
});
process.stdout.write(result.stdout ?? "");
process.stderr.write(result.stderr ?? "");
process.exit(result.status ?? (result.error ? 1 : 0));
