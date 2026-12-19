# TCB Phase C1 — N/R root cause and data usability audit

**C1 complete for independent CIO review.** TCB BANK, cutoff 2026-11-30, execution `exec-bfbcb7738886843ef5977aee`.

## Executive summary

The accepted scorecard still has 23 points across 43 assessed weight. Fourteen of 23 rubrics have no rating, accounting for 57 of 100 possible weight. The largest opportunities are to qualify evidence already on hand, connect reported figures across periods, and use the existing bank stress and valuation calculations with defensible inputs. The November share price exists, but the stored copy arrived after the cutoff. Some questions, such as whether employee shares paid for themselves through better retention, could still remain unanswered. These are opportunities to improve evidence, and no additional points were assigned.

## Inventory and scope

The repository has 4 hash-verified catalog PDFs (H1 consolidated financial and regulatory, Q3 consolidated financial and stock dividend), 2 additional targeted PDF files with unverified documentary availability in this audit, and 13 historical JSON notes documents. The latter cover FY2022–FY2025 financial schedules, H1 consolidated and standalone notes, and historical regulatory capital disclosures. Some source PDF paths are historical pointers. The notes/extract inventory lists physical-path availability and period revisions in the matrix.

Annual management and Q3 presentation observations are retained in the November 22 research packets. Applicable presentation, cash-flow, financial, regulatory and annual notes were checked from retained JSON first. Normalized historical data, P2.6 mappings, the sandbox and proposed credit/ke research remain distinct from unreviewed PDF and API presentation variants. Missing mappings and quality limits are recorded instead of treating those variants as admitted facts.

SQLite read-only inventory found TCB current dataset rows [["current-bank-dataset:d0603b3f85e5ad25e108d178dcbf5ffbe2bd68d53ebf23420c8eac2fe23cfa64", "2026-10-30"]] and historical admission rows (ID, analysis date, fact count) [["reviewed-vn30-20261019-TCB", "2026-10-19T08:11:23.000Z", 40]]. The corporate-action reference query returned 0 matches using `terms LIKE %TCB%`; retained issuer filings and event reviews remain the relevant action evidence. No November cutoff current dataset was present.

ACB V4 added no coverage in its own cutoff scope. Its reusable improvements were explicit source windows, conservative review and a future-evidence register. The separate November ACB successor later used source-bound working methods and approved limited treatment for liquidity, stress, risk and distribution. Some entries were provisional. The ACB predecessor and later approval do not transfer any bank data, cutoff authority or favorable conclusions to TCB.

## Coverage opportunity by primary feasibility

| Mutually exclusive category | Canonical weight |
|---|---:|
| Existing numeric coverage | 43/100 |
| Existing data or existing calculation method, subject to sufficiency | 21/100 |
| Mapping or extraction | 8/100 |
| Qualification | 21/100 |
| Targeted additional evidence | 6/100 |
| Methodology review | 0/100 |
| Likely genuine N/R | 1/100 |
| Insufficient audit evidence | 0/100 |

Each N/R rubric is counted once under its primary feasibility. “Existing method” identifies a route to test with retained inputs, including upstream qualification, and makes no claim that a band will result. No confirmed missing source or methodological deficiency was required to explain the current outcomes.

## Rubric conclusions

| Rubric | Weight | Primary cause | Feasibility | Effort |
|---|---:|---|---|---|
| BQ-EQ | 8 | RC06 | RESOLVABLE_WITH_QUALIFICATION | HIGH |
| BQ-CASH | 6 | RC02 | RESOLVABLE_WITH_MAPPING | MEDIUM |
| FH-STRESS | 5 | RC05 | RESOLVABLE_WITH_EXISTING_METHOD | HIGH |
| GQ-FWD | 5 | RC03 | RESOLVABLE_WITH_QUALIFICATION | MEDIUM |
| IC-CYCLE | 2 | RC05 | RESOLVABLE_WITH_EXISTING_METHOD | MEDIUM |
| VAL-PRIMARY | 8 | RC06 | RESOLVABLE_WITH_QUALIFICATION | HIGH |
| VAL-RET | 8 | RC05 | RESOLVABLE_WITH_EXISTING_METHOD | HIGH |
| VAL-MOS | 4 | RC05 | RESOLVABLE_WITH_EXISTING_METHOD | HIGH |
| RG-RISK | 4 | RC05 | REQUIRES_TARGETED_NEW_EVIDENCE | HIGH |
| RG-UNC | 2 | RC04 | RESOLVABLE_WITH_EXISTING_METHOD | MEDIUM |
| CA-REINV | 2 | RC05 | REQUIRES_TARGETED_NEW_EVIDENCE | MEDIUM |
| CA-DIST | 1 | RC02 | RESOLVABLE_WITH_MAPPING | MEDIUM |
| CA-DIL | 1 | RC05 | LIKELY_GENUINE_NR | HIGH |
| CA-PSV | 1 | RC02 | RESOLVABLE_WITH_MAPPING | MEDIUM |

RC01 missing data, RC02 mapping or extraction, RC03 evidence scope, RC04 method application, RC05 genuine economic uncertainty, RC06 qualification. These are audit labels. The executable reviewer codes and scorecard stay intact.

### BQ-EQ

**Objective** Economic quality

**Canonical route** Canonical direct assessment where qualified; use exact source amendment.

**Required facts** Comparable EBIT, operating capital and period

**Canonical bands** Value destructive (0–0), Weak economics (1–2), Average economics (3–4), Good economics (5–6), Consistently superior economics (7–8)

**Approved alternatives** null; Eligible sector equivalent / conservative equivalent. WP1 BANK bounded return review is available in principle. Test a supported range rather than requiring a point hurdle. Existing draft sensitivities do not establish a defensible spread band; no accepted fallback is displaced.

**N/R rule and accepted dependency** Unresolved capital or perimeter reverses spread when eligible routes do not support an allowed band. Temporary provision and subsidiary effects remain material counterevidence. normalized common earnings, comparable capital and calibrated equity hurdle are insufficient to distinguish an allowed economic-return band. Reported profitability alone is not a defensible substitute.

**Cause** The 16.01% reported common ROE proxy materially improves the inventory. Credit costs and reclassifications are partially traced, but owner-level earnings under normalization and the hurdle can change the spread band. Q3 LTM reported profit alone is insufficient. Primary RC06. Other causes RC05, RC03.

**Available inputs**

- Reported earnings attributable to parent owners. **EXISTS_AND_USABLE**. 2026-09-30, Common parent reported earnings before welfare adjustment, VND; available by 2026-11-22; cutoff evidence IDs parent-earnings. VERIFIED reported inputs and reproducible LTM; no normalization claim. Values {"scope": "OWNERS_OF_PARENT_BEFORE_WELFARE_ADJUSTMENT", "physicalPage": 10, "FY2025Vnd": "25290230000000", "9M2025Vnd": "18614668000000", "9M2026Vnd": "21964072000000", "LTMSep2026Vnd": "28639634000000", "formula": "FY2025 + 9M2026 - 9M2025", "sustainableOrdinaryEarningsVnd": null}. `docs/fundamental-data-engine/tcb-scoring-readiness/2026-11-22/exec-c636021bde64b53de84eb66e/TCB_VALUATION_EVIDENCE_AND_DOCUMENT_GAPS.json` /verifiedHistoricalResearch/parentNPAT, Q3 PDF p. 10.
- Ordinary EPS numerator, average parent book, historical ROE. **EXISTS_OUTSIDE_CURRENT_FREEZE**. FY2025, owners of parent, VND or percent; available by 2026-11-22 (retained review by); cutoff evidence IDs none. Reported proxy; no sustainable-return calibration. Values see the exact values in the matrix. `docs/fundamental-data-engine/tcb-scoring-readiness/2026-11-22/exec-c636021bde64b53de84eb66e/TCB_VALUATION_ECONOMIC_INPUT_REVIEW.json` /historical.
- Historical core loan charge, recovery and income anchors. **EXISTS_OUTSIDE_CURRENT_FREEZE**. FY2024–FY2025, consolidated; bank-core where labelled, million VND; available by 2026-11-09 retained calibration; cutoff evidence IDs none. Historical reported/qualified anchors and distinct hypothetical charges; common-owner marginal tax unresolved. Values {"creditChargeFY2025": 4475370, "recoveriesFY2024": 1138200, "recoveriesFY2025": 1354286, "netFeesFY2024": 8042248, "netFeesFY2025": 8771995}. `docs/fundamental-data-engine/dfr-05/tcb-bounded-economic-b5c8fe27/TCB_NORMALIZED_EARNINGS_CALIBRATION.md` New bounded credit-expense sensitivities; Recurring income, recoveries and funding.
- FY2025 ordinary accounting book and retained earnings. **EXISTS_OUTSIDE_CURRENT_FREEZE**. FY2025, parent-attributable, million VND; available by 2026-11-09 qualification record; cutoff evidence IDs none. Qualified accounting book within historical scope; tangible/distributable book unresolved. Values {"parentBook": 170044504, "retainedEarnings": 62773576}. `docs/fundamental-data-engine/dfr-05/tcb-assumption-qualification-4a205261/TCB_COMMON_EQUITY_BRIDGE.md` bridge table; consolidated FY2025 physical pp. 12, 70–71.
- VND equity cost research. **EXISTS_BUT_NOT_QUALIFIED**. historical 2025/26 calibration, VND model; provider vintage unresolved, percent; available by 2026-11-09 review; cutoff evidence IDs none. Historical auction and ERP references only, missing compatible base and systematic risk exposure. Values {"selectedKe": null, "countryRiskPremiumReferencePercent": 3.9, "totalEquityPremiumReferencePercent": 8.13}. `docs/fundamental-data-engine/dfr-05/tcb-bounded-economic-b5c8fe27/TCB_COST_OF_EQUITY_CALIBRATION.md` KE-S1, KE-S2, KE-S3.
- October nominal VND auction-yield anchor. **EXISTS_BUT_NOT_QUALIFIED**. October 2026, sovereign reference, percent; available by 2026-11-22 (retained review by); cutoff evidence IDs none. Auction yield only, no selected spot yield or cost of equity. Values see the exact values in the matrix. `docs/fundamental-data-engine/tcb-scoring-readiness/2026-11-22/exec-c636021bde64b53de84eb66e/TCB_VALUATION_EVIDENCE_AND_DOCUMENT_GAPS.json` /verifiedHistoricalResearch/vndGovernmentYield.
- Historical incremental earnings/capital windows. **EXISTS_OUTSIDE_CURRENT_FREEZE**. 2026-10-30, TCB historical research, million VND or percent; available by 2026-11-22; cutoff evidence IDs none. CONSERVATIVE context only; prior bands and evidence availability must be reassessed. Values see the exact values in the matrix. `docs/fundamental-data-engine/tcb-scoring-readiness/2026-11-22/exec-c636021bde64b53de84eb66e/TCB_REMAINING_FIVE_RUBRIC_RESEARCH_REVIEW.json` /incrementalReturns.

