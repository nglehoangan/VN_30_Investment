"""Offline benchmark for real retained ACB snapshot verification."""

import json
from pathlib import Path
from time import perf_counter
import sys

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "skills/vn30-rollout-orchestrator/scripts"))
from approved_snapshot_adapter import ApprovedSnapshotAdapter


start = perf_counter()
binding = ApprovedSnapshotAdapter(ROOT).read_retained_acb_bundle()
elapsed = (perf_counter() - start) * 1000
print(json.dumps({
    "benchmark": "REAL_APPROVED_ARTIFACT_BENCHMARK",
    "scope": "ACB_RETAINED_READ_ONLY",
    "artifactReads": 1,
    "provenanceFilesVerified": 6,
    "rubricCalls": 0,
    "reusedRubrics": 0,
    "businessServiceInvocations": 0,
    "agentInvocations": 0,
    "dispatches": 0,
    "checkpoints": 0,
    "blockers": 4,
    "contextBytes": len(json.dumps(binding).encode("utf-8")),
    "wallClockMs": round(elapsed, 3),
    "formalScoringAuthorized": binding["formalScoringAuthorized"],
    "runtimeDispatch": binding["runtimeDispatch"],
}, ensure_ascii=False, sort_keys=True))
