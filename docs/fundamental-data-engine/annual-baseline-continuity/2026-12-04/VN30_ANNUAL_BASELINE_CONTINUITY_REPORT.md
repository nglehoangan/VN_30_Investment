# VN30 annual baseline continuity and material-change scoring

**Existing annual retention is available for eligible routes. TCB RG-RISK remains N/R.** A generic annual-first routing step can reuse existing SEGM and research orchestration. A retention-only WP6 path that consumes an accepted annual result without running the historical and current scorers requires exact owner approval. The two issues are separate.

## Governing rules and implementation

| Classification | Exact finding |
|---|---|
| EXISTING_CAPABILITY_NOT_INTEGRATED | SEGM v1.2 and the unified research methodology already support annual-first intake, dependency-scoped reassessment and retention. `evaluate_annual` accepts only CURRENT_FORMAL_VALUATION or HISTORICAL_PIT and is a read-only diagnostic. It keeps a prior assessment without a new direct result when `before && !impacted && eligible && _assessment(before,...)`. It verifies the prior basis hash, qualification, source dependencies and validity. An explicit valid assessment can also return KEEP when points are equal. These are different paths. Prior N/R stays unrated. [SEGM contract](../../structural-evaluation-gaps/2026-11-23/SEGM_V12_ANNUAL_REASSESSMENT.md) · [Selector](../../../../tools/scoring/annual_reassessment.py:215) · [Unified lifecycle](../../vn30-research-consolidation/fa01-fa05-v1.0/VN30_UNIFIED_RESEARCH_METHODOLOGY_v1.0.md:15) |
| IMPLEMENTATION_MISMATCH | The workflow's economic routing and the WR01 implementation's evidence-routing granularity differ. `assessment_scope` uses dependency or alternate-route pin differences plus documented material changes, and requires dated reviews for all unaffected rows. A lineage-only pin change can therefore require an affected submission. SEGM distinguishes `LINEAGE_OR_TIME_CHANGED` from changed values, yet even that label does not clear SEGM's impacted flag. This is an orchestration granularity issue. The approved WR01 predicates remain binding. In particular, its accepted WR01-only predecessor contract and strictly earlier cutoff exclude the same-cutoff WP7 TCB successor. [WR01 scope](../../../../tools/scoring/vn30_research_worker.py:83) · [SEGM materiality](../../../../tools/scoring/annual_reassessment.py:196) |
| EXPLICIT_METHODOLOGY_RESTRICTION | WP6 RG11–RG14 separate risk ownership, implemented and evidenced-effective controls, material-event evidence and residual risk. RG18 requires bounded review; RG19 separates direct zero, N/R and eligible carry. Legacy `resolveRiskEffectiveScore` requires null direct points, prior numeric points, earlier historical cutoff, in-horizon reviewed applicability, no material event, monitor-only findings and gaps limited to `ROUTE_NOT_SUPPORTED`. Registered RG19a–h permits the specific BANK exception only with actual direct outcome gap, bound PA05, independent freshness-only review, comparable scope and active exact authorities. The adapter actually calls both direct evaluators before carry. [WP6 v1.0](../../../03%20SCORING/WP6_RISK_GOVERNANCE_AMENDMENT_v1.0.json) · [Legacy resolver](../../../../src/domain/current-scoring/risk-governance-research.ts:161) · [Approved WP6 addition](../../bank-rg-risk-freshness-amendment/2026-12-04/BANK_RG_RISK_FRESHNESS_CARRY_AMENDMENT_v1.1.0.md) · [Adapter](../../../../src/domain/current-scoring/bank-risk-freshness-carry.ts:57) |
| OWNER_DECISION_REQUIRED | An independent review of a valid annual baseline can guide future work now. Using that review to substitute for the actual direct and historical runs required by the registered WP6 branch, consuming date-only approval and receipt there, or overriding WR01 affected-pins rules requires its own exact approved contract and executable authority. No generic KEEP grants that permission. |

