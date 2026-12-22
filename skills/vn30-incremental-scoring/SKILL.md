---
name: vn30-incremental-scoring
description: Resolve one VN30 ticker's reporting baseline and run a chronological, authority-bounded incremental assessment at an explicit cutoff.
---

# VN30 incremental scoring

## Scope and inputs

- Accept exactly one ticker, one explicit cutoff, and one approved universe version.
- Use `../vn30-rollout-orchestrator/references/single-ticker-contract.md`.
- Send multiple tickers through the sequential orchestrator.
- Reject `ALL`, wildcards, arrays, joined symbols, and repeated ticker arguments.

## Core workflow

1. Apply the canonical FR01-FR12 baseline at `docs/03 SCORING/FINANCIAL_REPORTING_BASELINE_AND_INCREMENTAL_SCORING.md`.
2. Reuse an eligible accepted baseline or authorized publication. Pin the actual disclosure date and period.
3. Compare admitted facts, source clocks, scopes, revisions, units, hashes, and authorizations against predecessor evidence.
4. Separate economic, knowledge, publication, effective-event, and market-observation dates.
5. Trace only affected rubric and shared-gate dependencies. Recheck methodology or authority changes across all dependent paths.
6. Carry a rubric forward only when economics, rule, evidence validity, and cutoff applicability remain unchanged.
7. Reassess other rows through [one-pass evidence closure](../vn30-evidence-coverage-closure/SKILL.md).
8. Recompute totals, coverage, bounds, and eligibility with the existing governed engine.
9. Preserve prior publications and assessments immutably. New output requires a new identity and exact approval package.

No future leakage. No zero or fallback for missing evidence. Preserve genuine `N/R` and unresolved limits. A research result grants no formal admission or publication authority.

## Required handoff

Report:

- reporting baseline and actual disclosure date;
- newest qualified observation by source;
- changed evidence and affected rubrics;
- carried-forward rows and supporting hashes;
- reassessed rows;
- remaining blockers and next gate;
- exact predecessor and successor identities.

## Route references

Load only the route relevant to the requested rubric or sector:

- `docs/fundamental-data-engine/structural-evaluation-gaps/2026-11-23/SEGM_V12_ANNUAL_REASSESSMENT.md`
- `docs/03 SCORING/PUBLIC_DATA_PROXY_SPECIFICATION_23_RUBRICS.md`
- `docs/03 SCORING/WP2_FINANCIAL_HEALTH_AMENDMENT_v1.0.json`
- `docs/03 SCORING/WP2_FINANCIAL_HEALTH_ANALYST_RISK_v1.2.json`
- `docs/03 SCORING/WP3_GROWTH_QUALITY_AMENDMENT_v1.0.json`
- `docs/03 SCORING/WP4_INDUSTRY_COMPETITIVE_POSITION_AMENDMENT_v1.0.json`
- `docs/03 SCORING/WP7_CAPITAL_ALLOCATION_AMENDMENT_v1.1.json`
- `docs/03 SCORING/REASONED_ECONOMIC_JUDGMENT_v1.0.md`
- `docs/03 SCORING/PUBLIC_INFORMATION_FINANCIAL_ANALYST_STANDARD_v1.0.json`
- `docs/fundamental-data-engine/vn30-research-consolidation/fa01-fa05-v1.0/VN30_UNIFIED_RESEARCH_METHODOLOGY_v1.0.md`
- `docs/fundamental-data-engine/vn30-research-consolidation/fa01-fa05-v1.0/VN30_SKILL_RESPONSIBILITY_MATRIX.json`

## BANK-specific constraints

- Preserve predecessor fact IDs, reporting periods, source clocks, and authorizations.
- Bind unchanged facts by reference; do not silently recopy or reclassify them.
- Keep direct `N/R`, Method A/B, analyst bands, confidence, and historical points separate.
- Keep capital/RWA date and regulatory entity scope visible.
- Use detailed routes before reasoned fallback. Preserve unknown exposure and missing evidence.
- RG-RISK requires exact annual continuity, PA05, freshness, executable registration, issuer authorization, and independent review. CA-DIST and CA-DIL retain separate routes and formal gates.
- Public and market observations do not replace admitted financial statements or regulatory disclosures.

## Prepare companions

The existing tools require exact parameters:

- `tools/scoring/vn30_prepare_evaluation.py --ticker TICKER --cutoff CUTOFF --universe-version VERSION --evaluation-feasibility PACKET`
- Use `--rubric-completion PACKET` for reviewed `N/R` inventory.
- Use `--annual-reassessment PACKET --annual-continuity-plan` only for annual continuity.

Companion results are read-only research/diagnostic output unless the exact candidate, review, registration, dataset, and authority contracts pass.

## Scope stop

Do not initiate formal scoring, official persistence, publication, deployment, ranking, trading, allocation, or ledger actions unless the exact request and separate authority explicitly include them.
