# Repository agent instructions

<!-- BEGIN:nextjs-agent-rules -->

# This is NOT the Next.js you know

This version has breaking changes — APIs, conventions, and file structure may all differ from your training data. Read the relevant guide in `node_modules/next/dist/docs/` (resolved from this file's directory; in monorepos the `next` package may not be visible from the repo root) before writing any code. Heed deprecation notices.

This block is written and re-added by `next dev` — verify at `node_modules/next/dist/server/lib/generate-agent-files.js`. Removing it from a diff only re-creates the uncommitted change; committing it with your work keeps the tree clean.

<!-- END:nextjs-agent-rules -->

## Required framework behavior

- This repository is not the Next.js version assumed from training data. Before Next.js code changes, read the matching guide under `node_modules/next/dist/docs/`.
- Preserve unrelated worktree changes. Do not reset, restore, normalize line endings, or delete files outside the explicit task scope.
- For each task, use the smallest existing test, validator, or replay that covers the behavior. Add tests only for new or fixed behavior.
- Store exact bytes and provenance; never infer missing authority, dates, receipts, units, or source identity.

## VN30 single-ticker rules

- Every ticker-processing skill accepts exactly one ticker, one explicit cutoff, and a pinned universe. Reject `ALL`, wildcards, arrays, joins, or repeated ticker arguments.
- Universe inventory/readiness may be read-only. Scoring uses only `skills/vn30-rollout-orchestrator/SKILL.md` and the five steps in `config/vn30-workflow.json`. Use the approved shared release and one pinned ticker per invocation. Historical workflow commands are archival.
- Use `skills/vn30-rollout-orchestrator/references/single-ticker-contract.md` and the pinned universe.
- Financial assessment starts with `docs/03 SCORING/FINANCIAL_REPORTING_BASELINE_AND_INCREMENTAL_SCORING.md` / FR01-FR12.
- Research, accepted partial research, or an isolated replay grants no formal scoring, admission, grant, production, publication, ranking, trading, allocation, or ledger authority.
- A later source or market observation is a reassessment signal, not automatic admission or a formal score.

## Existing skill routing

- Comprehensive S1-S5 assessment: `skills/equity-s1-s5-assessment/SKILL.md`
- Incremental successor: `skills/vn30-incremental-scoring/SKILL.md`
- One-ticker evidence closure: `skills/vn30-evidence-coverage-closure/SKILL.md`
- Publication/retention handoff: `skills/vn30-scoring-publication-hygiene/SKILL.md`
- CafeF raw-close history: `skills/fetch-cafef-price-history/SKILL.md`
- Vietstock dividend and action PDFs: `skills/fetch-vietstock-dividend-pdfs/SKILL.md`
- S4 market/action review: `skills/vn30-market-price-corporate-actions/SKILL.md`
- PDF lookup/extraction: `skills/read-pdf-json-first/SKILL.md`

Load the specific skill only for the active task. Do not invoke the full VN30 scoring catalog for ordinary code or documentation work.

## Source and evidence policy

- Prefer retained JSON and existing extracted evidence before fresh extraction. Download only when the required PDF is absent.
- For Vietstock-only financial documents, use `finance.vietstock.vn` and `static2.vietstock.vn`; preserve actual retrieval time, URL, HTTP status, publication evidence, source hash, period, scope, revision, and unit.
- A mirror listing/PDF is not an issuer-native receipt. It may qualify mirror publication evidence only after the existing admission rules are satisfied.
- Preserve original line endings and exact bytes. Do not normalize CRLF/LF to satisfy hashes.
- Distinguish raw close, adjusted close, economic date, knowledge date, publication date, and effective action date.
- Owner policy: use CafeF `GiaDongCua`, not `GiaDieuChinh`, for raw-close calculations. Missing evidence means `NOT_QUALIFIED`, not zero or fallback.
- For financial-report values, preserve declared units and lossless decimal strings. Missing, unreadable, null, and zero remain distinct.
- For share-count carry-forward, require qualified no-change evidence and review effective issuance/cancellation/stock-dividend/split/treasury events. Unresolved coverage blocks automatic carry-forward.

Canonical references:

- [FR01-FR12](docs/03%20SCORING/FINANCIAL_REPORTING_BASELINE_AND_INCREMENTAL_SCORING.md)
- [CafeF raw-close policy](docs/fundamental-data-engine/CAFEF_RAW_CLOSE_ONLY_POLICY.md)
- [CafeF standing admission](docs/fundamental-data-engine/cafef-standing-source/2026-11-12/SOURCE_POLICY_AUTHORIZATION.json)
- [Vietstock-only policy](docs/fundamental-data-engine/VIETSTOCK_ONLY_SOURCE_POLICY.md)
- [Owner source confirmation](docs/03%20SCORING/M3_M4_OWNER_SOURCE_CONFIRMATION_2026-11-16.md)
- [VN30 membership review reference](docs/02%20DATABASE/VN30_REVIEW_CYCLE_REFERENCE.md)

## Admission and database boundaries

- Normal financial intake is governed by the standing authority and existing admission validators. Exact owner/reviewer signatures and registered executable pins are required only for formal authority.
- Candidate, rehearsal, mirror clock, independent review, and source mapping artifacts do not grant formal admission.
- Do not create a substitute production database. Live and disposable database operations must remain explicitly separated.
- Before database-backed work, verify the exact ticker, security ID, cutoff, universe, sector, scope, dataset hash, source receipt, and consumer binding.
- Preserved data, ledgers, scores, and publications are immutable unless the task explicitly authorized a specific successor.

## Resolved personal-account scope

The owner has already resolved the following values and must not ask for confirmation again:

- TCB: 150 shares consist of 100 available plus 50 `stockDividend` pending.
- MWG dividend: the owner-confirmed 95,000 VND receipt is already included in cash and receivables reconciliation.
- Custody fee: 420 VND is an accrued payable at 2026-10-28 and must not be deducted twice.
- FPT: 220 total shares consist of 200 available plus 20 pending `FPT_WFT`; no additional 20 shares may be added.
- B1/B2/B4/B5 scope is resolved for the dated personal read model, but still separate from ledger posting and production acceptance.

Read the owner record when these facts affect reconciliation:

- [Portfolio owner confirmations](docs/fundamental-data-engine/governance/PORTFOLIO_OWNER_CONFIRMATIONS_2026-10-31.md)
- [B1 evidence](docs/fundamental-data-engine/evidence/2026-10-28-b1-excel-source-policy/)
- [B2 evidence](docs/fundamental-data-engine/evidence/2026-10-28-b2-cash-excel-screen-review/)
- [B4 evidence](docs/fundamental-data-engine/evidence/2026-10-28-b4-pending-dividend-policy/)
- [B5 evidence](docs/fundamental-data-engine/evidence/2026-10-28-b5-excel-cost-basis/)

Runtime integration also follows [B1-B5 runtime evidence](docs/fundamental-data-engine/evidence/2026-10-28-b1-b5-runtime-integration/). It does not authorize ledger rewrites or M7/B7 production activation.

## Report data and PDF display

- Financial report API presentation uses the existing provider hierarchy: `reports -> report key -> periods -> year/quarter -> variants -> groups -> rows`.
- Keep raw API payloads, request inventory, exact JSON pointers, units, zeros, explicit nulls, missing cells, and source hashes.
- PDF-first selection is allowed only through the existing source-priority implementation and requires explicit period, scope, unit, and caption review.
- The VN30 corpus is not fully visually reviewed; preserve `UNREVIEWED_OCR` limitations where applicable.
- Direct-PDF evidence contains PDF path/page/boxes and native value pointers. Deleted OCR readers are not to be recreated silently during ordinary validation.

Canonical references:

- [Rebuilt data workflow](docs/fundamental-data-engine/REBUILT_DATA_WORKFLOW.md)
- [PDF-first report rule](docs/fundamental-data-engine/PDF_FIRST_REPORT_RULE.md)
- [VN30 readable reports](docs/fundamental-data-engine/VN30_READABLE_REPORTS.md)
- [Direct-PDF migration](docs/fundamental-data-engine/rebuild-2026-10-19/direct-pdf-migration.json)

## Data cleanup boundaries

- Preserve source PDFs, raw API captures, active SQLite database and sidecars, comparison JSON, and current-analysis JSON.
- Retain exact production and replay artifacts. Do not recreate deleted historical work directories or copy historical extracted values as substitutes.
- For package cleanup or artifact removal, use targeted resolved paths and obtain explicit approval for recursive workspace removal.

## Missing evidence reporting

If evidence is insufficient, report:

1. exact document or field type;
2. publisher/source and lookup location;
3. ticker, period, scope, revision, date, and page/table/field;
4. why the field affects the conclusion;
5. retained evidence already available;
6. the exact blocker preventing admission or execution.

Do not request documents already represented in the repository or conflate an unavailable private source with a missing public disclosure.

## B6 and release gates

- Personal-account B1-B5 integration is separate from whole-release acceptance.
- The latest recorded campaign remains NO_GO due to baseline test failures/lint failures and separate acceptance gates.
- A live market/hash fix, isolated test pass, or successful replay does not activate production.
- Independent M7 acceptance and B7 deployment remain separate from research and B6 validation.
