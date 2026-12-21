---
name: vn30-rollout-orchestrator
description: Plan a versioned VN30 rollout and coordinate exactly one ticker Skill invocation at a time, with isolated checkpoints, blockers and safe retry. Also supports read-only universe inventory/readiness. Does not perform analysis itself or authorize scoring, deployment or publication.
---

# Sequential VN30 rollout

For all prospective full scoring assessments apply the mandatory [FR01–FR12 financial reporting baseline and incremental scoring](../../docs/03%20SCORING/FINANCIAL_REPORTING_BASELINE_AND_INCREMENTAL_SCORING.md). Keep scoped diagnostics and exact retained replays under their existing contracts.

## Owner run authorization — 2026-12-17

An explicit owner request to run scoring for one ticker and cutoff authorizes the complete in-scope scoring workflow through its final result. Do not pause for repeated owner approvals for routine preparation, evidence review, independent agent review, exact-subject/hash creation, native pin registration, grant discovery, scoring, or readback. Agents own these steps and must retain their normal checkpoints and audit evidence; an independent reviewer agent must be distinct from the analyst execution and may not approve its own work.

Keep the requested ticker, cutoff, pinned universe, approved methodology and scoring purpose fixed. Resolve ordinary blockers using retained evidence, approved routes and existing trusted services. If an indispensable external source, trusted signing authority or host capability is genuinely unavailable, finish all safe independent work and report one consolidated blocker with the precise missing dependency; do not manufacture evidence, keys, signatures or permissions and do not ask the owner to approve the same run again.

Deliver the complete score candidate and one consolidated final report for the owner's review. A scoring-run request does not authorize broker orders, ledger postings, deployment or publication outside the exact requested scoring scope.

### Vietstock mirror publication-clock stage

For a VCB or another VN30 ticker, resolve report publication clocks through the approved Vietstock-only source route before FR baseline planning. The stage is automatic in the in-scope scoring workflow; it must not be reported as a repeated owner blocker when the listing and attachment are available.

Use `scripts/capture_vietstock_publication_receipts.py` with exactly one ticker and one JSON document inventory:

```sh
py -3 -B skills/vn30-rollout-orchestrator/scripts/capture_vietstock_publication_receipts.py \
  --ticker VCB --cutoff 2026-11-30 --sector BANK \
  --universe-version vn30-20260803-lifecycle-20261130 \
  --documents-json <VCB_DOCUMENTS.json> \
  --output outputs/vn30-rollout/acceptance/vcb-2026-11-30/VCB_MIRROR_PUBLICATION_RECEIPT.json
```

The inventory contains one row per report with `period`, `periodEnd`, `scope`, `revision`, `listingUrl`, and `pdfUrl`. The script:

1. prepares the exact one-ticker context and pins the universe;
2. accepts publication listings only under `vietstock.vn` and PDF attachments only under `static2.vietstock.vn`;
3. captures HTTP 200, final URL, retrieval UTC, listing page metadata, PDF bytes, page count and SHA-256;
4. keeps separate listing attachments and retained mirror bytes when hashes differ;
5. emits `vn30-mirror-publication-receipts-v1` as mirror-research-only evidence.

Listing `datePublished`/`article:published_time` is the mirror publication clock. The day in a PDF signature, period end or listing attachment name is not publication-clock evidence. Missing HTML metadata remains `null`; do not infer a date from period end or a PDF filename.

This stage does not admit the document, approve formal scoring or publication, or replace an issuer-native source where a separate formal admission rule requires it. It removes the routine blocker by constructing the exact mirror receipt and running the existing FR disclosure-index/chronology planner. Native issuer receipt is optional corroboration for this mirror-clock route, not an owner prompt loop.

### Goal and harness filename standard

Goal receipts and goal folders must use bounded canonical names. Never generate or retain a 64-character digest filename or a combined dependency/result filename.

