"""Stage and build the active application against an existing pinned historical runtime."""
import argparse
import json
from pathlib import Path
import subprocess
import sys

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT))
from tools.maintenance.common import sha256_file


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--project", type=Path, required=True)
    parser.add_argument("--historical-runtime", type=Path, required=True)
    args = parser.parse_args()
    project = args.project.resolve()
    historical = args.historical_runtime.resolve(strict=True)
    if project == ROOT or project.is_relative_to(ROOT) or project == historical:
        parser.error("A separate active project is required")
    register = json.loads((ROOT / "docs/fundamental-data-engine/acb-final-admission-infrastructure/2026-11-30/ACB_V4_HISTORICAL_RUNTIME_DRIFT.json").read_text())
    qualification = json.loads((ROOT / "docs/fundamental-data-engine/acb-autonomous-production/2026-11-30/ACB_CA03_QUALIFIED_RELEASE.json").read_text())
    original = Path(qualification["target"]["historicalRuntime"])
    pins = {pin["path"]: pin["sha256"] for pin in register["drift"]}
    for pin in qualification["runtimeArtifacts"]:
        recorded = Path(pin["path"])
        if recorded.is_relative_to(original):
            pins[str(recorded.relative_to(original))] = pin["sha256"]
    for name, expected in pins.items():
        if sha256_file(historical / name) != expected:
            raise SystemExit(f"HISTORICAL_RUNTIME_HASH: {name}")
    subprocess.run([sys.executable, "-B", str(ROOT / "tools/build/active-company-v2/stage.py"),
                    str(project), str(historical)], check=True)
    for command in (["pnpm", "typecheck"], ["pnpm", "build"]):
        print(f"Active project {project} running {' '.join(command)}", flush=True)
        subprocess.run(command, cwd=project, check=True)


if __name__ == "__main__":
    main()
