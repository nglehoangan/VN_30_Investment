"""Read-only snapshot verification from repository root. No dispatch."""
import hashlib
import json
from pathlib import Path

from tools.maintenance.retained_context import shared_blockers
from tools.scoring import vn30_uto

here = Path(__file__).parent
snapshot = json.loads((here / "RELEASE.json").read_bytes())
for path, expected in snapshot["files"].items():
    if hashlib.sha256(Path(path).read_bytes()).hexdigest() != expected:
        raise SystemExit("Refresh changed dependency " + path)
queue = json.loads(Path(snapshot["queue"]).read_bytes())
groups = shared_blockers(queue)
continuation = json.loads((here / "continuation.json").read_bytes())
if (groups != json.loads((here.parent / "shared-blockers.json").read_bytes())
        or continuation["order"] != [r["ticker"] for r in queue["results"]]
        or len(set(continuation["order"])) != 24
        or sum(len(r["receipts"]) for r in queue["results"]) != 321):
    raise SystemExit("Refresh queue metadata")
sg = json.loads(Path(snapshot["sg"]).read_bytes())
if vn30_uto.sg01.candidate(sg["identity"]) != sg:
    raise SystemExit("Native successor drift")
print("Snapshot matched. No dispatch.", [(g["operation"], g["code"], len(g["tickers"])) for g in groups["groups"]])
