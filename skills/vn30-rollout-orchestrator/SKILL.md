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

Run the goal's financial_execution prerequisite automatically for all 23 rubrics.
Resolve the latest eligible annual baseline, reuse verified scores and execute missing assessments under the bound grant.
Process dated changes in order. Prefer qualified current scores including zero, then check historical applicability for gaps.
On resume, verify provenance, expiry and invalidation again. Report exact execution or review dependencies.
Queue completion alone cannot establish economic N/R or authorize closure.

Mandatory lifecycle order:

1. Financial reporting timeline and latest eligible audited annual period.
2. 23-rubric annual baseline assessment or reuse.
3. Chronological interim/reporting and material-event incremental assessment.
4. Final cutoff market refresh and Effective Score assembly.

Cutoff-only dispatch is prohibited. A new request must complete the annual baseline stage before `assess`, `effective_scores`, or final cutoff reassessment. Keep annual baseline, intermediate history, direct current, inherited score and final Effective Score separate.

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

## Resolve prerequisites during goal execution

Use the existing lifecycle controller for one eligible new research goal. Supply
the start of the authorized market/action interval from the dated workpaper
or request. Omit the collection option for retained-only work. Never derive
a no-change interval from the last available quote or a failed manifest.

```sh
python3 -B -m tools.scoring.vn30_lifecycle --mode goal --ticker TICKER --cutoff CUTOFF --universe-version VERSION --target-stage acquire --acquisition-start START --store STORE
```

Later goal stages also visit acquisition independently. Inspect requirements,
reconcile, financial_candidates, market and corporate_actions even if authority
is blocked. Use the exact PDF source hash to locate notes and supplements.
Preserve unresolved variants and review the unit, caption, scope and revision.
Keep new candidates outside existing freezes. A completed acquisition is
limited to its reported scope. Treasury transfer and calendar results cannot
establish exhaustive action coverage or permit share carry-forward.

For each rubric use the registered selector, applicable release and native
order. Check proxy eligibility, alternate binding, historical expiry and
material events. Record each invocation, evidence pin, result and dependency.
Explain every unused route by applicable scope or missing authority. Continue
independent work. If a route is unexecuted, return the execution dependency.
An empty submission, simulated assessment, failed lookup or readiness result
cannot support economic N/R. Use the existing signed review and approval
subjects only when complete. Never reopen an accepted campaign for this check.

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

## Retained maintenance context

By default, after single-ticker preparation, use the bounded [retained context](references/retained-context.md) for analyst and reviewer reads. Before loading a full log, search result, JSON or media file request only the needed fields or its digest. A missing packet does not skip any native stage. Use separate reviewer context, live authorization, expiry and revocation checks.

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

## Capital allocation evidence · research only

For every new authorized research rollout covering CA-DIL, CA-PSV or CA-REINV, use the automatic capital_inputs dependency of goal acquire. The command below is for standalone maintenance only. Never dispatch both for the same window. Resolve START from the first uncovered economic date. Use the same store, pinned version and one ticker. Omit --online for retained-only authority. Supply a new --revision for materially changed input pins. Never run during plan, status, unchanged replay or closed-campaign review.

    python3 -B skills/vn30-rollout-orchestrator/scripts/capital_inputs.py --ticker TICKER --start START --cutoff CUTOFF --universe-version VERSION --store STORE --online

Read each capability receipt even when the inventory completes. Keep conflicting revisions, unknown units, incomplete calendars, category-only treasury results and listing versus outstanding differences visible. Retained OCR and sensitivity replay cannot qualify an economic band or admission. Verify original pages and hashes.