PA05 is a separate continuity finding. `assessPublicInformation` grants it only for a null candidate, no gaps, eligible historical continuity, an affirmative no-reversal determination and supported review evidence after scope and predecessor checks. Eligible detailed, Method A and reasoned direct scores retain precedence. BQ-EQ D19–D23 and its effective-score resolver separately allow provisional use for specified update-pending states when the baseline is valid and a new annual is not required. This rubric-specific D22 provision does not transfer to WP6. Several research adapters share the incremental helper, whose current implementation invokes the scorer and then applies new-annual, scope, affirmative evidence and material-impact predicates. Existing route semantics control classification. [PA05](../../../03%20SCORING/PUBLIC_INFORMATION_FINANCIAL_ANALYST_STANDARD_v1.0.json) · [PA05 executable](../../../../src/domain/current-scoring/public-information-assessment.ts:25) · [BQ-EQ D19–D23](../../../03%20SCORING/BQ_EQ_EFFECTIVE_SCORE_ADDENDUM_v1.2.json) · [Shared research helper](../../../../src/domain/current-scoring/research-incremental.ts:71)

## Reusable routing and smallest integration

1. Use one governed issuer/security, sector, cutoff and purpose. Pin the eligible annual report separately from the exact accepted annual research result, scope, method, evidence, authority and original expiry. Keep interim filings separate from the fiscal-year basis.
2. Before ordering work, compare the approved dependency map. Review changed values, scope, units, market, assumptions, corporate actions, material events and counterevidence. Record affirmative review by channel and classify unchanged, lineage-only, bounded material, substantive or unresolved. Treat omitted evidence as an explicit applicability question.
3. Use existing unchanged-row KEEP only if the actual consumer permits it. Preserve the historical evidence basis and provenance. Route a new eligible annual or substantive event to the affected rubric's authorized reassessment. Withhold the effective score when applicability is unresolved or ineligible. When a price or entitlement changes, use the existing sector model for affected outputs. An available eligible direct result, including zero, retains its existing priority.
4. Add the smallest integration at the existing single-ticker Prepare handoff. Surface SEGM dependency differences, applicable route and KEEP/REASSESS/SUSPEND work dispositions in the read-only research plan. Use existing route consumers and WR01 acceptance/expiry checks. Preserve WR01's exact scope and changed-pin rules. Keep any semantic-equivalence evidence in the plan unless a later exact executable approval expressly changes consumption. WP6 retention-only and precision changes require the proposal below. There is no general carry engine or new scoring band.

## Approved dependency map

**FY** means the row requires an eligible annual basis in SEGM and is marked for reassessment when the selected FY changes. All rows undergo reassessment on changes to their listed dependencies. Material issuer events are reviewed where relevant, including RG13. Market and model triggers are explicit. These are routing inputs. Each rubric retains its approved direct, proxy and carry conditions. [Exact mapping and FY set](../../../../tools/scoring/annual_reassessment.py:9) · [Research rubric matrix](../../vn30-research-consolidation/fa01-fa05-v1.0/VN30_23_RUBRIC_ASSESSMENT_MATRIX.json)

