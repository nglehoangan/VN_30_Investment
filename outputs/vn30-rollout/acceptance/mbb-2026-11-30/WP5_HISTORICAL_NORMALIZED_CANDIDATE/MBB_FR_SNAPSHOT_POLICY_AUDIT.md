# MBB financial reporting dependency audit and bounded policy amendment

Cutoff 2026-11-30. Reference candidate SHA-256 `540d67074bd72961f610f419221c90c65ba68aa3da1621bf690c66db4aff9248`. This audit used retained native receipts, workpapers, the CIO consolidation and both historical FR traces. The request ends at “Current snapshot publication.” The proposal below addresses the requested split without changing active rules.

## Root causes

- FR01 requires a financial reporting baseline. FR04 requires dated economic assessment where eligible baseline scores are missing. FR05–FR06 require chronological event processing and affected-rubric reassessment. FR08–FR10 govern inherited results. FR11 requires intermediate IDs and lineage. FR12 extends these requirements to every eligible entry point. Together they mandate the chronological plan. They do not say that every intermediate row must have an accepted numeric score.
- The 101 operations are a count of planned rubric operations marked `OUTSIDE_WP5_SCOPE` in the WP5-only trace, not 101 missing inputs to the cutoff proposals. The count is 20 at the March 10 baseline, eight at each of ten intervening disclosures, and one at the November 30 checkpoint. It follows from the baseline schedule, event dependency map and final market refresh in `annual_reassessment.py::financial_reporting_plan`.
- The separate all-rubric FR validation ended with 23 OPEN effective rows. Its final dispositions were 21 `FR_DATED_NATIVE_INPUT_UNBOUND` and two `FR_INDEPENDENT_ACCEPTANCE_REQUIRED`. These describe that execution and its dated bindings. None is a determined N/R or a rejection of the separately retained 23 cutoff proposals.
- `require_financial_execution` recomputes the plan from the index and requires every planned checkpoint, predecessor ID, row and required-operation proof. Its proof condition allows native evidence or prescribed OPEN reasons. `prepare_financial_profile` requires this trace even for a current-cutoff publication and verifies every effective row through `FinancialNativeAdapter.verify_predecessor`. That adapter requires a registered Campaign V2 grant and acceptance pin, reviewer key, signed proposal review and accepted research record. It does not consume the mixed Campaign V2/WP5 substantive record directly. The shared issuer additionally requires 100 rated weight for this issuance route.
- The acceptance clock is a separate blocker. `execute_financial_reporting.usable` requires `cutoff <= acceptedOn <= checkpoint <= expiresOn`. `prepare_financial_profile` applies the same ordering against the requested cutoff. A new acceptance dated after 30 November cannot qualify at that cutoff through this path. This conserves historical availability but must not be reused as the retrospective publication clock. Never backdate acceptance to satisfy it.

## Current proposal lineage

All 20 Campaign V2 records contain a cutoff-scoped analyst submission and native numeric proposal. The three WP5 rows contain isolated cutoff-native proposals using the November 30 raw close and retrospective share entitlement. No reviewed row was sourced as an inherited effective score. Historical facts, financial series, issuer observations and retained calculations remain inputs to direct assessment. The table describes proposal support and limitations. Governed effective-score admission remains pending for all 23.

