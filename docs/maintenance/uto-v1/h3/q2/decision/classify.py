"""Classify retained entries by primary responsibility, without importing them."""
import hashlib
import json
from pathlib import Path
import re

D = Path(__file__).resolve().parent
raw = (D.parent/"RUNTIME_CANDIDATE.json").read_bytes()
assert hashlib.sha256(raw).hexdigest() == "86d4485f7736113280bf8b4e1e319bbcc7364983da45a89187889821284cf8d0"
files = json.loads(raw)["files"]
assert len(files) == 362


def classify(p):
    if p.startswith(("tests/", "outputs/", "src/ui/", "src/infrastructure/db/generated/")) or p.endswith(
            ("__init__.py", "fixture.py", ".md", "q2_audit.py")):
        return "tests_documentation_unrelated"
    if p.endswith((".json",".yaml",".txt")) or "/config/" in p or p.startswith("next.config"):
        return "data_configuration"
    if re.search(r"consumption|witness|native_lock|platform_lock|/repositories/|/db/|post-commit|publication|snapshot_release|delegation_operator|shared_production|campaign_retention|/control.py|/checkpoint/", p):
        return "protected_state_mutation"
    if re.search(r"approved_snapshot_adapter|wp5_bank_host|annual_reassessment|wr01_compatibility|validate_wr01|current-source|authority|admission|approval|delegat|registration|review|personal_owner|personal_host|standing_research|sg01|/h3/|registry|common.py|membership_lifecycle|uto_h2|/agent/|/artifact/|/exact-json|/snapshot-hash|/errors/",p):
        return "authority_sensitive"
    if re.search(r"uto_vcb|user_snapshot_successor|tcbs-pipeline|incremental.py|worker|_native|/ports/|^app/|_release|/runtime|vn30_uto.py|lifecycle|handoff|vn30_goal|vn30_score.py|personal_stages|/workflow|/application/",p):
        return "native_dispatch"
    return "research_economic"


groups = {}
for name, digest in sorted(files.items()):
    groups.setdefault(classify(name), {})[name] = digest
assert sum(map(len, groups.values())) == 362 and len(groups) == 6
payload = {"purpose":"Primary role only. No class waives transitive code or data validation.",
           "groups":groups,"coreFromInventory":["tools/scoring/h3/Guard.swift","tools/scoring/h3/Q2.swift"],
           "newCore":["tools/scoring/h3/DecisionBoundary.swift"]}
out = json.dumps(payload,sort_keys=True,indent=2)+"\n"
target = D/"CLASSIFICATION.json"
if target.exists():
    if target.read_text()!=out:
        raise SystemExit("CLASSIFICATION_DRIFT")
else:
    target.open("x").write(out)
print({k:len(v) for k,v in groups.items()})