| Rubric | FY | Dependencies requiring review or recalculation |
|---|---|---|
| BQ-EQ | Yes | Returns, earnings, leverage. Apply sector normalization and applicable cost-of-capital evidence. |
| BQ-MOAT |  | Competitive position. Review segment, customer or control-perimeter changes material to the moat. |
| BQ-CASH | Yes | Cash flow and earnings. Review sector conversion and accounting scope. |
| BQ-RES |  | Competitive position, industry, earnings and stress. |
| FH-BS | Yes | Leverage, funding and asset quality. |
| FH-LIQ | Yes | Funding and cash flow, including material maturity, asset availability or committed-facility changes. |
| FH-STRESS | Yes | Stress, funding, leverage, cash flow and growth. |
| GQ-HIST | Yes | Growth, per-share history and effective corporate actions. |
| GQ-FWD |  | Growth, capital allocation and funding. |
| GQ-INC | Yes | Returns, growth and capital allocation. |
| IC-IND |  | Industry structure and industry-level or macroeconomic developments affecting it. |
| IC-POS |  | Competitive position and industry. |
| IC-CYCLE |  | Industry, growth and stress. Refresh relevant macro or cycle conditions. |
| VAL-PRIMARY | Yes | Earnings, cash flow, leverage, shares, corporate actions, cutoff price, growth, discount, terminal and scenario inputs. Refresh price-dependent comparisons with eligible raw close. |
| VAL-RET | Yes | VAL-PRIMARY dependency set plus distributions. Recalculate price-sensitive shareholder return. |
| VAL-MOS | Yes | VAL-PRIMARY dependency set. Recalculate price-sensitive margin of safety. |
| RG-GOV |  | Governance, including material reporting, oversight or related-party governance events. |
| RG-RISK |  | Governance, stress, funding, leverage and industry. Review distinct residual channels and control perimeter under WP6. |
| RG-UNC |  | Earnings, cash flow, growth, discount, terminal, scenarios, price, shares, actions and leverage. Recheck WP6 sensitivities on changed thesis inputs. |
| CA-REINV | Yes | Capital allocation and returns. |
| CA-DIST | Yes | Distributions, cash flow and funding. Review payout, feasibility and policy changes. |
| CA-DIL |  | Shares, corporate actions and capital allocation. Review actual issue and entitlement effects. |
| CA-PSV | Yes | Per-share history, shares, actions, capital allocation, earnings and cash flow. |

## Temporal precision

The approved source-publication contract can retain authenticated DATE_ONLY publication as a date and timezone, with an approved conservative boundary policy. SEGM's narrowly scoped CURRENT_FORMAL_VALUATION FY proof uses a marked date-only upper bound. Neither mechanism authorizes a WP6 date-only approval or receipt. The registered branch accepts date-level availability, then requires exact canonical UTC millisecond instants for review, approval and receipts, including historical outcome receipt before annual approval. TCB's historical approval and key receipts are date-only, with some on the same day. Even under the proposed interval rule their ordering is unproved without independently authenticated causal evidence. The TCBS retrieval is recorded at microsecond precision. It establishes retrospective retrieval only. Unknown first-public dates remain unknown. Historical PIT and current-knowledge eligibility remain under their existing contracts. [Source publication](../../../../src/domain/fundamentals/source-publication.ts:55) · [Availability](../../../../src/domain/fundamentals/availability.ts:70) · [SEGM FY proof](../../../../tools/scoring/annual_reassessment.py:88) · [WP6 clocks](../../../../src/domain/current-scoring/bank-risk-freshness-carry.ts:73)

## TCB material-change disposition

The approved FY2025 RG-RISK 2/4, confidence 6/10, remains valid history. No calendar expiry or verified deterioration was established in the retained work. November direct N/R and the prior limited PA05 pass are separate findings. Neither supplies a qualified retention review under WP6. Preserve the accepted WP7 predecessor at **22 numeric, 19 confirmed current, three provisional, 43 points over 96 assessed weight, full research score null**.

| Channel | Annual basis and verified change | Material-change disposition |
|---|---|---|
| Cybersecurity | FY2025 issuer reported zero availability impact for its detected event cohort. June Android screening is a verified, narrower implemented control. | Positive implementation monitor. Enterprise SOC population and continued implementation equivalence remain unverified. No requirement to obtain a fresh measured outcome solely for passage of time. Fraud and data-loss limitations persist. |
| Operations | Annual control was planned. August backup notice schedules a test. | Monitor a planned event. No proof of implementation or outcome and no verified material deterioration. |
| Fraud | FY mitigation of phishing/impersonation channels was implemented. Realized loss improvement is not established. | Android screening is limited counterevidence to presumed deterioration. Continued enterprise loss scope stays unverified. No verified band reversal. |
| Related party | Existing affiliate oversight and dealing. November TCBS depository approval adds a specific agency role. | Potential related-party pricing, recusal or operational conflict could transmit through a service or custody failure. Standalone derivative notionals rose from VND 7,666.500bn to 21,863.958bn across FY2025 and H1, but measure another channel and do not bound net loss or depository effects. The transaction-specific band impact remains unbounded. |
| Ecosystem | FY2025 already reflected the TCBS ownership shift. H1 reported about 79.82% and unchanged parent carrying cost. Subsidiary expansion creates shared service and data exposure questions. | Ownership stability supports a monitor for parent control. It does not bound shared-system incident propagation or changed control scope. Severity and band impact remain unresolved at the group level. |