**Unresolved inputs** Through-cycle common earnings adjustments, marginal tax and owner incidence; compatible VND equity hurdle (EXISTENCE_NOT_VERIFIED).

**Smallest next action** Reconcile audited historical parent numerators and opening/closing common book, then qualify provision and subsidiary adjustments plus a defensible VND hurdle range. Reuse the historical normalization ledger. Effort HIGH. Accepted N/R remains unchanged.

### BQ-CASH

**Objective** Earnings quality

**Canonical route** Canonical direct assessment where qualified; use exact source amendment.

**Required facts** CFO, earnings, CAPEX and scope

**Canonical bands** Persistent failure of economic realization (0–0), Weak realization with recurring adverse adjustments (1–2), Adequate realization with material qualifications (3–4), Strong recurring realization and adjustment quality (5–6)

**Approved alternatives** null; Approved comparable cash assessment. Apply BANK realization rather than industrial cash conversion; WP1 can test recurring adjustment quality without a loan-level inventory if the bridge survives plausible write-off/recovery uncertainty.

**N/R rule and accepted dependency** Material earnings-to-cash bridge unresolved when eligible routes do not support an allowed band. Provision normalization can materially change earnings-quality classification. unresolved recurring realization and provisioning economics prevent a defensible bank earnings-quality band.

**Cause** Provision stocks, recoveries and the note for uncollected interest already exist. Stock balances cannot substitute for flows, and consolidated loans include margin while classifications exclude it. Public disclosure of detailed migrations was not confirmed. Primary RC02. Other causes RC05, RC03.

**Available inputs**

- Q3 balance sheet. **EXISTS_AND_USABLE**. 2026-09-30, Consolidated Q3 balance sheet, million VND; available by 2026-11-22; cutoff evidence IDs q3-balance. VERIFIED retained reviewed values; financial PDF pages 7–8. Values see the exact values in the matrix. `docs/fundamental-data-engine/tcb-scoring-readiness/2026-11-22/exec-c636021bde64b53de84eb66e/TCB_FH_BS_CA_DIL_CUTOFF_REVIEW.json` /fhBS/q3Financial, PDF pp. 7–8.
- Classified loans and provision stock. **EXISTS_OUTSIDE_CURRENT_FREEZE**. FY2025 and H1 2026, TCB consolidated, million VND; available by 2026-11-22 (retained review by); cutoff evidence IDs none. Reviewed aggregate stocks, no loan-level transitions. Values see the exact values in the matrix. `docs/fundamental-data-engine/tcb-scoring-readiness/2026-11-22/exec-c636021bde64b53de84eb66e/TCB_FH_BS_EVIDENCE_REVIEW.json` /tables/assetQuality, H1 PDF pp. 50–52.
- Historical core loan charge, recovery and income anchors. **EXISTS_OUTSIDE_CURRENT_FREEZE**. FY2024–FY2025, consolidated; bank-core where labelled, million VND; available by 2026-11-09 retained calibration; cutoff evidence IDs none. Historical reported/qualified anchors and distinct hypothetical charges; common-owner marginal tax unresolved. Values {"creditChargeFY2025": 4475370, "recoveriesFY2024": 1138200, "recoveriesFY2025": 1354286, "netFeesFY2024": 8042248, "netFeesFY2025": 8771995}. `docs/fundamental-data-engine/dfr-05/tcb-bounded-economic-b5c8fe27/TCB_NORMALIZED_EARNINGS_CALIBRATION.md` New bounded credit-expense sensitivities; Recurring income, recoveries and funding.
- Uncollected loan interest and write-off note extraction. **EXISTS_BUT_NOT_MAPPED**. FY2024–FY2025, consolidated, million VND; available by unverified; cutoff evidence IDs none. Retained text/OCR, verify column alignment, note amounts and publication date before use. Values {"FY2025UncollectedLoanInterest": 2908727, "FY2024UncollectedLoanInterest": 2397101}. `data/manual-extracted-pdf/notes/TCB.json` /documents/2/pages/78/text; physical p. 79 notes 38–39; /documents/2/pages/73/text p. 74 recoveries.
- Parent-only unpaid loan interest. **EXISTS_BUT_WRONG_SCOPE**. H1 2026, standalone parent, million VND; available by unverified; cutoff evidence IDs none. Retained note text; do not stack on group total. Values 3455720. `data/manual-extracted-pdf/notes/TCB.json` /documents/4/pages/64/text, p.65 note 37.

**Unresolved inputs** Complete cohort transition or loan-level crosswalk; reconciled recurring versus cyclical realization (EXISTENCE_NOT_VERIFIED).

**Smallest next action** Map FY2024/FY2025 and H1/Q3 note flows onto opening/closing core provisions. Reconcile write-offs, recoveries and nonaccruals by scope and tag unmapped transitions. Effort MEDIUM. Accepted N/R remains unchanged.

### FH-STRESS

**Objective** Downside survivability

**Canonical route** Canonical direct assessment where qualified; use exact source amendment.

**Required facts** Earnings, obligations, capital and sector

**Canonical bands** Fails plausible stress (0–0), Likely distressed financing (1–1), Severe stress vulnerability (2–2), Survives with material constraints (3–3), Resilient with manageable constraints (4–4), Robust survival without distressed capital actions (5–5)

**Approved alternatives** null; v1.2 public-data stress risk, max 4. WP2 v1.2 Method A can distinguish vulnerability without an ICAAP or a capital plan. Reuse the existing sensitivity as a capability, not its October assumptions or results.

**N/R rule and accepted dependency** Unsupported funding or capital response changes band when eligible routes do not support an allowed band. Incremental loss severity, existing provisions and usable mitigation could distinguish band 2 from band 3 but remain unresolved. economically supported stress severity and mitigation remain insufficient to select a defensible vulnerability or buffer band. The completed sensitivity is informative but does not resolve the material dependency. No further revision is required.

**Cause** Revision considered a 100–200 bp static loan shock. The Q3 ladder and targeted CIBG sensitivity add useful inputs from neighboring scopes, but stress amplitude and mitigation remain capable of changing the band. Primary RC05. Other causes RC03, RC06.

**Available inputs**

- Q3 balance sheet. **EXISTS_AND_USABLE**. 2026-09-30, Consolidated Q3 balance sheet, million VND; available by 2026-11-22; cutoff evidence IDs q3-balance. VERIFIED retained reviewed values; financial PDF pages 7–8. Values see the exact values in the matrix. `docs/fundamental-data-engine/tcb-scoring-readiness/2026-11-22/exec-c636021bde64b53de84eb66e/TCB_FH_BS_CA_DIL_CUTOFF_REVIEW.json` /fhBS/q3Financial, PDF pp. 7–8.
- Reported Q2/Q3 capital, asset quality and funding metrics. **EXISTS_AND_USABLE**. 2026-09-30, Consolidated issuer CAR, Tier 1, NPL, coverage, CASA and regulatory LDR, percent; available by 2026-11-22; cutoff evidence IDs q3-bank-metrics. CONSERVATIVE reported measures; funding and capital review required. Values see the exact values in the matrix. `docs/fundamental-data-engine/tcb-scoring-readiness/2026-11-22/exec-c636021bde64b53de84eb66e/TCB_FH_BS_CA_DIL_CUTOFF_REVIEW.json` /fhBS/issuerMetrics.
- H1 statement and regulatory mapped facts. **EXISTS_AND_USABLE**. 2026-06-30, Consolidated H1 financial and regulatory capital disclosures, million VND and percent as declared; available by 2026-11-22; cutoff evidence IDs h1-bank. VERIFIED historical mapped facts only. Values see the exact values in the matrix. `docs/fundamental-data-engine/tcb-scoring-readiness/2026-11-22/exec-c636021bde64b53de84eb66e/TCB_BANK_SOURCE_CATALOG.json` /facts and /documents.
- Regulatory capital ratios. **EXISTS_OUTSIDE_CURRENT_FREEZE**. FY2025 and H1 2026, regulatory consolidated, percent; available by 2026-11-22 (retained review by); cutoff evidence IDs none. Reviewed; CET1 unavailable. Values {"physicalPage": 6, "framework": "TT41_2016_BASEL_II", "CARPercent": {"2026-06-30": "14.95", "2025-12-31": "14.61"}, "Tier1Percent": {"2026-06-30": "14.06", "2025-12-31": "13.67"}, "CET1": null}. `docs/fundamental-data-engine/tcb-scoring-readiness/2026-11-22/exec-c636021bde64b53de84eb66e/TCB_FH_BS_EVIDENCE_REVIEW.json` /tables/regulatoryCapital, Pillar 3 p. 6.
- Q3 maturity ladder and adverse haircut. **EXISTS_OUTSIDE_CURRENT_FREEZE**. 2026-10-30, TCB historical research, million VND; available by 2026-11-22; cutoff evidence IDs none. CONSERVATIVE context only; prior bands and evidence availability must be reassessed. Values see the exact values in the matrix. `docs/fundamental-data-engine/tcb-scoring-readiness/2026-11-22/exec-c636021bde64b53de84eb66e/TCB_FIVE_PUBLIC_SOURCE_RUBRIC_REVIEW.json` /liquidity, Q3 note 42.3 PDF p. 84.
- CIBG and retail concentration and static credit sensitivity. **EXISTS_OUTSIDE_CURRENT_FREEZE**. 2026-10-30, TCB historical research, billion VND or percent; available by 2026-11-22; cutoff evidence IDs none. CONSERVATIVE context only; prior bands and evidence availability must be reassessed. Values {"loanTotalBillionVnd": 868473, "cibgLoanBillionVnd": 449428, "retailLoanBillionVnd": 364306, "cibgPercent": "51.7492", "retailPercent": "41.9479", "stressExpenseBillionVnd": ["2247.14", "4494.28"], "ltmPbtBillionVnd": 38068, "stressAsShareOfLtmPbtPercent": ["5.9030", "11.8059"]}. `docs/fundamental-data-engine/tcb-scoring-readiness/2026-11-22/exec-c636021bde64b53de84eb66e/TCB_FIVE_PUBLIC_SOURCE_RUBRIC_REVIEW.json` /segment and /rubrics/0.
- Historical core loan charge, recovery and income anchors. **EXISTS_OUTSIDE_CURRENT_FREEZE**. FY2024–FY2025, consolidated; bank-core where labelled, million VND; available by 2026-11-09 retained calibration; cutoff evidence IDs none. Historical reported/qualified anchors and distinct hypothetical charges; common-owner marginal tax unresolved. Values {"creditChargeFY2025": 4475370, "recoveriesFY2024": 1138200, "recoveriesFY2025": 1354286, "netFeesFY2024": 8042248, "netFeesFY2025": 8771995}. `docs/fundamental-data-engine/dfr-05/tcb-bounded-economic-b5c8fe27/TCB_NORMALIZED_EARNINGS_CALIBRATION.md` New bounded credit-expense sensitivities; Recurring income, recoveries and funding.
- RWA-constrained downside sensitivity. **EXISTS_OUTSIDE_CURRENT_FREEZE**. October cutoff model, consolidated regulatory constraint; common value output, billion VND or percent; available by 2026-11-22 retained campaign; cutoff evidence IDs none. Scenario assumptions, not observed capital response or November value. Values {"year1FundingAndProvisionShockBillionVnd": 4694.77, "NIMPercent": 3.68, "CARConstraintPercent": 15}. `docs/fundamental-data-engine/tcb-scoring-readiness/2026-11-22/exec-c636021bde64b53de84eb66e/TCB_BEAR_RWA_EARNINGS_SENSITIVITY.md` formula discussion and 4-case table.