- Goal folder: `SHA-256(identity)[:16]`, exactly 16 characters.
- Normal goal journal: `SHA-256(operation inputs)[:16].json`, exactly 21 characters.
- Refresh journal: `r-SHA-256(result)[:16].json`, exactly 19 characters.

Full SHA-256 values belong inside receipt fields such as `resultHash`, `sha256`, source pins and result lineage. They are not path components.

On reuse or migration, verify `receipt.inputs`, `receipt.resultHash == SHA-256(receipt.result)`, and exact content identity before renaming or moving. Preserve both legacy and short copies only while conflict review is unresolved; do not overwrite a conflicting receipt. Remove a legacy copy only after the short target verifies. Migration changes storage names only and must not alter identity, evidence, operation result or authority.

Use for a requested list/universe rollout, not as a batch argument to a ticker-processing Skill. Existing corpus rebuilders, PDF queues and portfolio/DCA workflows are not substitutes for this execution queue.

Read [single-ticker contract](references/single-ticker-contract.md) for invocation and identity rules; read [queue contract](references/queue-contract.md) for dispatch, persistence and recovery. Reuse the existing execution Skills and their fetching, sector analysis, valuation and admission logic. Structural N/R remediation is a read-only research stage with its own prepared identity.

1. Resolve the centrally qualified period with `--universe-version effective` on Prepare or inventory, then pin the returned explicit version for the queue and replay. Use the shared event register for quarterly updates, exceptions, identity and rule changes. A new cutoff within qualified coverage uses the same version and triggers no ticker-level search or approval.
2. Read-only inventory may examine every constituent. Membership eligibility is not proof of financial readiness, source admission, analyst approval or PIT availability.
3. Prepare one request per eligible ticker and required Skill. Reject ALL, wildcard, lists or repeated ticker values at the Skill boundary. A queue may contain multiple **individually validated requests**, never a multi-ticker invocation. Use one Skill stage per queue; distinct stages get distinct execution IDs/queues.
4. Keep `concurrency=1`, one configured store per repository and the store-wide execution lock. Dispatch `run_next` once, await its result, then decide whether to dispatch the next job. No background spawning, worker pool or implicit live adapters.
5. Preserve completed results; retain each failed/blocked attempt and continue independent eligible jobs. Retry a failed ticker only explicitly. Interrupted/ambiguous effects require reconciliation unless the trusted host adapter guarantees idempotence for the same operation key.
6. Bind source/admission/assessment/deployment/publication references to the actual ticker. A shared standing-provider policy can be referenced within its approved scope, but VNM observations, share decisions, assessments or publication permissions cannot authorize another ticker. The queue grants no permissions, including when a worker finishes successfully.

CLI examples (planning only):

```sh
python3 -B skills/vn30-rollout-orchestrator/scripts/runtime.py inventory \
  --universe-version vn30-20260803-reviewed-20261115 --reference-date 2026-10-30
python3 -B skills/vn30-rollout-orchestrator/scripts/runtime.py prepare \
  --skill equity-s1-s5-assessment --ticker VNM --sector INDUSTRIAL \
  --reference-date 2026-10-30 --purpose RETROSPECTIVE_RESEARCH \
  --universe-version vn30-20260803-reviewed-20261115
```