| Rubric | Points | Cutoff proposal support and boundary |
|---|---:|---|
| BQ-EQ | 3/8 | Direct normalized profitability and hurdle assessment using historical book and FY/Q3 earnings. Hurdle and persistence remain estimates. |
| BQ-MOAT | 2/6 | Direct prospectus-based H1 digital distribution and realized revenue. Single-period evidence does not establish cohort retention or durable moat. |
| BQ-CASH | 3/6 | Direct BANK cash recognition and cash-to-earnings reconciliation. Distributability and maintenance capex remain bounded. |
| BQ-RES | 2/5 | Direct FY/H1/Q3 operating resilience workpaper. Funding, property exposure and MBV constrain the judgment. |
| FH-BS | 3/6 | Direct historical capital plus Q3 accounting assessment. June consolidated CAR/CET1 remains deferred. |
| FH-LIQ | 2/4 | Direct analyst funding and liquidity-risk route. No full regulatory liquidity conclusion. |
| FH-STRESS | 2/5 | Direct runoff and credit-cost sensitivity. No formal regulatory capital or survival certification. |
| GQ-HIST | 2/5 | Direct FY24/FY25 and Q3 growth comparison. Provision and share-basis limitations remain. |
| GQ-FWD | 2/5 | Direct deposit-led scenario. Growth depends on funding and credit quality. |
| GQ-INC | 2/5 | Direct historical book and interim earnings analysis. Issuance and attribution restrict causal incremental ROE. |
| IC-IND | 2/4 | Direct sector growth, competition and credit-risk assessment using retained macro and sector observations. |
| IC-POS | 2/4 | Direct digital distribution and efficiency evidence. No durable peer-superiority finding. |
| IC-CYCLE | 1/2 | Direct sector and Q3 cyclical assessment. Credit growth is not extrapolated. |
| RG-GOV | 2/4 | Direct FY disclosure, audit and November resolution evidence. Governance effectiveness and fairness remain bounded. |
| RG-RISK | 1/4 | Direct MBV receivable exposure and recovery-channel analysis. References governance coverage to avoid double counting. No observed loss or impairment. |
| RG-UNC | 0/2 | Direct dated market, normalized earnings and coherent sensitivities. Reuses BQ-EQ hurdle calculations, not its score. No WP5 score substitution. |
| CA-REINV | 1/2 | Direct historical investment and Q3 reinvestment findings. Economic attribution remains directional. |
| CA-DIST | 0/1 | Direct distributions and capital-raising discipline. Zero reflects the assessed pattern, with no statutory violation finding. |
| CA-DIL | 1/1 | Direct completed stock and rights action analysis. Pending private placement is excluded from completed-action economics. Holder-specific fairness is unverified. |
| CA-PSV | 1/1 | Direct adjusted annual per-share compounding. Evidence does not establish full-cycle persistence. |
| VAL-PRIMARY | 5/8 | Direct isolated Method A on the November price and entitlement basis. Historical valuation and forecast inputs do not constitute a carried score. |
| VAL-RET | 2/8 | Direct isolated Method A conservative bounded-return case at cutoff. Retained forecast, funding and dilution assumptions remain conditional. |
| VAL-MOS | 0/4 | Direct isolated Method A downside assessment at cutoff. Native numeric zero is distinct from inability to assess. |

## Candidate amendment for Owner decision

1. Add explicit `CURRENT_SNAPSHOT_SCORING` and `CONTINUOUS_HISTORICAL_SCORING` modes. Preserve FR01–FR02 and current material-event review in both. For a current snapshot, T1 is a reporting/evidence baseline. FR04 does not require backfilled assessments at T1 for independently qualified direct T2 results. FR05–FR06 require a reviewed chronological disclosure inventory and impact mapping through T2, without generating intermediate scores solely for publication. FR11 retains the source, clocks, methodology, native output and review lineage of each T2 row, with history links only where genuinely used. FR12 enforces the selected mode.
2. In a current snapshot, qualified direct T2 results, including zero, take precedence. For a direct OPEN row, keep FR08–FR10 applicability mandatory wherever an eligible inherited candidate exists. Inherited rows require an exact accepted predecessor, compatibility, expiry, adverse-evidence and supersession checks and, where applicable, refreshed market data and entitlement. Without eligible direct or inherited coverage, retain OPEN or independently qualified N/R. Existing formal coverage rules still apply.
3. Use a separately registered snapshot receipt discriminator. Bind issuer, cutoff, purpose, disclosure inventory, all disposition rows, evidence, actual authorization, all methodology/executable pins, actual accepted-on timestamps and authorized destination. The Company consumer validates the discriminator before dispatch and checks each row according to direct or inherited provenance. The existing continuous receipt remains unchanged and continues to require the complete checkpoint sequence.
4. Use separate economic cutoff, evidence availability, execution, acceptance and publication clocks. Never backdate a signature, review or receipt. A permitted retrospective evidence qualification must identify the post-cutoff evidence and its limited use. Any retrospective score published later remains ineligible as a historical PIT signal unless an existing independent PIT contract proves availability at the historical decision timestamp. Historical PIT and backtesting controls remain unchanged.
5. Before activation, prove direct 23-row scoring with no bogus predecessor, qualified zero, OPEN with valid and invalid carry, absent and expired lineage, material invalidation, future-fact leakage, retrospective entitlement without PIT eligibility, acceptance after cutoff with actual chronology, wrong receipt mode, mixed executable provenance, legacy continuous replay, denied publication, and exact readback under authorized fixture and host tests. Preserve weights, bands, published artifacts and historical pins.

The amendment changes FR04–FR06 and FR11–FR12 applicability by explicit mode. It neither admits MBB results nor authorizes publishing them. The existing rule remains operative pending approval and implementation.
