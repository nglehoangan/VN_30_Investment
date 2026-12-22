---
name: equity-s1-s5-assessment
description: Assess one VN30 ticker across S1-S5 using retained evidence, sector rules and authority-bounded research. Never grant formal scoring or production authority.
---

# Equity S1-S5 assessment

## Contract

- Accept exactly one ticker, sector, cutoff, purpose, scope and evidence location.
- Pin universe, exchange/security identity and reference date through `../vn30-rollout-orchestrator/references/single-ticker-contract.md`.
- Apply FR01-FR12 from `docs/03 SCORING/FINANCIAL_REPORTING_BASELINE_AND_INCREMENTAL_SCORING.md`.
- Use an accepted successor only for affected rubric paths; reopen no CLOSED issue without a concrete economic defect or incompatible evidence.
- Multi-ticker work uses the sequential rollout orchestrator; never pass a list to this skill.
- Research and review outputs grant no admission, PIT, formal score, ranking, trading, portfolio, M1, M6.5 or production authority.

## Inputs and policy

Read from repository root:

- `docs/01 SYSTEM/SCORING_MODEL_v1.0.md`
- `docs/03 SCORING/METRIC_DEFINITIONS.md`
- `docs/03 SCORING/SECTOR_NORMALIZATION.md`
- `src/domain/scoring/methodology.ts`
- `src/domain/scoring/methodology/sectors.ts`
- `docs/04 DECISION_ENGINE/` for S5
- `references/contract.md`, `references/methods.md`, `references/evidence-confidence.md`
- latest accepted evidence for exact ticker/cutoff/scope

Determine sector from business activity and the approved sector contract before selecting rules. Do not substitute VNM values, assumptions or formulas for another issuer.

## Evidence workflow

1. Reuse retained facts, canonical observations, receipts, JSON and accepted review records first.
2. Verify ticker, period, cutoff, scope, unit, revision, field, formula and JSON Pointer/page.
3. Preserve PDF-first and JSON-first evidence behavior.
4. Search public original or approved mirror sources only for genuinely missing fields.
5. Preserve publication/retrieval clocks separately. Never backdate, infer missing zeros or use future evidence.
6. Separate FACT, ESTIMATE, ASSUMPTION and ANALYST_JUDGMENT.
7. Preserve zero, explicit null, dash, missing and unreadable states separately.
8. Use approved estimates/sensitivity only when missing evidence could affect the band; never infer midpoint or maximum.
9. Keep genuine `N/R` or `OPEN` when unresolved uncertainty could reverse a conclusion.

Use existing Vietstock-only, CafeF raw-close, S4 and PDF workflows. Formal source admission remains separate.

## Rubric outputs

- S1: economic earnings, cost of capital, normalized capital, durability and comparability.
- S2: liquidity ladder, funding obligations, stress resources and distribution resilience.
- S3: competitive mechanism, evidence/counterevidence, market behavior and confidence.
- S4: raw close, corporate actions, share count and purpose-qualified time evidence.
- S5: valuation inputs, bear/base/bull bounds, MOS/return sensitivities or defensible `N/R`.

Record evidence/hash, rule/formula, economic conclusion, counterevidence, confidence, missing fields, reassessment trigger and authority effect. Research output authority is `NONE`.

Closure requires evidence, replayability, no material economic conflict and exact applicable rules. Test pass is not economic evidence. Blocking items report the smallest missing input and exact gate; non-blocking gaps remain dispositions, not stage acceptance.

## Route references

Load only the relevant approved route:

- `docs/03 SCORING/PUBLIC_DATA_PROXY_SPECIFICATION_23_RUBRICS.md`
- `docs/03 SCORING/BQ_EQ_EVIDENCE_SUFFICIENCY_v1.0.json`
- `docs/03 SCORING/BQ_EQ_INCREMENTAL_ASSESSMENT_v1.2.json`
- `docs/03 SCORING/BQ_EQ_EFFECTIVE_SCORE_ADDENDUM_v1.2.json`
- `docs/03 SCORING/BQ_MOAT_EVIDENCE_SUFFICIENCY_v1.0.json`
- `docs/03 SCORING/BUSINESS_QUALITY_CASH_RES_AMENDMENTS_v1.0.json`
- `docs/03 SCORING/WP2_FINANCIAL_HEALTH_AMENDMENT_v1.0.json`
- `docs/03 SCORING/WP2_FINANCIAL_HEALTH_ANALYST_RISK_v1.2.json`
- `docs/03 SCORING/WP3_GROWTH_QUALITY_AMENDMENT_v1.0.json`
- `docs/03 SCORING/WP4_INDUSTRY_COMPETITIVE_POSITION_AMENDMENT_v1.0.json`
- `docs/03 SCORING/WP5_ANALYST_FORECAST_METHODOLOGY_v3.0.md`
- `docs/03 SCORING/WP7_CAPITAL_ALLOCATION_AMENDMENT_v1.1.json`
- `docs/03 SCORING/REASONED_ECONOMIC_JUDGMENT_v1.0.md`
- `docs/fundamental-data-engine/structural-evaluation-gaps/2026-11-23/SEGM_V12_ANNUAL_REASSESSMENT.md`

Use BANK-specific route text only for BANK sector work. Reuse approved ACB examples as replay references, not as facts for another issuer.

## Validation and handoff

Run the smallest affected formula, scope, unit and replay suite. Hash policy/evidence before and after. Report:

- confirmed/research-only points;
- weighted coverage;
- N/R and open rubrics;
- bounds and full-total limitation;
- assumptions and sensitivity;
- exact missing public or owner evidence;
- future evidence trigger;
- remaining admission/scoring/publication gates.

Do not fabricate, normalize, relabel, promote or publish. Commit/push/deploy only on separate explicit instruction.
