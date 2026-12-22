---
name: vn30-rollout-orchestrator
description: Plan a sequential, authority-bounded VN30 rollout with isolated single-ticker jobs, checkpoints, blockers and retry.
---

# VN30 rollout orchestrator

## Scope

- Accept exactly one ticker per ticker-processing Skill invocation.
- Universe inventory/readiness may be read-only and span the universe.
- Every analysis or dispatch request uses `references/single-ticker-contract.md`, an explicit cutoff and pinned universe version.
- Reject `ALL`, wildcards, arrays, joined symbols and repeated ticker arguments.
- Use concurrency `1`, one store, one store-wide lock and no background worker pool.
- This skill plans and coordinates; it does not perform analysis or grant scoring, deployment or publication authority.

Apply FR01-FR12 at `docs/03 SCORING/FINANCIAL_REPORTING_BASELINE_AND_INCREMENTAL_SCORING.md`.

## Prepare and dispatch

1. Resolve and pin effective universe version before queue creation.
2. Prepare one request per ticker and required skill.
3. Preserve exact ticker, security ID, sector, cutoff, universe, purpose and scope.
4. `plan` persists jobs and invokes zero workers.
5. `status` is read-only.
6. Dispatch `run_next` once, await result, reconcile outcome, then decide next job.
7. Preserve completed, failed and blocked attempts independently.
8. Retry only explicitly or reconcile interrupted effects when idempotence is guaranteed.
9. Bind source/admission/assessment/publication references to actual ticker.
10. A queue completion grants no permission and cannot port acceptance from another ticker.

Planning commands:

```sh
python3 -B skills/vn30-rollout-orchestrator/scripts/runtime.py inventory --universe-version VERSION --reference-date CUTOFF
python3 -B skills/vn30-rollout-orchestrator/scripts/runtime.py prepare --skill SKILL --ticker TICKER --sector SECTOR --reference-date CUTOFF --purpose RETROSPECTIVE_RESEARCH --universe-version VERSION
python3 -B skills/vn30-rollout-orchestrator/scripts/runtime.py plan --requests-json JOBS.json --store STORE --universe-version VERSION
python3 -B skills/vn30-rollout-orchestrator/scripts/runtime.py status --queue-id QUEUE_ID --store STORE --universe-version VERSION
```

Read `references/queue-contract.md` and `references/delegation.md`.

## Execution authority

- An explicit owner run request authorizes the complete in-scope scoring workflow through final candidate/report generation.
- Do not pause for repeated approval of ordinary preparation, evidence review, subject hashes or existing trusted authority.
- Genuinely missing source, signing authority or host capability: complete safe work and return one consolidated blocker.
- Never fabricate evidence, keys, signatures or permissions.
- Trading, ledger posting, deployment and publication remain outside scoring unless separately and explicitly authorized.

## Evidence and publication clocks

Resolve mirror publication clocks before FR planning where the existing Vietstock-only route applies:

- listing/PDF domains: `vietstock.vn`, `static2.vietstock.vn`;
- preserve final URL, HTTP status, retrieval UTC, page metadata, bytes and SHA-256;
- listing `datePublished` or `article:published_time` is the mirror publication clock;
- missing metadata remains unknown;
- mirror receipt is research evidence, not source admission or formal publication authority.

Use `scripts/capture_vietstock_publication_receipts.py` for exactly one ticker and document inventory.

## Queue output

Preserve execution ID, ticker, evidence/checkpoint/blocker, exact inputs, result hash, receipt lineage, authority status and retry/continue decision.

## Runtime boundaries

Fixture execution is isolated synthetic validation only. Without `--fixture`, approved production data/authority is required. Fixture success does not activate production.

## Canonical references

- `references/single-ticker-contract.md`
- `references/queue-contract.md`
- `references/delegation.md`
- `references/mirror-publication-receipts-contract.md`
- `docs/fundamental-data-engine/wp5-bank-v30-release/VN30_SCORING_LIFECYCLE_SIMPLIFICATION_v1.0.md`
- `docs/fundamental-data-engine/wp5-bank-v30-release/PERSONAL_OWNER_MODE.md`
- `docs/fundamental-data-engine/wp5-bank-v30-release/SHARED_PRODUCTION_OPERATOR_WORKFLOW.md`
- `docs/03 SCORING/PUBLIC_DATA_PROXY_SPECIFICATION_23_RUBRICS.md`
- `docs/03 SCORING/WP2_FINANCIAL_HEALTH_AMENDMENT_v1.0.json`
- `docs/03 SCORING/WP2_FINANCIAL_HEALTH_ANALYST_RISK_v1.2.json`
- `docs/03 SCORING/WP3_GROWTH_QUALITY_AMENDMENT_v1.0.json`
- `docs/03 SCORING/WP4_INDUSTRY_COMPETITIVE_POSITION_AMENDMENT_v1.0.json`
- `docs/03 SCORING/WP7_CAPITAL_ALLOCATION_AMENDMENT_v1.1.json`
- `docs/03 SCORING/REASONED_ECONOMIC_JUDGMENT_v1.0.md`

Category and sector details remain in `../equity-s1-s5-assessment/SKILL.md` and approved sector methodology.