`plan --requests-json <explicit-jobs.json> --store <review-store> --universe-version <version>` persists a queue but invokes zero workers. `status --queue-id <id> --store <same-store> --universe-version <version>` is read-only. The queue CLI handles planning. Current v2 proposal and signed review operations use the existing [campaign assessment command](../equity-s1-s5-assessment/references/contract.md#bổ-sung-bằng-chứng-trong-quá-trình-đánh-giá). Formal release operations retain their separate entry points and authority.

## Standard executable runtime prompt

Use the normal isolated runtime entrypoint for technical acceptance:

```sh
python3 -B tools/phase-f3/runtime_entrypoint.py --function formal_scoring --fixture --scenario initial
python3 -B tools/phase-f3/runtime_entrypoint.py --function ranking --fixture --scenario unchanged
python3 -B tools/phase-f3/runtime_entrypoint.py --function decision --fixture --scenario initial
python3 -B tools/phase-f3/runtime_entrypoint.py --function portfolio_review --fixture --scenario initial
python3 -B tools/phase-f3/runtime_entrypoint.py --function dca_review --fixture --scenario initial
python3 -B tools/phase-f3/runtime_entrypoint.py --function post_trade_reconciliation --fixture --scenario initial
```

Supported scenarios: `initial`, `unchanged`, `price`, `financial`, `methodology`, `evidence_expiry`, `resume`, `retry`.
`--fixture` is isolated synthetic validation only. Without `--fixture`, the entrypoint blocks before service dispatch because approved production data/authority is absent.
The entrypoint invokes the standalone Node/tsx bridge and existing application/domain engines; it does not require Vitest, production SQLite or test-runner output.

The VNM command above is a historical example. Bind the actual ticker, cutoff and eligible sector for a new request.

Keep sector-specific M3/M4 rules in `equity-s1-s5-assessment`; no VNM assumptions or industrial formula defaults. An independent agent performs the required substantive review during the authorized run. Return the final result for owner review; do not interrupt the run for routine intermediate approvals.

## Delegation mode

Default new prompts to `delegation auto` and `resume yes`. Use the [delegation contract](references/delegation.md) with the qualified lifecycle service. Continue eligible preparation and direct-authority work when discovery cannot select a grant. Agents should create and validate exact run subjects and internal pins without asking the owner to approve each record. If trusted signing/host authority cannot be resolved from existing provisioned trust, report that once in the final consolidated blocker; never simulate an owner signature.

## Shared production trust and release

Use the [five-stage VN30 lifecycle](../../docs/fundamental-data-engine/wp5-bank-v30-release/VN30_SCORING_LIFECYCLE_SIMPLIFICATION_v1.0.md) for the user-facing workflow, consolidated final approval and resume boundaries. Preserve exact historical pins.

For an explicitly enrolled local Mac, follow the [Personal Owner Mode procedure](../../docs/fundamental-data-engine/wp5-bank-v30-release/PERSONAL_OWNER_MODE.md). Use an exact Owner-attested substantive review only for the rubrics it actually covers.

Use the [one-time host enrollment and issuer-specific release workflow](../../docs/fundamental-data-engine/wp5-bank-v30-release/SHARED_PRODUCTION_OPERATOR_WORKFLOW.md). The operator provisions the trusted store, executor, Owner trust, independent reviewer and FR issuer once for their qualified scope. A shared signed trust document does not replace per-assessment proposal authorization, a signed reviewer decision, a trusted FR receipt, Company destination authority or the separate publication grant. Resume the existing single-ticker lifecycle with the same cutoff and bound identity. Use the shared signed intake and FR dispatcher only after exact release approval and host registration. Preserve historical pins and application publication history.

## Public-data assessment routes

Route each separately prepared ticker through the common 23-rubric public-data workflow before scheduling evidence improvement. Record the selected route and stop reason in the ticker checkpoint. Follow the [Approved Baseline v1.0 and stopping rules](../../docs/03%20SCORING/PUBLIC_DATA_PROXY_SPECIFICATION_23_RUBRICS.md#evidence-discovery-workflow-and-stopping-rule).

## Governed category rollout

Category execution parameters use one ticker with `category`, `cutoff`, `methodologyVersion`, `priorAcceptedCategories` and `executionScope`. Resolve the cutoff and category from the approved candidate. Preserve prior accepted categories on identical inputs.

In the existing single-ticker queue, verify approved methodology and sufficiency, execute annual and incremental assessment and resolve Effective Scores, then construct the candidate and bind Prepare → Adoption → Preflight → Scoring. Aggregate by category and verify downstream consumption, regression and closure. Other unimplemented categories stay outside the rollout scope with no invented topics or points.

[Approved Financial Health baseline](../../docs/03%20SCORING/WP2_FINANCIAL_HEALTH_AMENDMENT_v1.0.json)

### Approved Financial Health A/B routes

Carry the versioned FH-LIQ/FH-STRESS route qualifiers and ceilings through Prepare, Adoption, Preflight and Scoring in one serial research queue. Keep accepted prior categories immutable.

For FH-LIQ and FH-STRESS, apply the [approved v1.2 amendment](../../docs/03%20SCORING/WP2_FINANCIAL_HEALTH_ANALYST_RISK_v1.2.json) to one ticker and the requested Financial Health periods. Method B retains the canonical direct bands and takes priority. For eligible detail gaps, Method A assesses a distinct public-data risk profile, capped at 3/4 for FH-LIQ and 4/5 for FH-STRESS. Reuse the qualified source-bound financial product and sector normalization, including bank and property conventions. Preserve observed facts, calculations, estimates and scenario assumptions separately. Avoid repeat discovery.

Record an explicit analyst band or N/R before validation, with evidence for the selected conclusion, adjacent-band rationale, counterevidence disposition and limitations. Review whether each unresolved dependency affects that band. Never infer points from a ratio or treat unverified resources or actions as certain. Record the five confidence dimensions independently of points, and enforce the existing freshness, invalidation and historical eligibility checks. Carry method and band semantics through research consumers with no formal gate credit or assumed cross-route cardinal equivalence. Keep genuine N/R distinct from outside scope.

[Historical v1.1 replay contract](../../docs/03%20SCORING/WP2_FINANCIAL_HEALTH_DUAL_ROUTE_v1.1.json)


### Approved Growth Quality research routes

For one ticker and an eligible cutoff, apply the [WP3 Growth Quality baseline](../../docs/03%20SCORING/WP3_GROWTH_QUALITY_AMENDMENT_v1.0.json). Use B first for History and Forward, and Direct → unchanged PX02 → Capital Productivity Profile for Incremental. Method A uses route-specific bands capped at 4/5, 4/5 and 3/5 respectively. Record proposals before validation and preserve sector normalization, confidence, counterevidence, method identity and research-only authority. Preserve the separate economic channels and mixed-route comparability limits.

Accept ticker, GQ category, cutoff, methodology, route and scope in the serial research workflow. Bind accepted predecessor categories and retain exact Prepare, Adoption, Preflight and Scoring results before analytical aggregation.


### Approved Industry & Competitive Position research routes

Apply the [WP4 baseline](../../docs/03%20SCORING/WP4_INDUSTRY_COMPETITIVE_POSITION_AMENDMENT_v1.0.json) for one ticker, a pinned cutoff and sector. Use Direct before Public Industry Structure or Cycle Exposure. Competitive Position uses Direct → unchanged PX03 → Competitive Capability. Method A ceilings are 3/4, 3/4 and 1/2. Preserve canonical bands, sector normalization, source eligibility, counterevidence and confidence. Qualify evidence ownership against accepted BQ, FH and GQ. Keep shared observations distinct from independent corroboration and research separate from formal gates.

Bind accepted predecessor categories for a single ticker and an approved IC candidate. Preserve route eligibility, evidence ownership and approved Effective Scores through Prepare, Adoption, Preflight, Scoring and analytical aggregation.


### WP5 valuation research

For prospective BANK WP5 after exact signed v3.0 activation, resolve the version once during Prepare and submit only that executable to the existing single-ticker native runner through FR baseline, affected disclosures and final market refresh. A blocked v3.0 rubric stays in the v3.0 checkpoint with its exact reason. Do not dispatch it to an earlier WP5 executable. Historical replay binds the original executable. Non-BANK resolves its own approved sector route. Before activation, perform v3.0 work only in the exact isolated [research scope](../../docs/03%20SCORING/WP5_ANALYST_FORECAST_METHODOLOGY_v3.0.md). The staged release preflight does not grant active authority.

Use the [single WP5 public information and forecast policy](../equity-s1-s5-assessment/SKILL.md#wp5-public-information-and-forecast-policy) for valuation methods, input qualification and Analyst judgment. Apply this skill’s existing operational and authorization scope.

### WP6 Risk & Governance research

Use the [assessment skill method and evidence contract](../equity-s1-s5-assessment/SKILL.md#wp6-risk--governance-research) for this research. This skill retains its own operational scope.

### WP7 Capital Allocation Quality research

Use the [assessment skill method and evidence contract](../equity-s1-s5-assessment/SKILL.md#wp7-capital-allocation-quality-research) for this research. This skill retains its own operational scope.

### WP7 v1.1 bounded economic closure

Apply [CA25–CA34](../../docs/03%20SCORING/WP7_CAPITAL_ALLOCATION_AMENDMENT_v1.1.json) for one eligible ticker and sector. Group capital decisions only where deployed resources and observed economic outcomes support attribution. Consider the latest eligible parent cash assessment with a dated subsequent-event review. Keep the original date and direct N/R visible when provisional research carry applies. Distinguish unresolved scope or materiality from proven invalidation. Use event-aligned analyst valuation and benefit materiality with dated facts, economic bounds and share-entitlement reconciliation. Unknown ESOP offsets remain unknown. PX04/PX05, canonical maxima and formal gates continue to apply. Finalize the bounded review with at most one analyst revision.

### Targeted capital-allocation evidence updates

Audit retained materials first and distinguish extracted, unextracted, derivable, unused, missing and nonrequired inputs. Pin the narrow evidence inventory and its availability window. Match project identities and classify outcomes as financial, operational or execution evidence. For ESOP, verify each cohort's terms, KPI, rights, event dates, eligible raw prices and actual gross versus net proceeds. Use human-capital indicators as scoped proxies, calculate reverse benefit thresholds and challenge overlap across annual programmes. Stop after the authorized pass and preserve unaffected Effective Scores, proxy behavior and formal authority.

### Reasoned Economic Judgment v1.0

Bind the REJ methodology, exact data freeze, analyst proposal and reviewed economic disposition to the isolated single-ticker run. The reviewer identifies the challenged conclusion, material defect and effect on the band, with at most one coordinated revision. Only CA-REINV and CA-DIL have approved REJ research band semantics. See the [approved REJ baseline](../../docs/03%20SCORING/REASONED_ECONOMIC_JUDGMENT_v1.0.md).

### Unified research workflow reference

Use existing Prepare and serial planning contracts. A plan, dry-run and readback never imply an installed economic worker or formal authority. [Unified methodology and precedence](../../docs/fundamental-data-engine/vn30-research-consolidation/fa01-fa05-v1.0/VN30_UNIFIED_RESEARCH_METHODOLOGY_v1.0.md) · [Skill responsibility matrix](../../docs/fundamental-data-engine/vn30-research-consolidation/fa01-fa05-v1.0/VN30_SKILL_RESPONSIBILITY_MATRIX.json)

## M1 reasoned risk assessment

Use the single-ticker M1 validator documented below after the analyst packet and freeze are prepared. Keep the actual analyst, independent review, executable validation and separate formal adoption as identifiable checkpoints. [Method and validator command](../../docs/fundamental-data-engine/fpt-m1-reasoned-risk-assessment/v1.0/M1_REASONED_RISK_ASSESSMENT_v1.0.md)

## Company Assessment purpose

A Company Assessment candidate requires the exact trusted Company Assessment Reviewer and scoped executable authority before materialization. M1 PENDING is a disclosed status under the approved purpose. [Separation contract](../../docs/fundamental-data-engine/scoring-investment-eligibility-separation/v1.0/SCORING_INVESTMENT_ELIGIBILITY_SEPARATION_v1.0.md)

## Company Assessment release handoff

For a scoped Company Assessment release, inventory review mode, trusted passes, exact executable identity, SQLite, catalog, reader, UI and investment isolation in one pass. Rehearse on a disposable copy before obtaining exact approval. Use registered ticker scope for materialize, publish and read. [FPT consolidated example](../../docs/fundamental-data-engine/fpt-consolidated-blocker-resolution/v1.0/FPT_CONSOLIDATED_BLOCKER_RESOLUTION_FINAL_REPORT.md)

## Prospective reasoned risk and distribution research

For RG-RISK and CA-DIST, keep detailed and existing Method A results ahead of the isolated reasoned fallback. Preserve the full eligible predecessor result even when the fallback suggests more points. Bind the exact prospective research scope, dated evidence, separate proposal and review, materiality and historical applicability. Unknown exposure and missing disclosures cannot establish safety, harm or discipline. Keep genuine N/R if uncertainty could reverse the band. This candidate starts with isolated BANK validation. Preserve approved issuers and historical hashes, decline automatic rescoring, and escalate material correctness findings to CIO. Formal scoring and publication retain their separate authority requirements. [Methodology precedence v1.1](../../docs/fundamental-data-engine/vn30-research-consolidation/fa01-fa05-v1.0/VN30_METHODOLOGY_PRECEDENCE_AND_CONFLICT_REGISTER_v1.1.md)

## Targeted BANK evidence acquisition

For IC-POS, RG-RISK and CA-DIST, apply the [BANK evidence checklist](../../docs/fundamental-data-engine/acb-three-rubric-evidence/2026-11-30/BANK_TARGETED_EVIDENCE_CHECKLIST.md). Reuse retained documents and comparator definitions, retrieve only eligible missing sources, and resolve extraction gaps before evaluating the economics. Keep registered and outstanding shares separate and distinguish qualified no-event evidence from incomplete coverage. Execute eligible existing routes before using the authorized reasoned research fallback or retaining N/R.

## Public Information Financial Analyst Standard

Apply [PA01–PA05](../../docs/03%20SCORING/PUBLIC_INFORMATION_FINANCIAL_ANALYST_STANDARD_v1.0.json) inside the exact isolated research scope. Use latest eligible public statements and subsequent-event review. For treasury, use the separate documented treasury transfer category with disclosure and cancellation cross-checks. Evaluate whether a remaining gap can reverse the economic band. Keep observable emerging risk separate from actual loss. Preserve detailed, existing Method A and reasoned route priority, confidence, eligible zero and versioned historical carry. Keep formal and publication authority separate.

## BANK RG-RISK freshness-only successor

Use the [isolated successor procedure](../../docs/fundamental-data-engine/bank-rg-risk-freshness-amendment/2026-12-04/BANK_RG_RISK_IMPLEMENTATION_REPORT.md) only after exact executable registration and a separate one-ticker, security, cutoff, source-manifest and purpose grant. Preserve the accepted predecessor and WR01. Submit an isolated result for separate acceptance before any research integration. Existing WP7 routes and production authority remain separately governed.

## Annual retention handoff

Use the opt-in SEGM Prepare routing output to plan one ticker. The route-specific consumer determines effective score eligibility. For a BANK RG-RISK retention-only request, pin the [approved annual continuity clauses](../../docs/fundamental-data-engine/annual-baseline-continuity/2026-12-04/VN30_ANNUAL_BASELINE_CONTINUITY_AMENDMENT_PROPOSAL.md), accepted annual receipt, original clocks, retained manifest, exact registration and separate execution grant. Keep the independent review and dated reassessment triggers with the provisional result. Candidate acceptance remains separate.

### Closing a blocked annual recovery

Reuse the [annual receipt recovery handoff](../vn30-incremental-scoring/SKILL.md#annual-receipt-recovery). Keep the approved annual artifact separate from any later effective assessment and issue no grant for an unqualified evidence subject. When bounded review ends in genuine N/R, keep the accepted research result and check the issuer-specific partial-coverage Company Assessment Prepare route independently. A missing CA01 subject is a route blocker. It cannot be cured by repeating research approval or carrying points across purposes.

For prospective annual evidence recovery, run the one-ticker Prepare guard, preserve the historical checkpoint and verify source and outcome pins before preparing any new lineage. Resume only at the first unfulfilled admission, independent equivalence, acceptance or issuer authority gate. Use the exact new manifest after qualifying intake. Preserve receipt chronology and close a genuine N/R through the existing partial-coverage handoff when substantive eligibility remains unproved.

### Personal Mac Company Assessment pilot

For TCB BANK on the local single-owner host, use the [Personal Mac governance checkpoint](../../docs/fundamental-data-engine/tcb-partial-company-assessment/2026-11-30/TCB_PERSONAL_MAC_GOVERNANCE_REPORT.md). The isolated overlay uses the existing serial release stages. Resume live only after the exact mode and executable are activated and the owner binds a genuine independent decision and its provenance to one scoped lifecycle authorization. Keep owner-attested provenance distinct from the cryptographic reviewer path. A prior research closure or an unsigned review request supplies neither authority.


## RG-RISK WP6 successor pilot

For the explicitly authorized isolated RG-RISK cycle, use the existing rollout Prepare for one ticker. Set `parameters.rubric` to `RG-RISK` and `parameters.validationMode` to `ISOLATED_CANDIDATE`. Prepare selects the candidate and sector mapping from the versioned research registry and binds the registry hash into the operation identity. Preserve exact source and independent review authority at execution. Existing RG-RISK route references above apply to their historical lineage during the pilot. PA and REA remain available for their separately governed rubric uses. The candidate has no prospective active selection until final CIO acceptance. Keep historical continuity downstream of direct assessment and route formal escalation through Risk Policy.

### Unified rubric resolution candidate planning

Use the existing one-ticker assessment Prepare with parameters `validationMode: UNIFIED_RESOLUTION_PLAN` and one canonical `rubric`. The returned scope binds the candidate catalog digest and grants no executable authority. Preserve native family selectors as compound operations. Resolve each prospective execution against exact method, version, source/review proof, sector and incoming-gap conditions. Keep the isolated WP6 v2.0.0 scoring candidate outside this chain.

For exact retained validation of this candidate, use the existing serial worker via `runtime.py validate-retained-resolution --ticker <one issuer> --reference-date <retained cutoff> --universe-version effective --store <disposable temp subdirectory>`. The worker checks the pinned retained binding, runs the native compound once, and reuses a verified checkpoint or completed receipt. This command is limited to the exact retained replay windows and does not admit prospective execution.

Unified resolution Prepare also pins the standing-readiness manifest. Its approved contexts and external edges are empty. Keep the exact retained validation command available under its original binding. A future standing method receipt must be verified separately from issuer execution, independent review and publication.

For SG-01 MBB readiness only, use one-ticker assessment Prepare with `validationMode: SG01_SCOPE_PLAN`, BANK, retrospective research and the exact November 30, 2026 cutoff. Read the pinned versioned SG-01 scope record and its blockers. This mode produces a blocked 23-rubric planning object, not a WR01 grant or a Company Assessment subject. The prior Standing Methodology Authority pilot is closed for this rollout, with exact retained replay preserved.

### BANK issuer readiness preparation

Run `runtime.py prepare-bank-readiness --ticker TICKER --reference-date YYYY-MM-DD --universe-version effective --store STORE` for one BANK issuer. Use the repository rollout store for checkpointing. An identical preparation verifies and reuses the content-addressed checkpoint. Changed inputs produce a successor checkpoint. Add `--read-only` to inspect another issuer without opening a campaign or writing a checkpoint.

The command verifies the sector identity, inventories retained JSON and scoped annual receipts, and prepares statement-variant locators and 23 rubric dependency and native-code review rows from the pinned SG-01 references. Use those rows to review each required source, exact input mapping, cutoff availability, and method execution proof. The checkpoint carries a draft freeze and review assignment. Promotion, grant registration, and economic execution use the existing owning validators and require the corresponding exact qualified artifacts.

Pass `--retained-mapping FILE` with the same durable campaign store to resume from a pinned BANK mapping candidate. This verifies the prior checkpoint, statement dimensions, rubric dependencies, native modules and WR01 registration, then checkpoints the updated review candidate without repeating source inventory. Explicit statement bindings can project cells into the existing BANK admission catalog vocabulary for review. Admission, freeze qualification and registration use the owning services.

For a direct cutoff candidate, apply the [Current Snapshot Scoring policy](../../docs/fundamental-data-engine/wp5-bank-v30-release/VN30_CURRENT_SNAPSHOT_SCORING.md). Keep continuous historical execution and pinned replay on their existing entry points. The snapshot candidate is provisional until the enrolled receipt and formal mutation controls qualify.

For a fully validated user-space Current Snapshot release, pass the exact registered descriptor, signed subject path, and approval ID via `--snapshot-release-registration`, `--snapshot-release-subject`, and `--snapshot-release-approval` with Personal Owner resume through `close`. The release uses the existing Company tables. Closure requires the SQLite readback and the configured website API to return the same publication. Without the final signed subject, stop at the prepared candidate.

For an already committed Current Snapshot with website readback pending, preserve its registry, receipt and scorecard. Use read-only replay after the website deployment is repaired. The [local website cutover procedure](../../docs/maintenance/README.md#local-publication-website-cutover) requires legacy route regression checks and a restartable rollback before replacing the listener. Close only on the existing approved origin.

The canonical local deployment serves historical Company publications and Current Snapshot publications through `local.vn30.website` on port 3000. Keep exact legacy replay assets installed for ACB, FPT and TCB. Use read-only SQLite and website verification for already published issuers; the canonical startup and rollback procedure is in [deployment maintenance](../../docs/maintenance/README.md#active-canonical-website).

Resolve an existing Current Snapshot release by the issuer in the host registry before preparing any repeat publication. For a fresh issuer, reuse the qualified user-space approval verifier, snapshot successor and canonical website. Resolve exact issuer research authority, cutoff evidence and sector-native preparation before proposing a final publication subject. Keep catalog or worker registration drift in System Maintenance; it does not justify repeat enrollment or environmental setup. No new ticker may inherit another issuer's final approval.

For an exact closed snapshot, `--mode goal --target-stage close` first checks the registered issuer, cutoff, universe and signed scope, then performs read-only SQLite and canonical website verification. A committed publication with a website failure stays at readback. A matching registration without a committed publication stays pending. A different cutoff starts its own eligibility path. For fresh BANK preparation, preserve all checklist rows and report exact executable pin mismatches; do not use a recovered historical executable as new execution authority. Consult the [maintenance registry and regression audit](../../docs/maintenance/README.md#blocker-prevention-audit).

### Unified Trusted Operator v1.0

On a UTO-enrolled launcher use the [operator procedure](../../docs/maintenance/uto-v1/README.md). Run `python3 -B -m tools.scoring.vn30_uto verify --provider codex` on macOS or `py -3 -B -m tools.scoring.vn30_uto verify --provider github-copilot` on Windows. Bind the assigned provider in the signed host profile. Do not set host trust from prompts, job files or test stores.

For one prepared issuer use the same command with `resolve --provider PROVIDER --workflow WORKFLOW --ticker TICKER --cutoff YYYY-MM-DD --universe-version PIN`. WR01 additionally requires `--subject FILE`. Discovery returns native references only. Always use the owning gate for assessment, signing, publication or account actions. Missing trust is a maintenance issue, never an economic N/R.

For the approved VCB 2026-11-30 pilot, `pilot` checks the unchanged decision and both independent prerequisites. Use `resume` on the enrolled analyst host only after readiness. This invokes the existing serial goal with automatic delegation and the original store. Keep a blocked result intact and do not launch a replacement job or ask for another identical decision. UTO does not change the contracts of earlier enrolled workflows.
