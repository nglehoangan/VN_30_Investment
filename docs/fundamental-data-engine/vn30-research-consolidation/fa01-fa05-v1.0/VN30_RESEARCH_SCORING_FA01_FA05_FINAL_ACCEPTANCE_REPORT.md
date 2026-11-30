# VN30 research scoring FA01–FA05 final acceptance report

**RESEARCH_ROLLOUT_READY_WITH_LIMITATIONS.** The owner-approved FPT REJ v1.0 result is registered at **47/100**, with **23/23 Effective Scores** and **23/23 completed assessments**. The reusable front door supports guarded preparation, planning, dry-run and accepted-result readback. General full and incremental economic worker registration remains a separate rollout blocker. Formal production readiness has not been established by this work.

## Authorization and retained identity

The owner accepted REJ v1.0 and authorized FA01–FA05 in sequence, including research acceptance registration and non-scoring readiness checks. Starting HEAD was f21d0066819b1b588a6274e830d687cf94b63cd6. The approved REJ implementation is abd714949e134fb658f86e291fd98e65641da537, execution exec-a8a4b81889f5f3a44a1550b6 and queue queue-c0f2e209c9c94a188b8f6d9c. Annual information through 2026-04-08 and current cutoff 2026-11-13. The original test artifact reports research/proxy 248, formal Node 33, Python 61, parity and exact V8 replay pass, five baseline diagnostics and three jsdom SQLite bundling failures. The predecessor was read, reconciled and hash-verified. [Owner acceptance](FPT_REJ_OWNER_ACCEPTANCE.json) · [Accepted result index](FPT_APPROVED_RESEARCH_RESULT_INDEX.json)

## Acceptance gates and findings

| Package | Status | Severity, evidence and impact | Rollout or owner gate |
|---|---|---|---|
| FA01 Reconciliation | PASS | Informational. 23 score rows and immutable Scoring receipt reconcile exactly. Presentation-layer empty direct fields on confirmed rows are resolved against the Effective Score dispositions. | No blocker or additional owner decision within FA01. |
| FA02 Consolidated methodology | PASS | Informational. 23 canonical IDs/weights, REJ scope, WP1–WP7 authorities, method status and substantive conflicts are indexed. Canonical CA-DIL/PX05 and REJ proportionality apply in their distinct scopes. | No unresolved methodology conflict identified. |
| FA03 Seven-skill audit | PASS_WITH_LIMITATIONS | Medium. Existing explicit historical examples and bounded skill contracts are retained. Guard and route matrix validate sector enum and retained sector selections. Generic economic implementation for every sector is unverified. | No block to planning. Blocks live execution where an economic adapter is absent. |
| FA04 Publication hygiene | PASS_WITH_LIMITATIONS | Low. Two retired script pointers remain unavailable in historical records. One accepted research index, one reconciliation view, immutable source pins, exact owner authorization, separate V8 record and archive-in-place plan. | No readiness issue for isolated readback. Formal publication requires its existing separate gates. |
| FA05 Rollout readiness | PASS_WITH_LIMITATIONS | High for scoring rollout. Four retained contexts pass non-scoring dry-run. There is no registered generic full/incremental economic worker. The existing universe is verified only through 15 November 2026. | Blocks new actual scoring until compatible scoped registration, eligibility and owner authorization. No next-ticker work performed. |

## FA01 result and uncertainty

Category points reconcile to BQ **14/25**, FH **7/15**, GQ **8/15**, IC **5/10**, VAL **5/20**, RG **4/10**, CA **4/5**. Confirmed-current is **31/72 across 16**. Provisional is **16/28 across seven**. There is no genuine Effective N/R. The seven provisional scores are **BQ-EQ, BQ-CASH, BQ-RES, GQ-INC, CA-REINV, CA-DIST and CA-PSV**. CA-REINV is **1/2 from FY2025** and remains directly N/R at cutoff. CA-DIL is **1/1 confirmed-current**, with the approximately 5,332-share formula gap retained as a nonblocking limitation. CA-DIST's effective origin is H1 2026. The pending register distinguishes current blockers, provisional applicability, confidence limitations and future events. [All 23 rubric records](FPT_REJ_RESEARCH_BASELINE_v1.0.json) · [Human reconciliation](FPT_FINAL_RESEARCH_SCORECARD_RECONCILIATION.md) · [Pending evidence](FPT_PENDING_EVIDENCE_REGISTER.json)

## FA02 and FA03 methodology and skills

Unified methodology identity is **vn30-unified-research-methodology-v1.0**. Its registry keeps constitutional/canonical, formal, approved research, superseded and historical or candidate methods distinct. The detailed/proxy/REJ interpretation follows approved route precedence. REJ semantic changes remain scoped to CA-REINV and CA-DIL. Analyst responsibility, RV01–RV06, scoped RB01–RB05, N/R taxonomy, confidence independence and dated Effective Score rules are now available in one reference. No research amendment becomes a formal executable. [Unified reference](VN30_UNIFIED_RESEARCH_METHODOLOGY_v1.0.md) · [Version registry](VN30_RESEARCH_METHODOLOGY_REGISTRY.json) · [23-rubric matrix](VN30_23_RUBRIC_ASSESSMENT_MATRIX.json) · [Conflict register](VN30_METHODOLOGY_PRECEDENCE_AND_CONFLICT_REGISTER.md) · [Analyst/Reviewer/Executable](VN30_ANALYST_REVIEWER_EXECUTABLE_CONTRACT.md)

