#!/usr/bin/env python3
"""Deterministic one-pass recovery of known metric values from retained JSON."""

import argparse
import hashlib
import json
import re
from pathlib import Path


VN30 = (
    "ACB","BID","BSR","CTG","FPT","GAS","GVR","HDB","HPG","LPB","MBB","MCH","MSN","MWG",
    "SAB","SHB","SSB","SSI","STB","TCB","TCX","VCB","VHM","VIB","VIC","VJC","VNM","VPB","VPL","VRE",
)

METRIC_KEYWORDS = (
    "ROE","ROA","ROIC","REVENUE_CAGR","EPS_CAGR","FCF","DEBT","NIM","CASA","NPL","CAR","CET1",
    "COST_OF_EQUITY","P/E","P_B","PB","FAIR_VALUE","MARGIN_OF_SAFETY","MOS",
)

NUMBER = re.compile(r"^-?(?:0|[1-9][0-9]*)(?:\.[0-9]+)?(?:[eE][+-]?[0-9]+)?$")


def sha256(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as stream:
        for chunk in iter(lambda: stream.read(1024 * 1024), b""):
            h.update(chunk)
    return h.hexdigest()


def classify(path: Path, text: str) -> str:
    lower = (path.as_posix() + " " + text[:200000]).lower()
    if any(token in lower for token in ("candidate","provisional","draft","rehearsal","retry","interrupted","checkpoint")):
        return "PROVISIONAL"
    if any(token in lower for token in ("blocked","conflict","unresolved","unverified")):
        return "CONFLICT_BLOCKED"
    if any(token in lower for token in ("accepted","owner-approved","approved","published","production closure","registered")):
        return "ACCEPTED"
    return "HISTORICAL_RESEARCH"


def walk(value, path="$"):
    if isinstance(value, dict):
        for key, child in value.items():
            yield f"{path}/{key}", key, child
            yield from walk(child, f"{path}/{key}")
    elif isinstance(value, list):
        for index, child in enumerate(value):
            yield f"{path}/{index}", str(index), child
            yield from walk(child, f"{path}/{index}")


def metric_candidates(value):
    out = []
    for pointer, key, child in walk(value):
        upper = str(key).upper()
        if not any(token in upper for token in METRIC_KEYWORDS):
            continue
        if isinstance(child, (str, int, float)) and isinstance(child, str) and not NUMBER.match(child):
            continue
        if isinstance(child, (str, int, float)):
            out.append({"pointer": pointer, "key": key, "value": child})
    return out


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--root", default=".")
    parser.add_argument("--output", required=True)
    args = parser.parse_args()
    root = Path(args.root).resolve()
    output = root / args.output
    issuers = [{"ticker": ticker, "candidateCount": 0, "candidates": []} for ticker in VN30]
    issuer_map = {ticker: index for index, ticker in enumerate(VN30)}

    for path in sorted(root.rglob("*.json"), key=lambda p: p.as_posix()):
        if any(part in {".git",".pnpm","node_modules",".next",".agents","data/.vitest-fixtures"} for part in path.parts):
            continue
        try:
            data = path.read_bytes()
            text = data.decode("utf-8", errors="replace")
        except OSError:
            continue
        found = [ticker for ticker in VN30 if ticker in text]
        if not found:
            continue
        try:
            parsed = json.loads(text)
        except json.JSONDecodeError:
            continue
        candidates = metric_candidates(parsed)
        if not candidates:
            continue
        source = path.relative_to(root).as_posix()
        source_hash = sha256(path)
        status = classify(path, text)
        for ticker in found:
            bucket = issuers[issuer_map[ticker]]
            seen = {(item["source"],item["pointer"],str(item["value"]),str(item["key"])) for item in bucket["candidates"]}
            for candidate in candidates:
                identity = (source,candidate["pointer"],str(candidate["value"]),str(candidate["key"]))
                if identity in seen:
                    continue
                seen.add(identity)
                bucket["candidates"].append({
                    **candidate,
                    "source": source,
                    "sourceHash": source_hash,
                    "status": status,
                })
                bucket["candidateCount"] = len(bucket["candidates"])

    manifest = {
        "contract": "vn30-historical-metric-recovery-v1",
        "countingRule": "JSON pointer candidates only; aggregate rubric/score totals excluded",
        "issuers": issuers,
    }
    output.parent.mkdir(parents=True, exist_ok=True)
    output.write_text(json.dumps(manifest, ensure_ascii=False, sort_keys=True, indent=2) + "\n", encoding="utf-8", newline="\n")
    print(json.dumps({
        "output": str(output),
        "outputSha256": sha256(output),
        "candidateCount": sum(item["candidateCount"] for item in issuers),
        "accepted": sum(1 for item in issuers for candidate in item["candidates"] if candidate["status"] == "ACCEPTED"),
        "historicalResearch": sum(1 for item in issuers for candidate in item["candidates"] if candidate["status"] == "HISTORICAL_RESEARCH"),
        "provisional": sum(1 for item in issuers for candidate in item["candidates"] if candidate["status"] == "PROVISIONAL"),
        "conflictBlocked": sum(1 for item in issuers for candidate in item["candidates"] if candidate["status"] == "CONFLICT_BLOCKED"),
    }, ensure_ascii=False, sort_keys=True))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