The retention blocker is a missing affirmative enterprise control bridge and unresolved material applicability at the related-party and ecosystem perimeter. For the reasoned route, `MATERIAL_UNCERTAINTY_COULD_REVERSE` is triggered by a `COULD_REVERSE` row or a required unknown with no referenced qualified counterevidence under its exact predicate. The retained evidence documents credible channels and scale context. It establishes neither a deterioration event nor a loss cap. A supported monitor-only conclusion requires a qualified scope, safeguards or exposure bound that makes band reversal implausible. No thresholds were inferred, and no other rubric reopens. [Prior bounded economic and temporal review](../../tcb-rg-risk-successor/2026-12-04/TCB_RG_RISK_BOUNDED_INDEPENDENT_REVIEW_REMEDIATION_REPORT.md) · [Reasoned predicate](../../../../src/domain/current-scoring/reasoned-risk-distribution.ts:63)

The previous exact revision 1 probe was authorized and stopped first at missing `review.reviewedAt`. Current-branch PA05 did not run. The independent decision, revision lineage, supported clock provenance, enterprise comparability, bounded material exposure and horizon remain open. A new routing policy cannot supply those facts. [Revision 1 result](../../tcb-rg-risk-successor/2026-12-04/TCB_RG_RISK_AUTHORIZED_EXECUTION_RESULT_REV1.json)

## Regression specification

| Case | Required result |
|---|---|
| Valid annual and adequate review | Existing eligible KEEP, or provisional carry under the proposed WP6 branch only. Historical economics need no replay in that new branch. |
| New report absent, no event, sufficient affirmative coverage | Passage of time alone does not trigger reassessment. Apply original expiry. |
| Insufficient review | Suspend; no numeric effective score. |
| Verified material deterioration | Reassess affected rows or suspend pending evidence. |
| Credible band-reversing uncertainty | Block carry and record mechanism and plausible impact. |
| Changed or unbridged control population | Block WP6 carry even with PA05 true. |
| Newly eligible annual | Route dependent rows through required annual reassessment. |
| Changed cutoff price, shares or entitlement | Recalculate price-sensitive outputs in existing sector model. Preserve unrelated approved rows. |
| Date-only proof with nonoverlap or authenticated ordering | Qualify only in the proposed retrospective branch and retain original precision. |
| Ambiguous chronology | Reject overlapping intervals without proof. |
| Unknown availability | Reject where original publication qualification is mandatory. |
| Expired or revoked baseline | Suspend or invalidate. Never extend by chaining provisional results. |
| Eligible current numeric result including zero | Direct result retains priority. |
| Provisional output and confidence | Preserve historical points, band and confidence; independently record applicability confidence, direct N/R or NOT_RUN and original clocks. |
| Historical preservation | Verify FPT frozen hashes, ACB releases, TCB accepted predecessor and November WR01 byte pins, and no registry, database or publication change. Legacy WP6 routes retain their original behavior. |

This is a regression specification. No new scoring or implementation validation was run.

## Exact amendment and authority boundary

Existing approval is sufficient for the read-only routing handoff and existing rubric-specific consumers. A narrow prospective version is required to add a retention-only WP6 branch and precision-aware historical clocks. The consolidated draft covers ABC01–ABC06. It leaves WP6 v1.1.0 intact, creates no TCB exception and cannot clear the retained substantive TCB blockers. [Exact amendment text](VN30_ANNUAL_BASELINE_CONTINUITY_AMENDMENT_PROPOSAL.md)

> Approve exact VN30 Annual Baseline Continuity amendment v1.0.0, SHA-256 `1408d4c2647191194b4767f037601746e3f4f0eaa164bcd9726f172ba925dd0a`, for isolated retrospective research methodology only. This approves the amendment text. Implementation, executable registration, issuer execution and successor acceptance require separate authorization.
