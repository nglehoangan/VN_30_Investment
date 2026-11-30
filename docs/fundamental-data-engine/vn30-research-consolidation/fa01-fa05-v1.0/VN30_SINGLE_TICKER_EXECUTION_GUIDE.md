# Single-ticker execution and readback

```sh
python3 -B tools/scoring/vn30_research_readiness.py --help
python3 -B tools/scoring/vn30_research_readiness.py --ticker FPT --cutoff 2026-11-13 --mode prepare-only --universe-version vn30-20260803-reviewed-20261115
python3 -B tools/scoring/vn30_research_readiness.py --ticker FPT --cutoff 2026-11-13 --mode plan-only --universe-version vn30-20260803-reviewed-20261115
python3 -B tools/scoring/vn30_research_readiness.py --ticker FPT --cutoff 2026-11-13 --mode dry-run --universe-version vn30-20260803-reviewed-20261115
python3 -B tools/scoring/vn30_research_readiness.py --ticker FPT --cutoff 2026-11-13 --mode readback --universe-version vn30-20260803-reviewed-20261115
```

Examples are exact historical fixtures. For another authorized context, replace both ticker and cutoff. If no exact retained context exists, supply the applicable approved sector with the existing enum and verify it against real issuer economics. The case-normalized ticker is still checked against the selected universe. The initial profile's verified membership interval does not extend beyond 15 November 2026.

| Mode | Existing behavior |
|---|---|
| prepare-only | Offline exact scope guard and retained-context disclosure. |
| plan-only | Serial queue plan in temporary storage with 23 route references. |
| dry-run | Same guard and plan with explicit non-scoring counters and route selection. |
| readback | Exact accepted research record, owner receipt and separate official reference; no adapter execution. |
| full-research-assessment | Rejects with RESEARCH_WORKER_NOT_REGISTERED_AND_FUTURE_SCOPE_REQUIRED. |
| incremental-research-assessment | Same explicit rejection; no implicit migration or full fallback. |

Full and incremental values above are implemented denial paths for future mode names. Neither is documented as executable scoring. Existing archived commands are not a general ticker processor. The wrapper has no acquisition, analyst, score mutation, publication or ranking path.
