import { spawnSync } from "node:child_process";

const candidates = process.platform === "win32" ? ["python", "python3", "py"] : ["python3", "python"];
let selected = null;
for (const candidate of candidates) {
  const probe = spawnSync(candidate, ["-c", "import sys;print(sys.version_info[0])"], {
    encoding: "utf8",
    timeout: 5000,
  });
  if (probe.status === 0 && probe.stdout.trim() === "3") {
    selected = candidate;
    break;
  }
}
if (!selected) {
  console.error("RUNTIME_PYTHON_NOT_FOUND");
  process.exit(2);
}
const args = ["-B", "tools/phase-f3/runtime_entrypoint.py", ...process.argv.slice(2)];
const result = spawnSync(selected, args, {
  cwd: process.cwd(),
  env: process.env,
  encoding: "utf8",
  timeout: 180000,
});
process.stdout.write(result.stdout ?? "");
process.stderr.write(result.stderr ?? "");
process.exit(result.status ?? 1);