**Unresolved inputs** Calibrated severity and interaction of incremental credit losses and accessible funding; treatment of existing provisions (EXISTENCE_NOT_VERIFIED).

**Smallest next action** Combine nonoverlapping core loan and funding shocks using dated historical ranges and maturities. Challenge provision overlap and mitigation accessibility; retain N/R if plausible results cross bands. Effort HIGH. Accepted N/R remains unchanged.

### GQ-FWD

**Objective** Forward growth durability

**Canonical route** Canonical direct assessment where qualified; use exact source amendment.

**Required facts** Current financial basis and horizon

**Canonical bands** Structural decline (0–0), Weak visibility/stagnation (1–1), Limited/cyclical (2–2), Moderate visibility (3–3), Good runway (4–4), High-confidence attractive multi-year runway (5–5)

**Approved alternatives** null; Forward growth profile max 4. WP3 Method A was explicitly considered after revision, within the limited freeze. Direct forecasts need stronger assumptions; a coherent public growth profile can use qualified operating drivers and counterevidence without complete funding forecasts.

**N/R rule and accepted dependency** Financing or operations assumptions fail when eligible routes do not support an allowed band. Transient margin, provision or volume effects cannot be distinguished from sustained customer or fee expansion. persistence of a material forward growth driver remains insufficiently evidenced. The bounded route has been considered and no permitted band is adequately established.

**Cause** Primary-bank customer gains of about 25%/28%, 9M digital growth 16.3% and NAPAS/payments material were already cited by BQ-MOAT or IC-POS, outside GQ-FWD’s input list. FY fee growth and TCBS outcomes provide further research leads. Rising funding cost and NPL can absorb the gains. Primary RC03. Other causes RC05.

**Available inputs**

- Q3 balance sheet. **EXISTS_AND_USABLE**. 2026-09-30, Consolidated Q3 balance sheet, million VND; available by 2026-11-22; cutoff evidence IDs q3-balance. VERIFIED retained reviewed values; financial PDF pages 7–8. Values see the exact values in the matrix. `docs/fundamental-data-engine/tcb-scoring-readiness/2026-11-22/exec-c636021bde64b53de84eb66e/TCB_FH_BS_CA_DIL_CUTOFF_REVIEW.json` /fhBS/q3Financial, PDF pp. 7–8.
- Reported Q2/Q3 capital, asset quality and funding metrics. **EXISTS_AND_USABLE**. 2026-09-30, Consolidated issuer CAR, Tier 1, NPL, coverage, CASA and regulatory LDR, percent; available by 2026-11-22; cutoff evidence IDs q3-bank-metrics. CONSERVATIVE reported measures; funding and capital review required. Values see the exact values in the matrix. `docs/fundamental-data-engine/tcb-scoring-readiness/2026-11-22/exec-c636021bde64b53de84eb66e/TCB_FH_BS_CA_DIL_CUTOFF_REVIEW.json` /fhBS/issuerMetrics.
- Reported earnings attributable to parent owners. **EXISTS_OUTSIDE_CURRENT_FREEZE**. 2026-09-30, Common parent reported earnings before welfare adjustment, VND; available by 2026-11-22; cutoff evidence IDs none. VERIFIED reported inputs and reproducible LTM; no normalization claim. Values {"scope": "OWNERS_OF_PARENT_BEFORE_WELFARE_ADJUSTMENT", "physicalPage": 10, "FY2025Vnd": "25290230000000", "9M2025Vnd": "18614668000000", "9M2026Vnd": "21964072000000", "LTMSep2026Vnd": "28639634000000", "formula": "FY2025 + 9M2026 - 9M2025", "sustainableOrdinaryEarningsVnd": null}. `docs/fundamental-data-engine/tcb-scoring-readiness/2026-11-22/exec-c636021bde64b53de84eb66e/TCB_VALUATION_EVIDENCE_AND_DOCUMENT_GAPS.json` /verifiedHistoricalResearch/parentNPAT, Q3 PDF p. 10.
- Primary-bank use, digital transactions, CASA and funding cost. **EXISTS_OUTSIDE_CURRENT_FREEZE**. 2026-10-30, TCB historical research, percent; declared observations; available by 2026-11-22; cutoff evidence IDs none. CONSERVATIVE context only; prior bands and evidence availability must be reassessed. Values see the exact values in the matrix. `docs/fundamental-data-engine/tcb-scoring-readiness/2026-11-22/exec-c636021bde64b53de84eb66e/TCB_REMAINING_FIVE_RUBRIC_RESEARCH_REVIEW.json` /rubrics/0.
- Industry and payments research, distinct denominators. **EXISTS_OUTSIDE_CURRENT_FREEZE**. 2026-10-30, TCB historical research, percent where stated; available by 2026-11-22; cutoff evidence IDs none. CONSERVATIVE context only; prior bands and evidence availability must be reassessed. Values see the exact values in the matrix. `docs/fundamental-data-engine/tcb-scoring-readiness/2026-11-22/exec-c636021bde64b53de84eb66e/TCB_FIVE_PUBLIC_SOURCE_RUBRIC_REVIEW.json` /rubrics/2–3.
- Historical core loan charge, recovery and income anchors. **EXISTS_OUTSIDE_CURRENT_FREEZE**. FY2024–FY2025, consolidated; bank-core where labelled, million VND; available by 2026-11-09 retained calibration; cutoff evidence IDs none. Historical reported/qualified anchors and distinct hypothetical charges; common-owner marginal tax unresolved. Values {"creditChargeFY2025": 4475370, "recoveriesFY2024": 1138200, "recoveriesFY2025": 1354286, "netFeesFY2024": 8042248, "netFeesFY2025": 8771995}. `docs/fundamental-data-engine/dfr-05/tcb-bounded-economic-b5c8fe27/TCB_NORMALIZED_EARNINGS_CALIBRATION.md` New bounded credit-expense sensitivities; Recurring income, recoveries and funding.
- Technology, TCBS and Techcom Life decisions and observed outcomes. **EXISTS_OUTSIDE_CURRENT_FREEZE**. 2026-10-30, TCB historical research, billion VND or percent; available by 2026-11-22; cutoff evidence IDs none. CONSERVATIVE context only; prior bands and evidence availability must be reassessed. Values see the exact values in the matrix. `docs/fundamental-data-engine/tcb-scoring-readiness/2026-11-22/exec-c636021bde64b53de84eb66e/TCB_REMAINING_FIVE_RUBRIC_RESEARCH_REVIEW.json` /rubrics/3.

**Unresolved inputs** Basis to distinguish durable forward demand/fee adoption from transient margin, volume or recovery effects (EXISTENCE_NOT_VERIFIED).

**Smallest next action** Qualify dated service/activity outcomes and recurring customer/fee mix for GQ-FWD, then test persistence jointly with credit, margin and capital capacity. Reuse observations without counting them as independent corroboration. Effort MEDIUM. Accepted N/R remains unchanged.

### IC-CYCLE

**Objective** Cycle position

**Canonical route** Canonical direct assessment where qualified; use exact source amendment.

**Required facts** Operating exposure and cycle history

**Canonical bands** Adverse normalized forward asymmetry (0–0), Balanced normalized forward asymmetry (1–1), Favorable normalized forward asymmetry (2–2)

**Approved alternatives** null; Cycle Exposure max 1. WP4 Method A Cycle Exposure needs affirmative positive and negative cycle signals. Method A was considered with frozen inputs. Balance-sheet resilience belongs to FH; industry peers and issuer-specific cycles must remain distinct.

**N/R rule and accepted dependency** Unresolved risk changes asymmetry when eligible routes do not support an allowed band. Earnings-source attribution and credit, margin and funding sensitivities remain insufficient. actual positive cycle exposure and the net adverse economic consequences cannot be distinguished sufficiently to support an allowed band. The original one-point proposal is withdrawn and the revised N/R is accepted.

**Cause** The revision removed the reliance on stable capital as upside. Reported profit is up, but its cyclical composition is unresolved. Q2/Q3 asset-quality deterioration and historical industry NIM samples are useful, with distinct sample definitions. Primary RC05. Other causes RC03, RC02.

**Available inputs**

