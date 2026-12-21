import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path


ROOT = Path(__file__).resolve().parents[2]
SCRIPT = ROOT / "tools/maintenance/copilot_session_telemetry.py"


class CopilotSessionTelemetryTests(unittest.TestCase):
    def test_streaming_usage_is_deduplicated(self):
        with tempfile.TemporaryDirectory() as directory:
            log = Path(directory) / "events.jsonl"
            usage = {
                "accounting": {"sourceSessionId": "session-1", "usageId": "usage-1"},
                "provider": {"label": "GitHub Copilot"},
                "model": "test-model",
                "inputTokens": 100,
                "cacheReadTokens": 80,
                "cacheWriteTokens": 20,
                "outputTokens": 10,
                "reasoningTokens": 5,
                "maxPromptTokens": 200,
            }
            record = {"type": "session.usage_record", "timestamp": "2026-12-21T00:00:00Z", "data": {"usage": usage}}
            log.write_text("\n".join([json.dumps(record), json.dumps(record), json.dumps({
                "type": "skill.invoked",
                "timestamp": "2026-12-21T00:00:01Z",
                "data": {"name": "vn30-rollout-orchestrator", "source": "workspace"},
            })]) + "\n", encoding="utf-8")
            output = Path(directory) / "report.json"
            subprocess.run([sys.executable, "-B", str(SCRIPT), str(log),
                            "--session-id", "session-1", "--output", str(output)],
                           check=True, cwd=ROOT)
            report = json.loads(output.read_text(encoding="utf-8"))
            totals = report["providerModel"]["GitHub Copilot / test-model"]
            self.assertEqual(report["uniqueUsageRecords"], 1)
            self.assertEqual(totals["inputTokens"], 100)
            self.assertEqual(totals["cacheReadTokens"], 80)
            self.assertEqual(totals["nonCachedInputTokens"], 20)
            self.assertEqual(report["skillInvocations"][0]["name"], "vn30-rollout-orchestrator")