All seven skills were retained and updated with shared ownership, methodology links and retained-data requirements. Historical VNM and ACB commands were labeled as examples. Previous version-specific links remain audit anchors. Retained alignment and sector metadata take precedence over generalized issuer examples. No duplicate skill was introduced. [Skill audit](VN30_REUSABLE_SKILL_AUDIT.md) · [Roles](VN30_SKILL_RESPONSIBILITY_MATRIX.json) · [Dependency map](VN30_SKILL_DEPENDENCY_MAP.json) · [Skill checks](VN30_SKILL_VALIDATION_RESULTS.json)

## FA04 and FA05 operations

All 634 inventoried artifacts remain at their existing paths. The inventory identifies historical unavailable pointers for maintenance review where relevant. This consolidation neither recreates those artifacts nor implies complete legacy replay availability. The accepted-result index is the read-only entry point. Wrong purpose, method, cutoff, acceptance, score coverage or publication semantics are rejected by the applicable read-model gates. Previous official FPT V8, the 45/97 research baseline, WP7 and pilot remain separate. [Inventory](FPT_RESEARCH_ARTIFACT_INVENTORY.json) · [Retention plan](FPT_ARCHIVE_AND_RETENTION_PLAN.json) · [Publication hygiene](FPT_RESEARCH_PUBLICATION_HYGIENE_CLOSURE.md) · [Read-model contract](VN30_RESEARCH_RESULT_READ_MODEL_CONTRACT.md)

Verified single-ticker command:

```sh
python3 -B tools/scoring/vn30_research_readiness.py --ticker FPT --cutoff 2026-11-13 --mode dry-run --universe-version vn30-20260803-reviewed-20261115
```

| Context | Sector | Cutoff | Result |
|---|---|---|---|
| FPT | INDUSTRIAL | 2026-11-13 | Accepted result readback and dry-run pass |
| VNM | RETAIL | 2026-10-30 | Exact retained route dry-run pass |
| ACB | BANK | 2026-10-30 | Exact retained BANK route dry-run pass |
| TCB | BANK | 2026-10-30 | Exact retained BANK route dry-run pass |

Each dry-run plans 23 route references with one ticker, zero financial workers and no score writes. VNM RETAIL follows its actual stored formal reference. FPT INDUSTRIAL follows the exact REJ packet. Full and incremental modes explicitly reject without a registered economic worker. Legacy issuer workflows preserve their exact execution scope. ACB/TCB are conditionally comparable only on verified common BANK evidence or rubrics. Other stored score pairs are not directly comparable. No ranking, normalization or migration performed. [Workflow](VN30_RESEARCH_SCORING_WORKFLOW_v1.0.md) · [Commands](VN30_SINGLE_TICKER_EXECUTION_GUIDE.md) · [Readiness matrix](VN30_ROLLOUT_READINESS_MATRIX.json) · [Dry runs](VN30_ROLLOUT_DRY_RUN_RESULTS.json) · [Comparability](VN30_CROSS_METHODOLOGY_COMPARABILITY_REPORT.md) · [Migration plan](VN30_EXISTING_SCORECARD_MIGRATION_PLAN.md)

## Regression, scope and handoff

**110 TypeScript tests passed** across 72 research/proxy unit tests, 33 formal Node tests and five isolated publication tests. The initial publication run could not resolve server-only. It passed with a temporary Node config aliasing the existing Next stub. **24 Python tests passed** across six readiness/read-model tests and 18 existing single-ticker guard tests. CURRENT_PARITY_PASS and exact official FPT V8 replay passed. Typecheck repeated the same five baseline diagnostics. The three jsdom SQLite bundling failures are documented in the verified predecessor receipt. No jsdom rerun here. Verified 83 previous manifest entries at their applicable retained versions, plus all 634 current inventory hashes before closure. Protected VNM, ACB, TCB and FPT records and canonical definitions, PX04/PX05, formal runtime and authority, and Risk Policy are unchanged.

Scope counters are all zero for new evidence, new economic assessments, score changes, weight changes, Risk Policy changes, formal authority changes and production publication. Isolated V8 and publication integration tests used retained/synthetic fixtures with no live writer. The scoped changes are the consolidation directory, one read-only wrapper, focused tests and seven skill updates. Starting worktree was clean. [Scope receipt](SCOPE_ENFORCEMENT.json) · [Validation](TEST_RESULTS.json) · [Changed files](CHANGED_FILES.json) · [Artifact hashes](ARTIFACT_SHA256.txt)

Implementation commit b9daa3eb3587bc02e28b78d75bde4b313f538696. Submit FA01–FA05 for owner review and stop. Prepare for a future separately authorized one-ticker run only after the full or incremental worker and applicable universe/source coverage are verified. Do not migrate or start another ticker under this acceptance.