- Q3 balance sheet. **EXISTS_AND_USABLE**. 2026-09-30, Consolidated Q3 balance sheet, million VND; available by 2026-11-22; cutoff evidence IDs q3-balance. VERIFIED retained reviewed values; financial PDF pages 7–8. Values see the exact values in the matrix. `docs/fundamental-data-engine/tcb-scoring-readiness/2026-11-22/exec-c636021bde64b53de84eb66e/TCB_FH_BS_CA_DIL_CUTOFF_REVIEW.json` /fhBS/q3Financial, PDF pp. 7–8.
- Reported Q2/Q3 capital, asset quality and funding metrics. **EXISTS_AND_USABLE**. 2026-09-30, Consolidated issuer CAR, Tier 1, NPL, coverage, CASA and regulatory LDR, percent; available by 2026-11-22; cutoff evidence IDs q3-bank-metrics. CONSERVATIVE reported measures; funding and capital review required. Values see the exact values in the matrix. `docs/fundamental-data-engine/tcb-scoring-readiness/2026-11-22/exec-c636021bde64b53de84eb66e/TCB_FH_BS_CA_DIL_CUTOFF_REVIEW.json` /fhBS/issuerMetrics.
- Reported earnings attributable to parent owners. **EXISTS_OUTSIDE_CURRENT_FREEZE**. 2026-09-30, Common parent reported earnings before welfare adjustment, VND; available by 2026-11-22; cutoff evidence IDs none. VERIFIED reported inputs and reproducible LTM; no normalization claim. Values {"scope": "OWNERS_OF_PARENT_BEFORE_WELFARE_ADJUSTMENT", "physicalPage": 10, "FY2025Vnd": "25290230000000", "9M2025Vnd": "18614668000000", "9M2026Vnd": "21964072000000", "LTMSep2026Vnd": "28639634000000", "formula": "FY2025 + 9M2026 - 9M2025", "sustainableOrdinaryEarningsVnd": null}. `docs/fundamental-data-engine/tcb-scoring-readiness/2026-11-22/exec-c636021bde64b53de84eb66e/TCB_VALUATION_EVIDENCE_AND_DOCUMENT_GAPS.json` /verifiedHistoricalResearch/parentNPAT, Q3 PDF p. 10.
- Industry and payments research, distinct denominators. **EXISTS_OUTSIDE_CURRENT_FREEZE**. 2026-10-30, TCB historical research, percent where stated; available by 2026-11-22; cutoff evidence IDs none. CONSERVATIVE context only; prior bands and evidence availability must be reassessed. Values see the exact values in the matrix. `docs/fundamental-data-engine/tcb-scoring-readiness/2026-11-22/exec-c636021bde64b53de84eb66e/TCB_FIVE_PUBLIC_SOURCE_RUBRIC_REVIEW.json` /rubrics/2–3.
- Classified loans and provision stock. **EXISTS_OUTSIDE_CURRENT_FREEZE**. FY2025 and H1 2026, TCB consolidated, million VND; available by 2026-11-22 (retained review by); cutoff evidence IDs none. Reviewed aggregate stocks, no loan-level transitions. Values see the exact values in the matrix. `docs/fundamental-data-engine/tcb-scoring-readiness/2026-11-22/exec-c636021bde64b53de84eb66e/TCB_FH_BS_EVIDENCE_REVIEW.json` /tables/assetQuality, H1 PDF pp. 50–52.
- Historical core loan charge, recovery and income anchors. **EXISTS_OUTSIDE_CURRENT_FREEZE**. FY2024–FY2025, consolidated; bank-core where labelled, million VND; available by 2026-11-09 retained calibration; cutoff evidence IDs none. Historical reported/qualified anchors and distinct hypothetical charges; common-owner marginal tax unresolved. Values {"creditChargeFY2025": 4475370, "recoveriesFY2024": 1138200, "recoveriesFY2025": 1354286, "netFeesFY2024": 8042248, "netFeesFY2025": 8771995}. `docs/fundamental-data-engine/dfr-05/tcb-bounded-economic-b5c8fe27/TCB_NORMALIZED_EARNINGS_CALIBRATION.md` New bounded credit-expense sensitivities; Recurring income, recoveries and funding.
- CIBG and retail concentration and static credit sensitivity. **EXISTS_OUTSIDE_CURRENT_FREEZE**. 2026-10-30, TCB historical research, billion VND or percent; available by 2026-11-22; cutoff evidence IDs none. CONSERVATIVE context only; prior bands and evidence availability must be reassessed. Values {"loanTotalBillionVnd": 868473, "cibgLoanBillionVnd": 449428, "retailLoanBillionVnd": 364306, "cibgPercent": "51.7492", "retailPercent": "41.9479", "stressExpenseBillionVnd": ["2247.14", "4494.28"], "ltmPbtBillionVnd": 38068, "stressAsShareOfLtmPbtPercent": ["5.9030", "11.8059"]}. `docs/fundamental-data-engine/tcb-scoring-readiness/2026-11-22/exec-c636021bde64b53de84eb66e/TCB_FIVE_PUBLIC_SOURCE_RUBRIC_REVIEW.json` /segment and /rubrics/0.

**Unresolved inputs** Same-definition series tying demand, NIM and migration to through-cycle economics (EXISTENCE_NOT_VERIFIED).

**Smallest next action** Build a same-definition cycle panel from retained reporting windows and distinguish credit demand/payments volumes from temporary margin, fees and credit-cost effects. Effort MEDIUM. Accepted N/R remains unchanged.

### VAL-PRIMARY

**Objective** Primary valuation

**Canonical route** Canonical direct assessment where qualified; use exact source amendment.

**Required facts** Eligible price, shares and financials

**Canonical bands** Clearly overvalued (0–0), Very expensive (1–1), Expensive (2–2), Slightly expensive (3–3), Fair (4–4), Moderately attractive (5–5), Attractive (6–6), Very attractive (7–7), Deeply attractive (8–8)

**Approved alternatives** null; WP5 v2.0 analyst valuation subject to its direct/bounded prerequisites. WP5 v2.0 permits BANK residual income or justified P/B and a bounded fallback, subject to corroboration and input qualification. October models are historical or sensitivity only; no review found a valid November band.

**N/R rule and accepted dependency** Material price or model driver unsupported when eligible routes do not support an allowed band. Normalization, cost of equity and current price qualification can materially alter the valuation band. eligible price, comparable entitlement and economic valuation drivers are insufficient. Preserve the price qualification restriction separately.

**Cause** The November price exists. The December 2 capture does not prove CaféF availability by November 30. FY book is qualified for accounting, the Q3 bridge is derivable, and the stock dividend establishes an event count rather than a fully reviewed cutoff denominator. Historical comparables and draft model outputs cannot fill those predicates. Primary RC06. Other causes RC05, RC03.

**Available inputs**

- Exact November 30 CaféF raw close. **EXISTS_BUT_NOT_QUALIFIED**. 2026-11-30, TCB HOSE exact daily session, thousand VND/share; normalized VND/share; available by 2026-12-02T15:01:49.867618+00:00; cutoff evidence IDs none. Raw row exists. December 2 receipt does not establish provider availability by cutoff; excluded from immutable WR01 freeze. October close is stale.. Values {"native": 20.35, "normalizedVnd": 20350, "receipt": "2026-12-02T15:01:49.867618+00:00", "responseSha256": "bf4a5aa21d4b18ce22157c7d5fce1f601b20ca68bc2747d6c64bc6c4aed1c1ec"}. `data/market-history/cafef/TCB.json` /prices/1/raw/GiaDongCua; retained response /Data/Data/0/GiaDongCua.
- October stock dividend share bridge. **EXISTS_AND_USABLE**. 2026-10-30, TCB issuer post-issue outstanding shares, shares; available by 2026-11-22; cutoff evidence IDs stock-dividend. VERIFIED event only; subsequent changes and investor entitlement require own review. Values {"outstandingBefore": "7086240414", "sharesIssued": "3543115125", "outstandingAfter": "10629355539", "effectiveDate": "2026-10-30", "publicationDate": "2026-11-10"}. `docs/fundamental-data-engine/tcb-scoring-readiness/2026-11-22/exec-c636021bde64b53de84eb66e/TCB_VERIFIED_SHARE_CHANGE.json` /outstandingBefore, /sharesIssued, /outstandingAfter.
- Stock dividend BVPS bridge and separate ESOP status. **EXISTS_OUTSIDE_CURRENT_FREEZE**. 2026-10-30 with Q3 book anchor, parent-attributable accounting equity, VND and shares; available by 2026-11-22 (retained review by); cutoff evidence IDs none. Pro-forma event bridge; November ESOP effective terms remain unresolved for November cutoff. Values see the exact values in the matrix. `docs/fundamental-data-engine/tcb-scoring-readiness/2026-11-22/exec-c636021bde64b53de84eb66e/TCB_FH_BS_CA_DIL_CUTOFF_REVIEW.json` /caDIL.
- FY2025 ordinary accounting book and retained earnings. **EXISTS_OUTSIDE_CURRENT_FREEZE**. FY2025, parent-attributable, million VND; available by 2026-11-09 qualification record; cutoff evidence IDs none. Qualified accounting book within historical scope; tangible/distributable book unresolved. Values {"parentBook": 170044504, "retainedEarnings": 62773576}. `docs/fundamental-data-engine/dfr-05/tcb-assumption-qualification-4a205261/TCB_COMMON_EQUITY_BRIDGE.md` bridge table; consolidated FY2025 physical pp. 12, 70–71.
- Q3 accounting parent book. **DERIVABLE_FROM_EXISTING_DATA**. 2026-09-30, owners of parent, million VND; available by 2026-11-22 retained review; cutoff evidence IDs q3-balance. Accounting bridge; qualified valuation and same-date BVPS still downstream. Values 187086971. `docs/fundamental-data-engine/tcb-scoring-readiness/2026-11-22/exec-c636021bde64b53de84eb66e/TCB_FH_BS_CA_DIL_CUTOFF_REVIEW.json` /fhBS/q3Financial totalEquity less nonControllingInterest; /caDIL/proRataStockDividend2026.
- Ordinary EPS numerator, average parent book, historical ROE. **EXISTS_OUTSIDE_CURRENT_FREEZE**. FY2025, owners of parent, VND or percent; available by 2026-11-22 (retained review by); cutoff evidence IDs none. Reported proxy; no sustainable-return calibration. Values see the exact values in the matrix. `docs/fundamental-data-engine/tcb-scoring-readiness/2026-11-22/exec-c636021bde64b53de84eb66e/TCB_VALUATION_ECONOMIC_INPUT_REVIEW.json` /historical.
- Reported earnings attributable to parent owners. **EXISTS_AND_USABLE**. 2026-09-30, Common parent reported earnings before welfare adjustment, VND; available by 2026-11-22; cutoff evidence IDs parent-earnings. VERIFIED reported inputs and reproducible LTM; no normalization claim. Values {"scope": "OWNERS_OF_PARENT_BEFORE_WELFARE_ADJUSTMENT", "physicalPage": 10, "FY2025Vnd": "25290230000000", "9M2025Vnd": "18614668000000", "9M2026Vnd": "21964072000000", "LTMSep2026Vnd": "28639634000000", "formula": "FY2025 + 9M2026 - 9M2025", "sustainableOrdinaryEarningsVnd": null}. `docs/fundamental-data-engine/tcb-scoring-readiness/2026-11-22/exec-c636021bde64b53de84eb66e/TCB_VALUATION_EVIDENCE_AND_DOCUMENT_GAPS.json` /verifiedHistoricalResearch/parentNPAT, Q3 PDF p. 10.
- VND equity cost research. **EXISTS_BUT_NOT_QUALIFIED**. historical 2025/26 calibration, VND model; provider vintage unresolved, percent; available by 2026-11-09 review; cutoff evidence IDs none. Historical auction and ERP references only, missing compatible base and systematic risk exposure. Values {"selectedKe": null, "countryRiskPremiumReferencePercent": 3.9, "totalEquityPremiumReferencePercent": 8.13}. `docs/fundamental-data-engine/dfr-05/tcb-bounded-economic-b5c8fe27/TCB_COST_OF_EQUITY_CALIBRATION.md` KE-S1, KE-S2, KE-S3.
- October nominal VND auction-yield anchor. **EXISTS_BUT_NOT_QUALIFIED**. October 2026, sovereign reference, percent; available by 2026-11-22 (retained review by); cutoff evidence IDs none. Auction yield only, no selected spot yield or cost of equity. Values see the exact values in the matrix. `docs/fundamental-data-engine/tcb-scoring-readiness/2026-11-22/exec-c636021bde64b53de84eb66e/TCB_VALUATION_EVIDENCE_AND_DOCUMENT_GAPS.json` /verifiedHistoricalResearch/vndGovernmentYield.
- FY2025 historical TCBS close as pricing-series lead. **EXISTS_BUT_NOT_QUALIFIED**. 2025-12-31, TCB historical session, provider-native undeclared; available by 2026-10-29 retained collection; cutoff evidence IDs none. Adjustment basis, native unit, complete action chain and beta calibration unresolved. Values 22789. `data/market-source/tcbs/2026-10-29T01-48-59.704Z-unified/5.13-TCB-history.raw.json` /data/47/close.
- Residual-income/justified P/B and independent sensitivity model. **EXISTS_OUTSIDE_CURRENT_FREEZE**. FY2025 anchors, parent common, percent; available by 2026-11-10 sandbox; cutoff evidence IDs none. Hypothetical only; original bear capital-infeasible and base/bull economically unqualified. Values {"illustrativeKe": [16, 13, 11], "illustrativeROE": [8, 14, 20], "illustrativePayout": [75, 70, 70]}. `docs/fundamental-data-engine/dfr-05/tcb-sandbox-v1-cf987271/TCB_SCENARIO_RESULTS.md` scenario table and capital-status notes.

