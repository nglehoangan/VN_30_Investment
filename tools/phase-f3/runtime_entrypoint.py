"""Normal executable runtime entrypoint. No test runner dependency."""

import argparse
import json
from pathlib import Path
import os
import subprocess
import sys
import tempfile
from time import perf_counter
import hashlib

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "skills/vn30-rollout-orchestrator/scripts"))
from handoff import Handoff

FUNCTIONS = (
    "formal_scoring", "ranking", "decision",
    "portfolio_review", "dca_review", "post_trade_reconciliation",
)


def command_node():
    return [os.environ.get("NODE_EXECUTABLE", "node"), "tools/phase-f3/runtime_bridge.mjs"]


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--function", choices=FUNCTIONS, required=True)
    parser.add_argument("--fixture", action="store_true")
    parser.add_argument("--timeout", type=int, default=120)
    parser.add_argument("--scenario", choices=("initial","unchanged","price","financial","methodology","evidence_expiry","resume","retry"),
                        default="initial")
    args = parser.parse_args()
    if not args.fixture:
        print(json.dumps({"status": "BLOCKED_BY_DATA", "blocker": "PRODUCTION_RUNTIME_REQUIRES_APPROVED_SNAPSHOT"}))
        return 2

    with tempfile.TemporaryDirectory(prefix="vn30-runtime-") as directory:
        host = Handoff(directory, "vn30-20260803-reviewed-20261115")
        report = Path(directory) / "runtime.json"
        env = dict(os.environ, PHASE_F3_REPORT=str(report),
                   VN30_RUNTIME_FUNCTION=args.function,
                   VN30_RUNTIME_SCENARIO=args.scenario)
        start = perf_counter()
        try:
            result = subprocess.run(command_node(), cwd=ROOT, env=env, capture_output=True,
                                    text=True, encoding="utf-8", timeout=args.timeout)
        except subprocess.TimeoutExpired:
            print(json.dumps({"status": "FAILED", "blocker": "RUNTIME_TIMEOUT"}))
            return 1
        elapsed = round((perf_counter() - start) * 1000, 3)
        body = json.loads(report.read_text(encoding="utf-8")) if report.is_file() else {}
        orchestrator = None
        if result.returncode == 0 and body:
            payload = {"reference": "isolated_runtime_bridge", "sha256": hashlib.sha256(report.read_bytes()).hexdigest()}
            def adapter(envelope):
                return {"ticker": envelope["ticker"], "executionId": envelope["executionId"], "body": payload}
            orchestrator = host.run("intake", "VNM", "2026-10-30", "INDUSTRIAL", [], adapter)
        output = {
            "status": "PASS" if result.returncode == 0 and body.get("status") == "PASS"
                               and orchestrator and orchestrator["status"] == "COMPLETED" else "BLOCKED_BY_VALIDATION",
            "function": args.function,
            "scenario": args.scenario,
            "isolatedFixture": True,
            "runtimeDispatchEnabled": False,
            "wallClockMs": elapsed,
            "orchestratorStatus": orchestrator["status"] if orchestrator else None,
            "orchestratorArtifactId": orchestrator["outputArtifactId"] if orchestrator else None,
            "serviceOutput": body,
            "stderr": result.stderr[-4000:] if result.returncode != 0 else "",
        }
        print(json.dumps(output, ensure_ascii=True, sort_keys=True))
        return 0 if output["status"] == "PASS" else 1


if __name__ == "__main__":
    raise SystemExit(main())
