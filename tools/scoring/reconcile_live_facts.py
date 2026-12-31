#!/usr/bin/env python3
"""Deterministic reconciliation of live current_financial_fact rows."""

import hashlib
import json
import sqlite3
from collections import Counter
from pathlib import Path


ROOT = Path(__file__).resolve().parents[2]
DATABASE = ROOT / "data" / "vn30.sqlite"
REGISTRY = ROOT / "src" / "infrastructure" / "fundamentals" / "canonical-items-v1.json"
OUTPUT = ROOT / "outputs" / "live-fact-reconciliation" / "vn30-2026-12-31.json"


def sha256(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as stream:
        for chunk in iter(lambda: stream.read(1024 * 1024), b""):
            h.update(chunk)
    return h.hexdigest()


def main() -> int:
    registry = json.loads(REGISTRY.read_text(encoding="utf-8"))
    canonical = {item["itemId"] for item in registry["items"]}
    bank_prefix = {
        "BANK_", "REPORTED_ROE", "REPORTED_ROA", "REPORTED_ROIC",
    }
    conn = sqlite3.connect(f"file:{DATABASE}?mode=ro", uri=True)
    rows = conn.execute("SELECT id, body, body_hash FROM current_financial_fact").fetchall()
    records = []
    seen = set()

    for fact_id, body_text, body_hash in rows:
        body = json.loads(body_text)
        ticker = body["ticker"]
        item = body["itemId"]
        period = body["period"]
        scope = body["scope"]
        identity = (ticker, item, period["start"], period["end"], scope)
        duplicate = identity in seen
        seen.add(identity)

        if duplicate:
            status = "DUPLICATE"
        elif item in canonical:
            status = "DIRECTLY_MIGRATABLE"
        elif item.startswith(tuple(bank_prefix)):
            status = "QUALIFICATION_REQUIRED"
        else:
            status = "QUALIFICATION_REQUIRED"

        records.append({
            "id": fact_id,
            "ticker": ticker,
            "itemId": item,
            "period": period,
            "scope": scope,
            "value": body.get("value"),
            "vintage": body.get("vintage"),
            "sourceHash": body.get("rawHash") or body.get("raw", {}).get("sha256"),
            "status": status,
        })
    conn.close()

    counts = Counter(record["status"] for record in records)
    ticker_counts = {}
    for record in records:
        ticker_counts.setdefault(record["ticker"], Counter())[record["status"]] += 1

    manifest = {
        "contract": "vn30-live-fact-reconciliation-v1",
        "database": str(DATABASE.relative_to(ROOT)).replace("\\", "/"),
        "databaseSha256": sha256(DATABASE),
        "total": len(records),
        "counts": dict(sorted(counts.items())),
        "tickerCounts": {key: dict(sorted(value.items())) for key, value in sorted(ticker_counts.items())},
        "records": records,
    }
    OUTPUT.parent.mkdir(parents=True, exist_ok=True)
    text = json.dumps(manifest, ensure_ascii=False, sort_keys=True, indent=2) + "\n"
    OUTPUT.write_text(text, encoding="utf-8", newline="\n")
    print(json.dumps({"output": str(OUTPUT), "outputSha256": sha256(OUTPUT), "total": len(records), "counts": manifest["counts"]}, sort_keys=True))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