**Unresolved inputs** Evidence that the retained November close was provider-available by the required cutoff, or a qualified exact alternate per existing policy (EXISTENCE_NOT_VERIFIED). Sustainable common ROE, equity discount rate and independent valuation cross-check (EXISTENCE_NOT_VERIFIED).

**Smallest next action** First seek existing exact-date publication evidence and reconcile November actions. In parallel, reuse BQ-EQ normalization and calibrate a defensible equity hurdle, then test residual income and an independent cross-check. Effort HIGH. Accepted N/R remains unchanged.

### VAL-RET

**Objective** Expected 5Y return

**Canonical route** Canonical direct assessment where qualified; use exact source amendment.

**Required facts** Raw price, entitlement and economics

**Canonical bands** Below 8% (0–1), 8% to below 12% (2–3), 12% to below 15% (4–5), 15% to below 18% (6–6), 18% to below 22% (7–7), At least 22% (8–8)

**Approved alternatives** null; WP5 v2.0 qualified shareholder IRR incl. v1.2 bound lineage. WP5 bounded IRR and same-basis no-rerating can remove a price dependency when the scale-free model qualifies. Reviewed N/R remains justified because neither coherent endpoints nor a single-band range are established.

**N/R rule and accepted dependency** Dependencies span incompatible bands when eligible routes do not support an allowed band. Reasonable forward assumptions could span incompatible return bands. qualified entry or scale-free economics, terminal common earnings, distributions and entitlement remain materially unresolved.

**Cause** The retained cash dividend predates the hypothetical November purchase. The October stock dividend cannot be counted again as a future entitlement. Price and share qualification overlap VAL-PRIMARY; normalized earnings also overlap, while terminal payout and dilution are distinct. Primary RC05. Other causes RC06, RC03.

**Available inputs**

- Exact November 30 CaféF raw close. **EXISTS_BUT_NOT_QUALIFIED**. 2026-11-30, TCB HOSE exact daily session, thousand VND/share; normalized VND/share; available by 2026-12-02T15:01:49.867618+00:00; cutoff evidence IDs none. Raw row exists. December 2 receipt does not establish provider availability by cutoff; excluded from immutable WR01 freeze. October close is stale.. Values {"native": 20.35, "normalizedVnd": 20350, "receipt": "2026-12-02T15:01:49.867618+00:00", "responseSha256": "bf4a5aa21d4b18ce22157c7d5fce1f601b20ca68bc2747d6c64bc6c4aed1c1ec"}. `data/market-history/cafef/TCB.json` /prices/1/raw/GiaDongCua; retained response /Data/Data/0/GiaDongCua.
- October stock dividend share bridge. **EXISTS_AND_USABLE**. 2026-10-30, TCB issuer post-issue outstanding shares, shares; available by 2026-11-22; cutoff evidence IDs stock-dividend. VERIFIED event only; subsequent changes and investor entitlement require own review. Values {"outstandingBefore": "7086240414", "sharesIssued": "3543115125", "outstandingAfter": "10629355539", "effectiveDate": "2026-10-30", "publicationDate": "2026-11-10"}. `docs/fundamental-data-engine/tcb-scoring-readiness/2026-11-22/exec-c636021bde64b53de84eb66e/TCB_VERIFIED_SHARE_CHANGE.json` /outstandingBefore, /sharesIssued, /outstandingAfter.
- Reported earnings attributable to parent owners. **EXISTS_AND_USABLE**. 2026-09-30, Common parent reported earnings before welfare adjustment, VND; available by 2026-11-22; cutoff evidence IDs parent-earnings. VERIFIED reported inputs and reproducible LTM; no normalization claim. Values {"scope": "OWNERS_OF_PARENT_BEFORE_WELFARE_ADJUSTMENT", "physicalPage": 10, "FY2025Vnd": "25290230000000", "9M2025Vnd": "18614668000000", "9M2026Vnd": "21964072000000", "LTMSep2026Vnd": "28639634000000", "formula": "FY2025 + 9M2026 - 9M2025", "sustainableOrdinaryEarningsVnd": null}. `docs/fundamental-data-engine/tcb-scoring-readiness/2026-11-22/exec-c636021bde64b53de84eb66e/TCB_VALUATION_EVIDENCE_AND_DOCUMENT_GAPS.json` /verifiedHistoricalResearch/parentNPAT, Q3 PDF p. 10.
- Issuer cash distribution and separate group cash flow. **EXISTS_AND_USABLE**. 2026-06-10, Issuer FY2025 cash distribution in 2026, VND unless labelled million VND; available by 2026-11-22; cutoff evidence IDs cash-dividend. VERIFIED scoped historical action; scheduled date is not an investor receipt. Values see the exact values in the matrix. `docs/fundamental-data-engine/tcb-scoring-readiness/2026-11-22/exec-c636021bde64b53de84eb66e/TCB_VALUATION_EVIDENCE_AND_DOCUMENT_GAPS.json` /verifiedHistoricalResearch/cashDividend; H1 p. 68, Q3 p. 12.
- Stock dividend BVPS bridge and separate ESOP status. **EXISTS_OUTSIDE_CURRENT_FREEZE**. 2026-10-30 with Q3 book anchor, parent-attributable accounting equity, VND and shares; available by 2026-11-22 (retained review by); cutoff evidence IDs none. Pro-forma event bridge; November ESOP effective terms remain unresolved for November cutoff. Values see the exact values in the matrix. `docs/fundamental-data-engine/tcb-scoring-readiness/2026-11-22/exec-c636021bde64b53de84eb66e/TCB_FH_BS_CA_DIL_CUTOFF_REVIEW.json` /caDIL.
- Residual-income/justified P/B and independent sensitivity model. **EXISTS_OUTSIDE_CURRENT_FREEZE**. FY2025 anchors, parent common, percent; available by 2026-11-10 sandbox; cutoff evidence IDs none. Hypothetical only; original bear capital-infeasible and base/bull economically unqualified. Values {"illustrativeKe": [16, 13, 11], "illustrativeROE": [8, 14, 20], "illustrativePayout": [75, 70, 70]}. `docs/fundamental-data-engine/dfr-05/tcb-sandbox-v1-cf987271/TCB_SCENARIO_RESULTS.md` scenario table and capital-status notes.
- RWA-constrained downside sensitivity. **EXISTS_OUTSIDE_CURRENT_FREEZE**. October cutoff model, consolidated regulatory constraint; common value output, billion VND or percent; available by 2026-11-22 retained campaign; cutoff evidence IDs none. Scenario assumptions, not observed capital response or November value. Values {"year1FundingAndProvisionShockBillionVnd": 4694.77, "NIMPercent": 3.68, "CARConstraintPercent": 15}. `docs/fundamental-data-engine/tcb-scoring-readiness/2026-11-22/exec-c636021bde64b53de84eb66e/TCB_BEAR_RWA_EARNINGS_SENSITIVITY.md` formula discussion and 4-case table.

**Unresolved inputs** Coherent terminal common earnings, payout, retention, dilution and contraction bounds (EXISTENCE_NOT_VERIFIED).

**Smallest next action** Reconcile starting and terminal earnings/share bases, stress permanent contraction and present conservative zero distribution credit where supported. Test whether a qualified scale-free return survives without the excluded quote. Effort HIGH. Accepted N/R remains unchanged.

### VAL-MOS

**Objective** Margin of safety

**Canonical route** Canonical direct assessment where qualified; use exact source amendment.

**Required facts** Eligible price and qualified value

**Canonical bands** Poor asymmetry (0–0), Thin/meaningful downside (1–1), Balanced/fair (2–2), Attractive asymmetry (3–3), Strong discount/contained downside/high evidence (4–4)

**Approved alternatives** null; WP5 v2.0 conservative intrinsic value interval. WP5 permits independent conservative value and downside review. Reuse tested stress/model mechanics without admitting the illustrative bear or assuming proof of capital support.

**N/R rule and accepted dependency** Value or market basis invalid when eligible routes do not support an allowed band. Joint credit, funding and capital pressure could materially change downside value. conservative common-equity value and a qualified comparable price remain insufficient.

**Cause** Retained sandbox downside is capital-infeasible; separate RWA-constrained sensitivities demonstrate methods but depend on assumed earnings and capital response, October price and an old share basis. No November MOS follows. Primary RC05. Other causes RC06, RC03.

**Available inputs**

