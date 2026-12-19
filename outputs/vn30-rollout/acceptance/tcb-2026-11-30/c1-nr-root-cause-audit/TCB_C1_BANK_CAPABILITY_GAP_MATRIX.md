# TCB C1 — Reusable BANK capability gaps

Affected weights overlap across capability groups. Use the exclusive feasibility table for total coverage. No group is a registered work package.

## Historical Financial Normalization

**Affected** BQ-EQ BQ-CASH CA-PSV, 15 weight.

**Existing capability** TCB P2.6 normalization and FY2025 accounting-book bridge; S1 BANK parent/NCI and provisions checks.

**Gap** Complete matched-period gross-to-net provision, parent attribution and average common-capital mappings.

**Dependencies and transfer limits** Statement notes, core loan population, reserve movement, recoveries and historical scope; reusable for BANK reporters with issuer-specific captions.

- `docs/fundamental-data-engine/dfr-05/p2-6-tcb-78d7069d/normalize.py`
- `docs/fundamental-data-engine/dfr-05/tcb-assumption-qualification-4a205261/TCB_COMMON_EQUITY_BRIDGE.md`
- `skills/equity-s1-s5-assessment/references/methods.md`

## Shareholder Economics

**Affected** CA-REINV CA-DIST CA-DIL CA-PSV VAL-RET, 13 weight.

**Existing capability** Existing stock-dividend/share bridge, PX04/PX05, REJ, independent distribution checks.

**Gap** Dated outstanding count after all effective actions, parent payout/retention and material decision outcome linkage.

**Dependencies and transfer limits** Action dates/terms, rights, consideration and proceeds; reusable event/schema logic with issuer and cohort calibration.

- `docs/fundamental-data-engine/tcb-scoring-readiness/2026-11-22/exec-c636021bde64b53de84eb66e/TCB_VERIFIED_SHARE_CHANGE.json`
- `docs/03 SCORING/PUBLIC_DATA_PROXY_SPECIFICATION_23_RUBRICS.md`
- `docs/fundamental-data-engine/acb-three-rubric-evidence/2026-11-30/BANK_TARGETED_EVIDENCE_CHECKLIST.md`

## Growth and Cycle Analysis

**Affected** GQ-FWD IC-CYCLE, 7 weight.

**Existing capability** WP3/WP4 and retained customer and payments indicators, sector commentary and reporting history.

**Gap** Dated reusable driver definitions, durable earnings attribution and consistent adverse cycle observations.

**Dependencies and transfer limits** Customer engagement, fee decomposition, mature deployment, credit/cost-of-funds series; reusable across BANK with no peer ranking inference.

- `docs/fundamental-data-engine/tcb-scoring-readiness/2026-11-22/exec-c636021bde64b53de84eb66e/TCB_FIVE_PUBLIC_SOURCE_RUBRIC_REVIEW.json`
- `docs/fundamental-data-engine/tcb-scoring-readiness/2026-11-22/exec-c636021bde64b53de84eb66e/TCB_REMAINING_FIVE_RUBRIC_RESEARCH_REVIEW.json`

## Bank Valuation

**Affected** BQ-EQ VAL-PRIMARY VAL-RET VAL-MOS RG-UNC, 30 weight.

**Existing capability** TCB sandbox and P2.6 valuation, approved WP5 BANK and cutoff market review.

**Gap** Qualified price where needed, normalized common returns, VND equity hurdle, terminal capital/share/payout and independent check.

**Dependencies and transfer limits** Build from normalization and action review; reuse algebra and capital constraints while preserving issuer-specific assumptions.

- `docs/fundamental-data-engine/dfr-05/tcb-sandbox-v1-cf987271/model.py`
- `docs/fundamental-data-engine/dfr-05/p2-6-tcb-78d7069d/valuation_model.py`
- `skills/vn30-market-price-corporate-actions/SKILL.md`

## Integrated Stress and Risk

**Affected** FH-STRESS VAL-MOS RG-RISK RG-UNC, 15 weight.

**Existing capability** TCB loan and funding sensitivity, RWA-constrained downside and ACB targeted risk framework.

**Gap** Empirical joint shock calibration, accessible mitigation and distinct residual channels with evidence of control effect.

**Dependencies and transfer limits** Maturity and haircut, loss migration, capital/RWA, funding and ownership of risk; reusable stress interfaces with separate issuer bounds.

- `docs/fundamental-data-engine/tcb-scoring-readiness/2026-11-22/exec-c636021bde64b53de84eb66e/TCB_BEAR_RWA_EARNINGS_SENSITIVITY.md`
- `docs/fundamental-data-engine/acb-wp5-wp6-wp7/2026-11-30/ACB_WP5_WP6_WP7_TARGETED_FINAL_CLOSURE_REPORT.md`
