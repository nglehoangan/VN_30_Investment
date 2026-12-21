#!/usr/bin/env python3
"""Stream Copilot SDK session usage and tool events into a deduplicated report."""

import argparse
import json
from pathlib import Path
from datetime import datetime


def parse_timestamp(value):
    if not value:
        return None
    try:
        return datetime.fromisoformat(value.replace("Z", "+00:00"))
    except ValueError:
        return None


def elapsed_ms(start, end):
    if start is None or end is None:
        return None
    delta = end - start
    return int(delta.total_seconds() * 1000)


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("events", type=Path)
    parser.add_argument("--session-id")
    parser.add_argument("--output", type=Path)
    args = parser.parse_args()

    usage_ids = set()
    usage = {}
    skill_calls = []
    tool_starts = {}
    tool_counts = {}
    tool_failures = []
    agent_ids = set()
    first_user = None
    last_event = None

    with args.events.open("r", encoding="utf-8") as stream:
        for line in stream:
            if not line.strip():
                continue
            try:
                event = json.loads(line)
            except json.JSONDecodeError:
                continue

            timestamp = parse_timestamp(event.get("timestamp"))
            if timestamp is not None:
                last_event = timestamp
            event_type = event.get("type")
            data = event.get("data") or {}

            if event_type == "user.message" and first_user is None:
                first_user = timestamp
            if event_type == "subagent.started":
                agent_ids.add(event.get("agentId"))
            if event_type == "skill.invoked":
                skill_calls.append({
                    "name": data.get("name"),
                    "source": data.get("source"),
                    "invokedAtTurn": data.get("invokedAtTurn"),
                })
            if event_type == "tool.execution_start":
                call_id = data.get("toolCallId")
                name = data.get("toolName") or "unknown"
                tool_counts[name] = tool_counts.get(name, 0) + 1
                tool_starts[call_id] = timestamp
            if event_type == "tool.execution_complete":
                call_id = data.get("toolCallId")
                if data.get("success") is False:
                    tool_failures.append(call_id)

            if event_type != "session.usage_record":
                continue
            record = data.get("usage") or {}
            accounting = record.get("accounting") or {}
            session_id = accounting.get("sourceSessionId")
            if args.session_id and session_id and session_id != args.session_id:
                continue
            usage_id = accounting.get("usageId")
            if usage_id:
                if usage_id in usage_ids:
                    continue
                usage_ids.add(usage_id)

            provider = record.get("provider")
            provider_name = provider.get("label") if isinstance(provider, dict) else str(provider or "NOT_AVAILABLE")
            model = record.get("model") or "NOT_AVAILABLE"
            key = provider_name + " / " + model
            totals = usage.setdefault(key, {
                "calls": 0,
                "inputTokens": 0,
                "cacheReadTokens": 0,
                "cacheWriteTokens": 0,
                "nonCachedInputTokens": 0,
                "outputTokens": 0,
                "reasoningTokens": 0,
                "initialInputTokens": None,
                "peakInputTokens": 0,
                "maxPromptTokens": 0,
            })
            totals["calls"] += 1
            for field, target in (
                ("inputTokens", "inputTokens"),
                ("cacheReadTokens", "cacheReadTokens"),
                ("cacheWriteTokens", "cacheWriteTokens"),
                ("outputTokens", "outputTokens"),
                ("reasoningTokens", "reasoningTokens"),
            ):
                value = record.get(field)
                if isinstance(value, (int, float)):
                    totals[target] += int(value)
            input_tokens = record.get("inputTokens")
            if isinstance(input_tokens, int):
                if totals["initialInputTokens"] is None:
                    totals["initialInputTokens"] = input_tokens
                totals["peakInputTokens"] = max(totals["peakInputTokens"], input_tokens)
            max_prompt = record.get("maxPromptTokens")
            if isinstance(max_prompt, int):
                totals["maxPromptTokens"] = max(totals["maxPromptTokens"], max_prompt)

    for totals in usage.values():
        totals["nonCachedInputTokens"] = totals["inputTokens"] - totals["cacheReadTokens"]

    report = {
        "contract": "copilot-session-telemetry-v1",
        "source": str(args.events),
        "sessionId": args.session_id,
        "elapsedMs": elapsed_ms(first_user, last_event),
        "uniqueUsageRecords": len(usage_ids),
        "providerModel": usage,
        "skillInvocations": skill_calls,
        "agentCount": len(agent_ids),
        "nativeToolCalls": tool_counts,
        "toolFailureCount": len(tool_failures),
    }

    text = json.dumps(report, ensure_ascii=False, indent=2) + "\n"
    if args.output:
        args.output.parent.mkdir(parents=True, exist_ok=True)
        args.output.write_text(text, encoding="utf-8")
    else:
        print(text, end="")


if __name__ == "__main__":
    main()