- Exact November 30 CaféF raw close. **EXISTS_BUT_NOT_QUALIFIED**. 2026-11-30, TCB HOSE exact daily session, thousand VND/share; normalized VND/share; available by 2026-12-02T15:01:49.867618+00:00; cutoff evidence IDs none. Raw row exists. December 2 receipt does not establish provider availability by cutoff; excluded from immutable WR01 freeze. October close is stale.. Values {"native": 20.35, "normalizedVnd": 20350, "receipt": "2026-12-02T15:01:49.867618+00:00", "responseSha256": "bf4a5aa21d4b18ce22157c7d5fce1f601b20ca68bc2747d6c64bc6c4aed1c1ec"}. `data/market-history/cafef/TCB.json` /prices/1/raw/GiaDongCua; retained response /Data/Data/0/GiaDongCua.
- Q3 accounting parent book. **DERIVABLE_FROM_EXISTING_DATA**. 2026-09-30, owners of parent, million VND; available by 2026-11-22 retained review; cutoff evidence IDs q3-balance. Accounting bridge; qualified valuation and same-date BVPS still downstream. Values 187086971. `docs/fundamental-data-engine/tcb-scoring-readiness/2026-11-22/exec-c636021bde64b53de84eb66e/TCB_FH_BS_CA_DIL_CUTOFF_REVIEW.json` /fhBS/q3Financial totalEquity less nonControllingInterest; /caDIL/proRataStockDividend2026.
- October stock dividend share bridge. **EXISTS_AND_USABLE**. 2026-10-30, TCB issuer post-issue outstanding shares, shares; available by 2026-11-22; cutoff evidence IDs stock-dividend. VERIFIED event only; subsequent changes and investor entitlement require own review. Values {"outstandingBefore": "7086240414", "sharesIssued": "3543115125", "outstandingAfter": "10629355539", "effectiveDate": "2026-10-30", "publicationDate": "2026-11-10"}. `docs/fundamental-data-engine/tcb-scoring-readiness/2026-11-22/exec-c636021bde64b53de84eb66e/TCB_VERIFIED_SHARE_CHANGE.json` /outstandingBefore, /sharesIssued, /outstandingAfter.
- Residual-income/justified P/B and independent sensitivity model. **EXISTS_OUTSIDE_CURRENT_FREEZE**. FY2025 anchors, parent common, percent; available by 2026-11-10 sandbox; cutoff evidence IDs none. Hypothetical only; original bear capital-infeasible and base/bull economically unqualified. Values {"illustrativeKe": [16, 13, 11], "illustrativeROE": [8, 14, 20], "illustrativePayout": [75, 70, 70]}. `docs/fundamental-data-engine/dfr-05/tcb-sandbox-v1-cf987271/TCB_SCENARIO_RESULTS.md` scenario table and capital-status notes.
- RWA-constrained downside sensitivity. **EXISTS_OUTSIDE_CURRENT_FREEZE**. October cutoff model, consolidated regulatory constraint; common value output, billion VND or percent; available by 2026-11-22 retained campaign; cutoff evidence IDs none. Scenario assumptions, not observed capital response or November value. Values {"year1FundingAndProvisionShockBillionVnd": 4694.77, "NIMPercent": 3.68, "CARConstraintPercent": 15}. `docs/fundamental-data-engine/tcb-scoring-readiness/2026-11-22/exec-c636021bde64b53de84eb66e/TCB_BEAR_RWA_EARNINGS_SENSITIVITY.md` formula discussion and 4-case table.
- Q3 maturity ladder and adverse haircut. **EXISTS_OUTSIDE_CURRENT_FREEZE**. 2026-10-30, TCB historical research, million VND; available by 2026-11-22; cutoff evidence IDs none. CONSERVATIVE context only; prior bands and evidence availability must be reassessed. Values see the exact values in the matrix. `docs/fundamental-data-engine/tcb-scoring-readiness/2026-11-22/exec-c636021bde64b53de84eb66e/TCB_FIVE_PUBLIC_SOURCE_RUBRIC_REVIEW.json` /liquidity, Q3 note 42.3 PDF p. 84.

**Unresolved inputs** Independent conservative common-equity value on a viable combined downside path (EXISTENCE_NOT_VERIFIED).

**Smallest next action** Link qualified joint stress and common-book path to a defensible conservative valuation, then match qualified price and share basis. Remove duplicate shock deductions. Effort HIGH. Accepted N/R remains unchanged.

### RG-RISK

**Objective** Residual risk

**Canonical route** Canonical direct assessment where qualified; use exact source amendment.

**Required facts** Actual risk exposures and sector

**Canonical bands** HIGH (0–0), ELEVATED_WEAK (1–1), ELEVATED_CONTROLLED (2–2), MODERATE (3–3), LOW (4–4)

**Approved alternatives** null; WP6 approved research residual risk assessment. WP6 uses distinct residual loss channels. Prospective reasoned residual risk in the BANK precedents is scope-specific, not a blanket TCB authority or replacement for WP6. Current N/R is justified.

**N/R rule and accepted dependency** Capital impairment exposure changes band when eligible routes do not support an allowed band. Risk ownership and control effectiveness could change the residual-risk band. a distinct material residual loss channel and its mitigation remain insufficiently bounded.

**Cause** H1 table reports corporate RWA 697,348 before mitigation and 633,201 after; the 9.20% regulatory reduction is scoped mitigation, not an observed residual loss. Corporate exposure, NPL and funding are already owned by BQ/FH. Evidence does not justify counting them again. Primary RC05. Other causes RC03.

**Available inputs**

- Corporate RWA and realized regulatory mitigation. **EXISTS_AND_USABLE**. 2026-10-30, TCB historical research, billion VND or percent; available by 2026-11-22; cutoff evidence IDs public-rubric-review. CONSERVATIVE context only; prior bands and evidence availability must be reassessed. Values {"date": "2026-06-30", "scope": "CONSOLIDATED_REGULATORY", "table": 9, "corporateRwaBeforeBillionVnd": 697348, "corporateRwaAfterBillionVnd": 633201, "corporateRwaReductionPercent": "9.1987", "eligibleTableTotalBeforeBillionVnd": 1208430, "eligibleTableTotalAfterBillionVnd": 1121272}. `docs/fundamental-data-engine/tcb-scoring-readiness/2026-11-22/exec-c636021bde64b53de84eb66e/TCB_FIVE_PUBLIC_SOURCE_RUBRIC_REVIEW.json` /regulatoryRisk; H1 regulatory Table 9.
- Regulatory capital ratios. **EXISTS_OUTSIDE_CURRENT_FREEZE**. FY2025 and H1 2026, regulatory consolidated, percent; available by 2026-11-22 (retained review by); cutoff evidence IDs none. Reviewed; CET1 unavailable. Values {"physicalPage": 6, "framework": "TT41_2016_BASEL_II", "CARPercent": {"2026-06-30": "14.95", "2025-12-31": "14.61"}, "Tier1Percent": {"2026-06-30": "14.06", "2025-12-31": "13.67"}, "CET1": null}. `docs/fundamental-data-engine/tcb-scoring-readiness/2026-11-22/exec-c636021bde64b53de84eb66e/TCB_FH_BS_EVIDENCE_REVIEW.json` /tables/regulatoryCapital, Pillar 3 p. 6.
- CIBG and retail concentration and static credit sensitivity. **EXISTS_AND_USABLE**. 2026-10-30, TCB historical research, billion VND or percent; available by 2026-11-22; cutoff evidence IDs public-rubric-review. CONSERVATIVE context only; prior bands and evidence availability must be reassessed. Values {"loanTotalBillionVnd": 868473, "cibgLoanBillionVnd": 449428, "retailLoanBillionVnd": 364306, "cibgPercent": "51.7492", "retailPercent": "41.9479", "stressExpenseBillionVnd": ["2247.14", "4494.28"], "ltmPbtBillionVnd": 38068, "stressAsShareOfLtmPbtPercent": ["5.9030", "11.8059"]}. `docs/fundamental-data-engine/tcb-scoring-readiness/2026-11-22/exec-c636021bde64b53de84eb66e/TCB_FIVE_PUBLIC_SOURCE_RUBRIC_REVIEW.json` /segment and /rubrics/0.
- Reported Q2/Q3 capital, asset quality and funding metrics. **EXISTS_AND_USABLE**. 2026-09-30, Consolidated issuer CAR, Tier 1, NPL, coverage, CASA and regulatory LDR, percent; available by 2026-11-22; cutoff evidence IDs q3-bank-metrics. CONSERVATIVE reported measures; funding and capital review required. Values see the exact values in the matrix. `docs/fundamental-data-engine/tcb-scoring-readiness/2026-11-22/exec-c636021bde64b53de84eb66e/TCB_FH_BS_CA_DIL_CUTOFF_REVIEW.json` /fhBS/issuerMetrics.
- Q3 maturity ladder and adverse haircut. **EXISTS_AND_USABLE**. 2026-10-30, TCB historical research, million VND; available by 2026-11-22; cutoff evidence IDs public-rubric-review. CONSERVATIVE context only; prior bands and evidence availability must be reassessed. Values see the exact values in the matrix. `docs/fundamental-data-engine/tcb-scoring-readiness/2026-11-22/exec-c636021bde64b53de84eb66e/TCB_FIVE_PUBLIC_SOURCE_RUBRIC_REVIEW.json` /liquidity, Q3 note 42.3 PDF p. 84.

**Unresolved inputs** Size and control effectiveness of a material residual channel distinct from credit, funding and capital already assessed (EXISTENCE_NOT_VERIFIED).

**Smallest next action** First inventory eligible existing operational, related-party, conduct and concentration disclosures against rubric ownership. If no distinct channel is bounded, seek only channel-specific exposure and demonstrated controls. Effort HIGH. Accepted N/R remains unchanged.

### RG-UNC

**Objective** Thesis uncertainty

**Canonical route** Canonical direct assessment where qualified; use exact source amendment.

**Required facts** Material thesis dependencies

**Canonical bands** High uncertainty (0–0), Material manageable uncertainty (1–1), Narrow supported range (2–2)

**Approved alternatives** null; WP6 distinct uncertainty review. WP6 thesis sensitivity uses existing retained scenario mechanics; WP5 and FH can furnish reusable drivers once qualified. Rerating and economic assumptions need separate attribution.

**N/R rule and accepted dependency** Thesis-critical dependency prevents judgment when eligible routes do not support an allowed band. Material joint credit, funding and valuation assumptions remain unresolved. economically calibrated joint thesis sensitivity remains insufficient to distinguish the permitted uncertainty bands.

**Cause** Historical sensitivity capability already exists but has not yielded a qualified cross-driver range for the cutoff. Missing inputs cannot establish high uncertainty or zero. Primary RC04. Other causes RC05, RC06.

**Available inputs**

- Reported Q2/Q3 capital, asset quality and funding metrics. **EXISTS_AND_USABLE**. 2026-09-30, Consolidated issuer CAR, Tier 1, NPL, coverage, CASA and regulatory LDR, percent; available by 2026-11-22; cutoff evidence IDs q3-bank-metrics. CONSERVATIVE reported measures; funding and capital review required. Values see the exact values in the matrix. `docs/fundamental-data-engine/tcb-scoring-readiness/2026-11-22/exec-c636021bde64b53de84eb66e/TCB_FH_BS_CA_DIL_CUTOFF_REVIEW.json` /fhBS/issuerMetrics.
- Residual-income/justified P/B and independent sensitivity model. **EXISTS_OUTSIDE_CURRENT_FREEZE**. FY2025 anchors, parent common, percent; available by 2026-11-10 sandbox; cutoff evidence IDs none. Hypothetical only; original bear capital-infeasible and base/bull economically unqualified. Values {"illustrativeKe": [16, 13, 11], "illustrativeROE": [8, 14, 20], "illustrativePayout": [75, 70, 70]}. `docs/fundamental-data-engine/dfr-05/tcb-sandbox-v1-cf987271/TCB_SCENARIO_RESULTS.md` scenario table and capital-status notes.
- RWA-constrained downside sensitivity. **EXISTS_OUTSIDE_CURRENT_FREEZE**. October cutoff model, consolidated regulatory constraint; common value output, billion VND or percent; available by 2026-11-22 retained campaign; cutoff evidence IDs none. Scenario assumptions, not observed capital response or November value. Values {"year1FundingAndProvisionShockBillionVnd": 4694.77, "NIMPercent": 3.68, "CARConstraintPercent": 15}. `docs/fundamental-data-engine/tcb-scoring-readiness/2026-11-22/exec-c636021bde64b53de84eb66e/TCB_BEAR_RWA_EARNINGS_SENSITIVITY.md` formula discussion and 4-case table.
- Exact November 30 CaféF raw close. **EXISTS_BUT_NOT_QUALIFIED**. 2026-11-30, TCB HOSE exact daily session, thousand VND/share; normalized VND/share; available by 2026-12-02T15:01:49.867618+00:00; cutoff evidence IDs none. Raw row exists. December 2 receipt does not establish provider availability by cutoff; excluded from immutable WR01 freeze. October close is stale.. Values {"native": 20.35, "normalizedVnd": 20350, "receipt": "2026-12-02T15:01:49.867618+00:00", "responseSha256": "bf4a5aa21d4b18ce22157c7d5fce1f601b20ca68bc2747d6c64bc6c4aed1c1ec"}. `data/market-history/cafef/TCB.json` /prices/1/raw/GiaDongCua; retained response /Data/Data/0/GiaDongCua.

