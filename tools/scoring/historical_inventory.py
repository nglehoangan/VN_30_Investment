#!/usr/bin/env python3
"""Read-only historical evidence inventory for the pinned VN30 universe."""

import argparse
import hashlib
import json
import sqlite3
import sys
from pathlib import Path


VN30 = (
    "ACB", "BID", "BSR", "CTG", "FPT", "GAS", "GVR", "HDB", "HPG", "LPB",
    "MBB", "MCH", "MSN", "MWG", "SAB", "SHB", "SSB", "SSI", "STB", "TCB",
    "TCX", "VCB", "VHM", "VIB", "VIC", "VJC", "VNM", "VPB", "VPL", "VRE",
)
SKIP_PARTS = {".git", ".pnpm", "node_modules", "__pycache__", ".next", ".agents", "data/.vitest-fixtures"}
SCAN_SUFFIXES = {".json", ".jsonl", ".csv", ".tsv", ".txt", ".md", ".sql", ".log", ".py", ".ts", ".tsx", ".mjs", ".pdf"}


def sha256(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as stream:
        for chunk in iter(lambda: stream.read(1024 * 1024), b""):
            h.update(chunk)
    return h.hexdigest()


def classify_artifact(path: Path, data: bytes) -> str:
    text = path.as_posix().lower()
    body = data[:200000].lower()
    if any(token in text for token in ("candidate", "proposal", "draft", "rehearsal", "provisional")):
        return "candidate"
    if any(token in text for token in ("attempt-", "checkpoint", "temp", "scratch", ".cache")):
        return "temporary"
    if any(token in text for token in ("conflict", "blocked", "unresolved", "interrupted", "unverified")):
        return "conflict-blocked"
    if any(token in text for token in ("scorecard", "publication", "closure", "acceptance", "approved")):
        return "historical-only"
    if path.suffix.lower() in {".pdf", ".html", ".log", ".txt"}:
        return "historical-only"
    return "historical-only"


def json_records(path: Path, ticker: str, data: bytes) -> list[dict]:
    if path.suffix.lower() not in {".json", ".jsonl"}:
        return []
    records = []
    try:
        if path.suffix.lower() == ".jsonl":
            parsed = [json.loads(line) for line in data.decode("utf-8", errors="replace").splitlines() if line.strip()]
        else:
            parsed = json.loads(data)
    except (json.JSONDecodeError, UnicodeDecodeError):
        return []
    items = parsed if isinstance(parsed, list) else [parsed]
    for index, item in enumerate(items):
        if not isinstance(item, (dict, list)):
            continue
        encoded = json.dumps(item, ensure_ascii=False, sort_keys=True).encode("utf-8", errors="surrogatepass")
        if ticker.encode("ascii") not in encoded:
            continue
        records.append({
            "path": path.as_posix(),
            "recordIndex": index,
            "sha256": hashlib.sha256(encoded).hexdigest(),
            "classification": classify_artifact(path, encoded),
        })
    return records


def sqlite_inventory(database: Path, ticker: str) -> dict:
    result = {"rows": 0, "tables": []}
    uri = f"file:{database.resolve().as_posix()}?mode=ro"
    with sqlite3.connect(uri, uri=True) as db:
        tables = [row[0] for row in db.execute(
            "SELECT name FROM sqlite_master WHERE type='table' AND name NOT LIKE 'sqlite_%' ORDER BY name"
        )]
        needle = ticker.encode("utf-8")
        for table in tables:
            count = 0
            escaped = '"' + table.replace('"', '""') + '"'
            try:
                for row in db.execute(f"SELECT * FROM {escaped}"):
                    for value in row:
                        if isinstance(value, str) and ticker in value:
                            count += 1
                            break
                        if isinstance(value, bytes) and needle in value:
                            count += 1
                            break
            except sqlite3.DatabaseError:
                continue
            if count:
                result["tables"].append({"name": table, "rows": count})
                result["rows"] += count
    return result


def repository_inventory(root: Path) -> dict[str, list[dict]]:
    matches = {ticker: [] for ticker in VN30}
    records = {ticker: [] for ticker in VN30}
    for path in sorted(root.rglob("*"), key=lambda p: p.as_posix()):
        if not path.is_file() or any(part in SKIP_PARTS for part in path.parts):
            continue
        rel_parts = path.relative_to(root).as_posix()
        if rel_parts.startswith("data/.vitest-fixtures/"):
            continue
        if path.suffix.lower() not in SCAN_SUFFIXES:
            continue
        try:
            data = path.read_bytes()
        except OSError:
            continue
        digest = sha256(path)
        kind = "campaign" if "campaign" in path.as_posix().lower() else \
                "pdf" if path.suffix.lower() == ".pdf" else \
                "json" if path.suffix.lower() in {".json", ".jsonl"} else "repository"
        rel = path.relative_to(root).as_posix()
        for ticker in VN30:
            if ticker.encode("ascii") in data:
                matches[ticker].append({"path": rel, "sha256": digest, "type": kind})
                records[ticker].extend(
                    {"path": rel, **record}
                    for record in json_records(path, ticker, data)
                )
    return {"files": matches, "records": records}


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--cutoff", required=True, help="Economic cutoff YYYY-MM-DD")
    parser.add_argument("--knowledge-time", required=True, help="Knowledge time ISO-8601")
    parser.add_argument("--database", default="data/vn30.sqlite")
    parser.add_argument("--output")
    args = parser.parse_args()

    root = Path.cwd()
    database = root / args.database
    if not database.is_file():
        print(json.dumps({"error": "DATABASE_NOT_FOUND", "path": args.database}), file=sys.stderr)
        return 2

    repository_inventory_result = repository_inventory(root)
    repository_matches = repository_inventory_result["files"]
    repository_records = repository_inventory_result["records"]
    issuers = []
    for ticker in VN30:
        sqlite = sqlite_inventory(database, ticker)
        files = repository_matches[ticker]
        repository = {"files": files, "count": len(files)}
        record_index = repository_records[ticker]
        counts = {name: 0 for name in (
            "migrated", "already-canonical", "duplicate", "historical-only",
            "candidate", "temporary", "conflict-blocked", "not-eligible",
        )}
        counts["historical-only"] = sum(
            1 for record in record_index if record["classification"] == "historical-only"
        )
        counts["candidate"] = sum(
            1 for record in record_index if record["classification"] == "candidate"
        )
        counts["temporary"] = sum(
            1 for record in record_index if record["classification"] == "temporary"
        )
        counts["conflict-blocked"] = sum(
            1 for record in record_index if record["classification"] == "conflict-blocked"
        )
        hashes = [record["sha256"] for record in record_index]
        counts["duplicate"] = len(hashes) - len(set(hashes))
        canonical_tables = {
            "fundamental_derivation", "fundamental_observation",
            "fundamental_normalization", "fundamental_snapshot_run",
            "current_financial_fact", "current_score_artifact",
        }
        counts["already-canonical"] = sum(
            table["rows"] for table in sqlite["tables"]
            if table["name"] in canonical_tables
        )
        issuers.append({
            "ticker": ticker,
            "sqlite": sqlite,
            "repository": repository,
            "recordLevel": {
                "count": len(record_index),
                "records": record_index,
            },
            "reconciliation": counts,
        })

    inventory = {
        "contract": "vn30-historical-inventory-v1",
        "cutoff": args.cutoff,
        "knowledgeTime": args.knowledge_time,
        "universe": {"version": "vn30-20260803-reviewed-20261115", "tickers": list(VN30)},
        "database": {"path": args.database, "sha256": sha256(database)},
        "issuers": issuers,
        "mutations": [],
    }
    text = json.dumps(inventory, ensure_ascii=False, sort_keys=True, indent=2) + "\n"
    if args.output:
        output = root / args.output
        output.parent.mkdir(parents=True, exist_ok=True)
        output.write_text(text, encoding="utf-8", newline="\n")
    else:
        sys.stdout.write(text)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