**Unresolved inputs** Joint scenario dependencies, dominance and credible adverse bounds (EXISTENCE_NOT_VERIFIED).

**Smallest next action** Reuse common stress/model sensitivity infrastructure to vary thesis-critical variables jointly, isolate dominant drivers and test whether uncertainty classification is robust. Effort MEDIUM. Accepted N/R remains unchanged.

### CA-REINV

**Objective** Reinvestment

**Canonical route** Canonical direct assessment where qualified; use exact source amendment.

**Required facts** Decisions, deployment and observed execution/outcomes

**Canonical bands** Repeated value destruction (0–0), Mixed/acceptable (1–1), Consistently accretive (2–2)

**Approved alternatives** PX04; REJ portfolio-level band 1; preserve distinct maximum prerequisite. Direct then PX04 then REJ. Revision considered grouped REJ using operating and execution evidence. PX04 still needs matched deployed resources and observed outcomes; exact project IRR is unnecessary. No October band carries.

**N/R rule and accepted dependency** No material deployment-to-outcome connection or scope break when eligible routes do not support an allowed band. Material deployment-to-outcome attribution remains insufficient for reasonable mixed deployment or an adverse zero. portfolio-level REJ has been substantively considered, but material allocation linkage remains unresolved. No historical band is carried.

**Cause** Technology spending rose about 31%, income per employee rose 6%, and TCBS pretax profit was about VND 7.1tn with IPO execution. The grouped outcomes remain valid, but expenses are not all deployed capital and contemporaneous movement does not establish attribution. Primary RC05. Other causes RC03, RC06.

**Available inputs**

- Technology, TCBS and Techcom Life decisions and observed outcomes. **EXISTS_AND_USABLE**. 2026-10-30, TCB historical research, billion VND or percent; available by 2026-11-22; cutoff evidence IDs incremental-rubric-review. CONSERVATIVE context only; prior bands and evidence availability must be reassessed. Values see the exact values in the matrix. `docs/fundamental-data-engine/tcb-scoring-readiness/2026-11-22/exec-c636021bde64b53de84eb66e/TCB_REMAINING_FIVE_RUBRIC_RESEARCH_REVIEW.json` /rubrics/3.
- Historical incremental earnings/capital windows. **EXISTS_AND_USABLE**. 2026-10-30, TCB historical research, million VND or percent; available by 2026-11-22; cutoff evidence IDs incremental-rubric-review. CONSERVATIVE context only; prior bands and evidence availability must be reassessed. Values see the exact values in the matrix. `docs/fundamental-data-engine/tcb-scoring-readiness/2026-11-22/exec-c636021bde64b53de84eb66e/TCB_REMAINING_FIVE_RUBRIC_RESEARCH_REVIEW.json` /incrementalReturns.
- Q3 balance sheet. **EXISTS_AND_USABLE**. 2026-09-30, Consolidated Q3 balance sheet, million VND; available by 2026-11-22; cutoff evidence IDs q3-balance. VERIFIED retained reviewed values; financial PDF pages 7–8. Values see the exact values in the matrix. `docs/fundamental-data-engine/tcb-scoring-readiness/2026-11-22/exec-c636021bde64b53de84eb66e/TCB_FH_BS_CA_DIL_CUTOFF_REVIEW.json` /fhBS/q3Financial, PDF pp. 7–8.

**Unresolved inputs** Material deployed resources, dates and bounded decision-specific benefit links for technology and TCBS; mature outcomes for Techcom Life where applicable (EXISTENCE_NOT_VERIFIED).

**Smallest next action** Try existing annual management disclosures for decision-linked resource amounts and outcomes. If unresolved, target the material technology or subsidiary bridge with the highest decision relevance, not all projects. Effort MEDIUM. Accepted N/R remains unchanged.

### CA-DIST

**Objective** Distribution

**Canonical route** Canonical direct assessment where qualified; use exact source amendment.

**Required facts** Parent cash and paid distributions

**Canonical bands** Evidence does not demonstrate disciplined distribution (0–0), Disciplined distribution/retention (1–1)

**Approved alternatives** null; WP7 bounded parent funding and distribution. WP7 direct and bounded distribution routes are eligible per method scope. Prospective reasoned distribution precedent does not transfer an ACB band, cash evidence or carry authorization. Issuer distribution is distinct from investor receipt.

**N/R rule and accepted dependency** Unqualified parent funding or shareholder benefit when eligible routes do not support an allowed band. Parent funding, eligible capital and retention requirements remain material. parent retention and distribution economics cannot be reconciled sufficiently to establish the binary discipline band.

**Cause** The VND 4.960368tn historical implied parent payout is distinguishable from VND 5.192634tn group dividends paid. Annual parent retention and separate regulatory capital exist, but the economic allocation bridge is not yet reconciled. Primary RC02. Other causes RC05, RC03.

**Available inputs**

- Issuer cash distribution and separate group cash flow. **EXISTS_AND_USABLE**. 2026-06-10, Issuer FY2025 cash distribution in 2026, VND unless labelled million VND; available by 2026-11-22; cutoff evidence IDs cash-dividend. VERIFIED scoped historical action; scheduled date is not an investor receipt. Values see the exact values in the matrix. `docs/fundamental-data-engine/tcb-scoring-readiness/2026-11-22/exec-c636021bde64b53de84eb66e/TCB_VALUATION_EVIDENCE_AND_DOCUMENT_GAPS.json` /verifiedHistoricalResearch/cashDividend; H1 p. 68, Q3 p. 12.
- FY2025 ordinary accounting book and retained earnings. **EXISTS_OUTSIDE_CURRENT_FREEZE**. FY2025, parent-attributable, million VND; available by 2026-11-09 qualification record; cutoff evidence IDs none. Qualified accounting book within historical scope; tangible/distributable book unresolved. Values {"parentBook": 170044504, "retainedEarnings": 62773576}. `docs/fundamental-data-engine/dfr-05/tcb-assumption-qualification-4a205261/TCB_COMMON_EQUITY_BRIDGE.md` bridge table; consolidated FY2025 physical pp. 12, 70–71.
- Reported earnings attributable to parent owners. **EXISTS_OUTSIDE_CURRENT_FREEZE**. 2026-09-30, Common parent reported earnings before welfare adjustment, VND; available by 2026-11-22; cutoff evidence IDs none. VERIFIED reported inputs and reproducible LTM; no normalization claim. Values {"scope": "OWNERS_OF_PARENT_BEFORE_WELFARE_ADJUSTMENT", "physicalPage": 10, "FY2025Vnd": "25290230000000", "9M2025Vnd": "18614668000000", "9M2026Vnd": "21964072000000", "LTMSep2026Vnd": "28639634000000", "formula": "FY2025 + 9M2026 - 9M2025", "sustainableOrdinaryEarningsVnd": null}. `docs/fundamental-data-engine/tcb-scoring-readiness/2026-11-22/exec-c636021bde64b53de84eb66e/TCB_VALUATION_EVIDENCE_AND_DOCUMENT_GAPS.json` /verifiedHistoricalResearch/parentNPAT, Q3 PDF p. 10.
- Regulatory capital ratios. **EXISTS_OUTSIDE_CURRENT_FREEZE**. FY2025 and H1 2026, regulatory consolidated, percent; available by 2026-11-22 (retained review by); cutoff evidence IDs none. Reviewed; CET1 unavailable. Values {"physicalPage": 6, "framework": "TT41_2016_BASEL_II", "CARPercent": {"2026-06-30": "14.95", "2025-12-31": "14.61"}, "Tier1Percent": {"2026-06-30": "14.06", "2025-12-31": "13.67"}, "CET1": null}. `docs/fundamental-data-engine/tcb-scoring-readiness/2026-11-22/exec-c636021bde64b53de84eb66e/TCB_FH_BS_EVIDENCE_REVIEW.json` /tables/regulatoryCapital, Pillar 3 p. 6.
- Q3 maturity ladder and adverse haircut. **EXISTS_OUTSIDE_CURRENT_FREEZE**. 2026-10-30, TCB historical research, million VND; available by 2026-11-22; cutoff evidence IDs none. CONSERVATIVE context only; prior bands and evidence availability must be reassessed. Values see the exact values in the matrix. `docs/fundamental-data-engine/tcb-scoring-readiness/2026-11-22/exec-c636021bde64b53de84eb66e/TCB_FIVE_PUBLIC_SOURCE_RUBRIC_REVIEW.json` /liquidity, Q3 note 42.3 PDF p. 84.

**Unresolved inputs** Parent retention/reinvestment and payout bridge to qualified surplus capital and accessible liquidity (EXISTENCE_NOT_VERIFIED).

**Smallest next action** Map actual parent equity movements and parent cash statements, distinguish group distributions and paid cash, then review capital/funding constraints and reinvestment alternatives. Effort MEDIUM. Accepted N/R remains unchanged.

### CA-DIL

**Objective** Dilution

**Canonical route** Canonical direct assessment where qualified; use exact source amendment.

**Required facts** Actual issue scope, terms, shares and entitlements

**Canonical bands** Material value-destructive dilution (0–0), Disciplined neutral/accretive issuance (1–1)

**Approved alternatives** PX05; REJ economic compensation proportionality. Direct then PX05 then REJ. Explicit zero-benefit transfer is a sensitivity; absence of proved benefits does not establish actual net harm. Bounded/REJ reasoning considered in the accepted assessment. Historical result likely remains N/R without defensible bounds.

**N/R rule and accepted dependency** Programme economics or safeguards too incomplete to judge proportionality when eligible routes do not support an allowed band. Multi-cohort materiality and benefits could reverse the binary conclusion. cumulative economic transfer, compensation proportionality and rights remain insufficiently resolved under canonical and REJ routes.

**Cause** 2023–25 issuance counts and FY2025 restricted-price scenarios are documented. Workforce turnover changed from 18% to 16%, with no cohort attribution. 2026 terms were outside the October review and need exact November effective-date checks. Pro-rata stock dividend is separate from a transfer to employees. Primary RC05. Other causes RC02, RC06.

**Available inputs**

- Historical ESOP economic threshold. **EXISTS_AND_USABLE**. 2026-10-30, TCB historical research, billion VND and percent; available by 2026-11-22; cutoff evidence IDs incremental-rubric-review. CONSERVATIVE context only; prior bands and evidence availability must be reassessed. Values see the exact values in the matrix. `docs/fundamental-data-engine/tcb-scoring-readiness/2026-11-22/exec-c636021bde64b53de84eb66e/TCB_REMAINING_FIVE_RUBRIC_RESEARCH_REVIEW.json` /esopBreakEvenSensitivity and /rubrics/4.
- Historical ESOP terms and workforce proxies. **EXISTS_OUTSIDE_CURRENT_FREEZE**. 2023–2025, issuer/workforce, shares, months, VND or percent; available by 2026-11-22 (retained review by); cutoff evidence IDs none. 2023 terms incomplete; all-staff turnover is not causal benefit. Values see the exact values in the matrix. `docs/fundamental-data-engine/tcb-scoring-readiness/2026-11-22/exec-c636021bde64b53de84eb66e/TCB_CA_DIL_ESOP_HISTORY_REVIEW.json` /issues, /workforce and /breakEvenPerParticipant2025Vnd.
- Event-aligned 2025 transfer and benefit thresholds. **EXISTS_OUTSIDE_CURRENT_FREEZE**. 2025-08-04, issuer, VND and shares; available by 2026-11-22 (retained review by); cutoff evidence IDs none. SHS quote is a reference; discounts and zero benefit are sensitivities, not fair value. Values see the exact values in the matrix. `docs/fundamental-data-engine/tcb-scoring-readiness/2026-11-22/exec-c636021bde64b53de84eb66e/TCB_CA_DIL_ESOP_ECONOMIC_SENSITIVITY.json` /preShares, /issuedShares, /issuePriceVnd, /scenarios.
- Stock dividend BVPS bridge and separate ESOP status. **EXISTS_OUTSIDE_CURRENT_FREEZE**. 2026-10-30 with Q3 book anchor, parent-attributable accounting equity, VND and shares; available by 2026-11-22 (retained review by); cutoff evidence IDs none. Pro-forma event bridge; November ESOP effective terms remain unresolved for November cutoff. Values see the exact values in the matrix. `docs/fundamental-data-engine/tcb-scoring-readiness/2026-11-22/exec-c636021bde64b53de84eb66e/TCB_FH_BS_CA_DIL_CUTOFF_REVIEW.json` /caDIL.
- October stock dividend share bridge. **EXISTS_AND_USABLE**. 2026-10-30, TCB issuer post-issue outstanding shares, shares; available by 2026-11-22; cutoff evidence IDs stock-dividend. VERIFIED event only; subsequent changes and investor entitlement require own review. Values {"outstandingBefore": "7086240414", "sharesIssued": "3543115125", "outstandingAfter": "10629355539", "effectiveDate": "2026-10-30", "publicationDate": "2026-11-10"}. `docs/fundamental-data-engine/tcb-scoring-readiness/2026-11-22/exec-c636021bde64b53de84eb66e/TCB_VERIFIED_SHARE_CHANGE.json` /outstandingBefore, /sharesIssued, /outstandingAfter.

**Unresolved inputs** 2023 complete terms and event-aligned price, November 2026 effective issuance terms, multi-cohort net benefits and aligned rights (EXISTENCE_NOT_VERIFIED).

**Smallest next action** Reconcile the event inventory and use existing PX05/REJ to calculate comparable transfer/materiality ranges. Retain N/R if plausible net offsets can reverse the band. Effort HIGH. Accepted N/R remains unchanged.

### CA-PSV

**Objective** Per-share value

**Canonical route** Canonical direct assessment where qualified; use exact source amendment.

**Required facts** Comparable equity, earnings, cash and shares

**Canonical bands** Evidence does not demonstrate real compounding (0–0), Real per-share compounding (1–1)

**Approved alternatives** null; WP7 matched shareholder economics. WP7 tests scope-consistent cycle-adjusted per-share compounding. Use the existing share and equity bridges and separate cash receipts. Unqualified annual action links can still prevent a conclusion after mapping.

**N/R rule and accepted dependency** Material shareholder basis changes trend when eligible routes do not support an allowed band. Normalization and dilution can materially change realized shareholder economics. comparable cycle-adjusted per-share economics remain insufficient for a defensible binary assessment.

**Cause** FY2025 EPS and common book, Q3 accounting book and a 1.5× stock-dividend bridge already exist. Raw per-share comparisons mix a weighted EPS denominator with ending shares and would confuse stock distributions with value destruction. Primary RC02. Other causes RC05, RC06.

**Available inputs**

- EPS and weighted-average denominator disclosures. **EXISTS_BUT_NOT_MAPPED**. FY2024–FY2025, owners of parent, VND/share and shares; available by unverified; cutoff evidence IDs none. Retained note text; weighted average EPS denominator is not ending outstanding shares. Values see the exact values in the matrix. `data/manual-extracted-pdf/notes/TCB.json` /documents/2/pages/76/text p.77 note 34; use EPS numerator from epsROE.
- Ordinary EPS numerator, average parent book, historical ROE. **EXISTS_OUTSIDE_CURRENT_FREEZE**. FY2025, owners of parent, VND or percent; available by 2026-11-22 (retained review by); cutoff evidence IDs none. Reported proxy; no sustainable-return calibration. Values see the exact values in the matrix. `docs/fundamental-data-engine/tcb-scoring-readiness/2026-11-22/exec-c636021bde64b53de84eb66e/TCB_VALUATION_ECONOMIC_INPUT_REVIEW.json` /historical.
- FY2025 ordinary accounting book and retained earnings. **EXISTS_OUTSIDE_CURRENT_FREEZE**. FY2025, parent-attributable, million VND; available by 2026-11-09 qualification record; cutoff evidence IDs none. Qualified accounting book within historical scope; tangible/distributable book unresolved. Values {"parentBook": 170044504, "retainedEarnings": 62773576}. `docs/fundamental-data-engine/dfr-05/tcb-assumption-qualification-4a205261/TCB_COMMON_EQUITY_BRIDGE.md` bridge table; consolidated FY2025 physical pp. 12, 70–71.
- Q3 accounting parent book. **DERIVABLE_FROM_EXISTING_DATA**. 2026-09-30, owners of parent, million VND; available by 2026-11-22 retained review; cutoff evidence IDs q3-balance. Accounting bridge; qualified valuation and same-date BVPS still downstream. Values 187086971. `docs/fundamental-data-engine/tcb-scoring-readiness/2026-11-22/exec-c636021bde64b53de84eb66e/TCB_FH_BS_CA_DIL_CUTOFF_REVIEW.json` /fhBS/q3Financial totalEquity less nonControllingInterest; /caDIL/proRataStockDividend2026.
- Reported earnings attributable to parent owners. **EXISTS_AND_USABLE**. 2026-09-30, Common parent reported earnings before welfare adjustment, VND; available by 2026-11-22; cutoff evidence IDs parent-earnings. VERIFIED reported inputs and reproducible LTM; no normalization claim. Values {"scope": "OWNERS_OF_PARENT_BEFORE_WELFARE_ADJUSTMENT", "physicalPage": 10, "FY2025Vnd": "25290230000000", "9M2025Vnd": "18614668000000", "9M2026Vnd": "21964072000000", "LTMSep2026Vnd": "28639634000000", "formula": "FY2025 + 9M2026 - 9M2025", "sustainableOrdinaryEarningsVnd": null}. `docs/fundamental-data-engine/tcb-scoring-readiness/2026-11-22/exec-c636021bde64b53de84eb66e/TCB_VALUATION_EVIDENCE_AND_DOCUMENT_GAPS.json` /verifiedHistoricalResearch/parentNPAT, Q3 PDF p. 10.
- October stock dividend share bridge. **EXISTS_AND_USABLE**. 2026-10-30, TCB issuer post-issue outstanding shares, shares; available by 2026-11-22; cutoff evidence IDs stock-dividend. VERIFIED event only; subsequent changes and investor entitlement require own review. Values {"outstandingBefore": "7086240414", "sharesIssued": "3543115125", "outstandingAfter": "10629355539", "effectiveDate": "2026-10-30", "publicationDate": "2026-11-10"}. `docs/fundamental-data-engine/tcb-scoring-readiness/2026-11-22/exec-c636021bde64b53de84eb66e/TCB_VERIFIED_SHARE_CHANGE.json` /outstandingBefore, /sharesIssued, /outstandingAfter.
- Stock dividend BVPS bridge and separate ESOP status. **EXISTS_OUTSIDE_CURRENT_FREEZE**. 2026-10-30 with Q3 book anchor, parent-attributable accounting equity, VND and shares; available by 2026-11-22 (retained review by); cutoff evidence IDs none. Pro-forma event bridge; November ESOP effective terms remain unresolved for November cutoff. Values see the exact values in the matrix. `docs/fundamental-data-engine/tcb-scoring-readiness/2026-11-22/exec-c636021bde64b53de84eb66e/TCB_FH_BS_CA_DIL_CUTOFF_REVIEW.json` /caDIL.
- Issuer cash distribution and separate group cash flow. **EXISTS_AND_USABLE**. 2026-06-10, Issuer FY2025 cash distribution in 2026, VND unless labelled million VND; available by 2026-11-22; cutoff evidence IDs cash-dividend. VERIFIED scoped historical action; scheduled date is not an investor receipt. Values see the exact values in the matrix. `docs/fundamental-data-engine/tcb-scoring-readiness/2026-11-22/exec-c636021bde64b53de84eb66e/TCB_VALUATION_EVIDENCE_AND_DOCUMENT_GAPS.json` /verifiedHistoricalResearch/cashDividend; H1 p. 68, Q3 p. 12.

**Unresolved inputs** Complete event-aligned ordinary per-share and cycle-adjusted series, including treasury and entitlement reconciliation (EXISTENCE_NOT_VERIFIED).

**Smallest next action** Map normalized comparative EPS and BVPS using event-date entitlement and scope. Reconcile opening/closing share counts and distinguish owner distributions and dilution before a separate cycle test. Effort MEDIUM. Accepted N/R remains unchanged.

## Integrity and next action

The three expected baseline digests matched, all 36 freeze source pins verified, and 33 baseline and protected files, including SQLite and selected TCB, ACB, FPT and VNM artifacts, were byte-identical before and after. SQLite `PRAGMA integrity_check` returned `ok`. No evidence freeze, production state, score, approval or methodology was modified.

CIO review is the next checkpoint. The proposed C2 qualification plan sequences retained normalization and share/price qualification first, then tests bounded growth, stress and valuation dependencies. No step of that plan ran.

[Machine-readable audit matrix](TCB_C1_NR_AUDIT_MATRIX.json) · [BANK capability matrix](TCB_C1_BANK_CAPABILITY_GAP_MATRIX.md) · [Proposed C2 plan](TCB_C2_SOLUTION_QUALIFICATION_PLAN.md)
