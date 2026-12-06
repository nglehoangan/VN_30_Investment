---
name: vn30-incremental-scoring
description: Prepare a successor to the latest published scorecard for one VN30 ticker at a new cutoff. Compare qualified evidence, reassess affected rubrics, and carry forward verified assessments through existing scoring and publication gates.
---

# VN30 incremental scoring

Accept exactly one ticker, a new explicit cutoff and an approved universe version. Use the [single-ticker contract](../vn30-rollout-orchestrator/references/single-ticker-contract.md) and qualified sector reference. Send multiple tickers through the sequential orchestrator. This workflow requires a strictly later cutoff than the baseline.

1. Resolve the newest authorized publication through the existing publication reader. Record scorecard identity, cutoff, publication and artifact hashes, and source, methodology, executable, dataset and review identities. A newer record with failed verification, revoked authority, missing lineage or no eligible baseline blocks incremental reuse. Use the normal first-assessment workflow if there has never been a valid publication.
2. Compare the new-cutoff admitted facts and selected sources with those consumed by the baseline. Reuse [S1–S5](../equity-s1-s5-assessment/SKILL.md), existing market, corporate-action and source-admission services, and the Future Evidence Register. Compare actual input values, dates, scope, definitions, freshness, hashes and authorizations. Distinguish display-only prices, newly available reports, revisions and effective events from formally admitted inputs. Keep separate economic and knowledge dates. Reject future leakage and flag unresolved conflicts.
3. Trace changes to rubric and shared-gate dependencies, including indirect ones. For example, a raw close change can affect VAL-RET and VAL-MOS, while a share-count change can also affect per-share history and valuation inputs. Check the actual sector rules and formulas before finalizing the affected set. If methodology, sector, authority or reusable evidence validity changed, widen the review to all dependent rubrics and gates.
4. For each carried-forward rubric, verify unchanged economics, unchanged applicable rule and evidence validity through the new cutoff. Record its previous disposition, supporting hashes and the reason reuse remains valid. Reassess everything else using the [one-pass coverage skill](../vn30-evidence-coverage-closure/SKILL.md). Preserve unresolved N/R as null where permitted and report any gating limitation.
5. Assemble a complete successor assessment with all applicable rubric dispositions and recompute totals, coverage, bounds and eligibility in the existing governed engine. Record old and new rubric points, the driver of each change, and coverage changes separately from economic score changes. Keep the prior publication immutable and use a new assessment identity, route and approval package tied to the new cutoff.
6. Run both reviews and read-only prepare. Require exact new route authorization before check and score. Require separate publication approval, then verify website readback using [publication hygiene](../vn30-scoring-publication-hygiene/SKILL.md). A dashboard update signal and the prior approval are insufficient for either write.

For handoff, show the latest published cutoff, newest qualified observation dates by source, changed evidence, affected rubrics, what was carried forward, remaining blockers and the next gate. A later market observation is a reassessment signal, not a new score or admission decision.

## Annual fundamentals and incremental research

Pin the latest admitted final FY separately from interim observations. Use the [SEGM v1.2 annual contract](../../docs/fundamental-data-engine/structural-evaluation-gaps/2026-11-23/SEGM_V12_ANNUAL_REASSESSMENT.md) to compare immutable prior and current evidence indexes through the read-only Prepare companion. Do not roll the FY forward for an interim filing. Preserve original known-at and publication clocks. Carry a review only when its basis, evidence and validity window still match. Pass the affected valuation and decision dependencies to the existing owner-approved model and decision workflows.

Use `--rubric-completion <diagnostic-packet>` on `tools/scoring/vn30_prepare_evaluation.py` to include the reviewed N/R inventory in read-only Prepare. Match ticker, cutoff, qualified sector and pinned universe to the native request. The companion result records research dispositions with no authority effect. The native successor still requires exact candidate pins, reviews and approval.

## Public-data assessment routes

Compare admitted evidence, calculated metrics and retained assessments first. Apply the relevant public route and record the route review during the one allowed evidence-improvement round. Follow the [Approved Baseline v1.0 and stopping rules](../../docs/03%20SCORING/PUBLIC_DATA_PROXY_SPECIFICATION_23_RUBRICS.md#evidence-discovery-workflow-and-stopping-rule).

## Governed category rollout

Category execution parameters use one ticker with `category`, `cutoff`, `methodologyVersion`, `priorAcceptedCategories` and `executionScope`. Resolve the cutoff and category from the approved candidate. Preserve prior accepted categories on identical inputs.

Retain the annual baseline and latest valid assessment separately from the incremental review, confirmed/provisional Effective Score and current eligibility. Recalculate affected operands only. Reassess financial positions at authoritative statements, debt-maturity rollover, new borrowing or repayment, cash or asset deterioration, covenant warning, distress, capital impairment and structural change. Block historical use when funding applicability or supported expiry fails. Preserve unresolved materiality separately from confirmed invalidation.

[Approved Financial Health baseline](../../docs/03%20SCORING/WP2_FINANCIAL_HEALTH_AMENDMENT_v1.0.json)

### Approved Financial Health A/B routes

If fresh qualified evidence enables B after A, prioritize the current B result, including an adverse downgrade. Document the route transition and rerun freshness and maturity applicability before carrying a prior score.

For FH-LIQ and FH-STRESS, apply the [approved v1.2 amendment](../../docs/03%20SCORING/WP2_FINANCIAL_HEALTH_ANALYST_RISK_v1.2.json) to one ticker and the requested Financial Health periods. Method B retains the canonical direct bands and takes priority. For eligible detail gaps, Method A assesses a distinct public-data risk profile, capped at 3/4 for FH-LIQ and 4/5 for FH-STRESS. Reuse the qualified source-bound financial product and sector normalization, including bank and property conventions. Preserve observed facts, calculations, estimates and scenario assumptions separately. Avoid repeat discovery.

Record an explicit analyst band or N/R before validation, with evidence for the selected conclusion, adjacent-band rationale, counterevidence disposition and limitations. Review whether each unresolved dependency affects that band. Never infer points from a ratio or treat unverified resources or actions as certain. Record the five confidence dimensions independently of points, and enforce the existing freshness, invalidation and historical eligibility checks. Carry method and band semantics through research consumers with no formal gate credit or assumed cross-route cardinal equivalence.

For BANK Method A, keep the reported capital/RWA date and entity scope visible when a newer maturity ladder or credit observation drives the scenario. Apply rollover only to the matching maturity bucket. Keep any residual liquidity gap separate from the modeled capital loss, and show replacement funding premiums as conditional costs. Credit additional assets or funding only after checking usability and overlap. A parent capital result using a consolidated shock is a conservative sensitivity. [ACB WP2 replay](../../docs/fundamental-data-engine/acb-wp2-financial-health/2026-11-30/ACB_WP2_FINANCIAL_HEALTH_RESOLUTION_REPORT.md) · [Approved ACB WP2 baseline](../../docs/fundamental-data-engine/acb-wp2-financial-health/2026-11-30/ACB_WP2_FINANCIAL_HEALTH_APPROVED_RESEARCH_BASELINE_v1.0.json). Retain the direct and analyst-risk method identities for Company Assessment. Reopen approved research on eligible material evidence. Keep genuine N/R distinct from outside scope.

[Historical v1.1 replay contract](../../docs/03%20SCORING/WP2_FINANCIAL_HEALTH_DUAL_ROUTE_v1.1.json)


### Approved Growth Quality research routes

For one ticker and an eligible cutoff, apply the [WP3 Growth Quality baseline](../../docs/03%20SCORING/WP3_GROWTH_QUALITY_AMENDMENT_v1.0.json). Use B first for History and Forward, and Direct → unchanged PX02 → Capital Productivity Profile for Incremental. Method A uses route-specific bands capped at 4/5, 4/5 and 3/5 respectively. Record proposals before validation and preserve sector normalization, confidence, counterevidence, method identity and research-only authority. Preserve the separate economic channels and mixed-route comparability limits.

Review adjusted historical growth continuity, new forward drivers, material disclosures, deployment and commissioning. Preserve scope and action comparability. An unbridged scope change can block a current productivity profile while allowing a separately eligible historical PROVISIONAL result.

For BANK Growth Quality, chain EPS from within-report restated pairs after proportional stock dividends. Keep fixed-share normalized earnings as a diagnostic series. Model lending and earning assets, NIM, provisions, deposits, common equity and RWA in distinct bridges. Show static regulatory capital alongside any sensitivity to recognition of retained earnings. Use aligned annual earnings/equity windows to test incremental productivity and preserve attribution limits. When the comparable current capital bridge is missing, keep direct N/R visible and apply the existing historical eligibility and materiality review. [ACB BANK replay](../../docs/fundamental-data-engine/acb-wp3-growth-quality/2026-11-30/ACB_WP3_GROWTH_QUALITY_RESOLUTION_REPORT.md)


### Approved Industry & Competitive Position research routes

Apply the [WP4 baseline](../../docs/03%20SCORING/WP4_INDUSTRY_COMPETITIVE_POSITION_AMENDMENT_v1.0.json) for one ticker, a pinned cutoff and sector. Use Direct before Public Industry Structure or Cycle Exposure. Competitive Position uses Direct → unchanged PX03 → Competitive Capability. Method A ceilings are 3/4, 3/4 and 1/2. Preserve canonical bands, sector normalization, source eligibility, counterevidence and confidence. Qualify evidence ownership against accepted BQ, FH and GQ. Keep shared observations distinct from independent corroboration and research separate from formal gates.

Refresh for changes in demand, competitive entry, customer access, delivery economics, industry regulation and cycle phase. Review economic associate exposure separately from reported consolidation. A stale cycle profile is ineligible for provisional carry.


### Approved Valuation & Forward Return research routes

For one ticker and the pinned cutoff, apply the [WP5 baseline](../../docs/03%20SCORING/WP5_VALUATION_FORWARD_RETURN_AMENDMENT_v1.0.json). Select the sector method, qualify the exact raw close and share basis, and distinguish reported or annualized earnings from supported normalized economics. Prefer detailed Method B, then bounded quantitative Method A with canonical ceilings 6/8, 6/8 and 3/4. Separate enterprise WACC, equity discount rate, shareholder IRR and investor hurdle rate.

Record assumption provenance, materiality, scope, downside, counterevidence and freshness before scoring. Preserve the scenario, no-rerating, reverse return and conservative impairment analyses. Sensitivities convey no scoring authority. A change in raw price requires fresh band assessment even when the financial model remains eligible. A material share or financial change requires model review. Retain genuine N/R and its dependency blockers. Bind predecessor Effective Scores through the serial cumulative workflow and retain reproducible research receipts. Preserve formal gates and publication restrictions.


### Valuation v1.1 external research and independent rubric eligibility

Use the [external research intake skill](../vn30-external-research-evidence/SKILL.md) for approved inputs only. Bind material dependencies, cross-check and adverse evidence per rubric/model/route/period. Keep publication eligibility, source-family revisions, investor corporate-action entitlement and terminal horizon traceable. Explicit zero dividend credit makes no payout prediction. Same-basis no-rerating may use the scale-free return when normalized economics, growth, dilution and contraction review qualify. Preserve independent conservative MOS, price-bound recalculation, sensitivity-only labels, exact replay and research authority.


### WP5 bounded shareholder IRR

For one ticker and cutoff, use the [scoped VAL-RET v1.2 amendment](../../docs/03%20SCORING/WP5_VALUATION_FORWARD_RETURN_AMENDMENT_v1.2.json). Distinguish qualified point, conservative case, single-band range, unexplained cross-band range and sensitivity only. Low or negative supported returns can score; zero points and N/R are distinct. Qualify the complete coherent uncertainty set, endpoints and material adverse cases. Review entitlement, terminal horizon, distribution credit and contraction. Use admitted analyst forecasts as evidence, and qualify material bounds independently. Exclude irrelevant model dependencies. Keep the existing cumulative workflow, price and share binding, counterevidence, model and band lineage, exact assessment record and research-only authority.

### WP5 v2.0 analyst-driven valuation

For one ticker and an eligible sector model, follow [RR01–RR20](../../docs/03%20SCORING/WP5_VALUE_INVESTING_ANALYSIS_AMENDMENT_v2.0.json). Pin a Data Freeze per period. Separate facts, reproducible calculations and analyst-generated estimates. Persist the model proposal and reasonableness challenge separately. External corroboration is optional. Classify material blockers RB01–RB05, allow a single revision, and bind the final economic disposition and limitations to the exact proposal. Preserve model-specific lineage, Method B priority, bounded return forms, five confidence dimensions, current-price Effective Score and existing research authority.

For BANK valuation, keep accounting common equity and regulatory capital on separate dated series. Feed capital-constrained loan and RWA paths into residual income and justified P/B. Keep the static capital counterfactual, qualified market entitlement, modeled payout and zero-credit IRR separately traceable. Carry linked earnings and exit sensitivities into WP6 and keep control-operation evidence distinct from related-party approval. Use observed pro-rata actions and deployed capital against dated outcomes for WP7. Preserve prior Effective Scores by hash in the cumulative research handoff. [ACB research example](../../docs/fundamental-data-engine/acb-wp5-wp6-wp7/2026-11-30/ACB_WP5_WP6_WP7_CONSOLIDATED_CIO_REVIEW.md)

### WP6 Risk & Governance research

Use the [RG01–RG20 amendment](../../docs/03%20SCORING/WP6_RISK_GOVERNANCE_AMENDMENT_v1.0.json) for one ticker, eligible sector and frozen information window. Preserve factual audit, governance, sanctions and veto evidence separately from judgments. Review public governance and distinct residual loss channels. Record the prior rubric owner and distinguish planned controls, implementation and demonstrated effectiveness at the assessment date. Recompute thesis sensitivities using eligible retained scenarios and record shared dependencies separately from score levels. Use RV01–RV06, RB01–RB05 and at most one revision. Apply Effective Score freshness and material-event rules. Preserve formal Stage 0, Hard Veto and Risk Policy status independently from research classifications.

### WP7 Capital Allocation Quality research

Use the [CA01–CA24 research amendment](../../docs/03%20SCORING/WP7_CAPITAL_ALLOCATION_AMENDMENT_v1.0.json) for one eligible ticker and sector. Freeze factual decisions, deployed capital, commissioning and attributable outcomes. Reconcile parent cash retention, paid distributions and buyback applicability. Separate new issuance, treasury transfers and pro-rata entitlement changes. Calculate event-aligned transfer, ESOP break-even benefits and sequential per-share effects. Prioritize detailed, unchanged PX04/PX05 and then applicable bounded routes. Bind both comparative share basis and distinct cycle-adjusted support before awarding binary maxima. Preserve any N/R and provisional origins in the complete 23-rubric display. Aggregate complete research totals only when all Effective Scores qualify, with existing formal authority kept separate.

### WP7 v1.1 bounded economic closure

Apply [CA25–CA34](../../docs/03%20SCORING/WP7_CAPITAL_ALLOCATION_AMENDMENT_v1.1.json) for one eligible ticker and sector. Group capital decisions only where deployed resources and observed economic outcomes support attribution. Consider the latest eligible parent cash assessment with a dated subsequent-event review. Keep the original date and direct N/R visible when provisional research carry applies. Distinguish unresolved scope or materiality from proven invalidation. Use event-aligned analyst valuation and benefit materiality with dated facts, economic bounds and share-entitlement reconciliation. Unknown ESOP offsets remain unknown. PX04/PX05, canonical maxima and formal gates continue to apply. Finalize the bounded review with at most one analyst revision.

### Targeted capital-allocation evidence updates

Audit retained materials first and distinguish extracted, unextracted, derivable, unused, missing and nonrequired inputs. Pin the narrow evidence inventory and its availability window. Match project identities and classify outcomes as financial, operational or execution evidence. For ESOP, verify each cohort's terms, KPI, rights, event dates, eligible raw prices and actual gross versus net proceeds. Use human-capital indicators as scoped proxies, calculate reverse benefit thresholds and challenge overlap across annual programmes. Stop after the authorized pass and preserve unaffected Effective Scores, proxy behavior and formal authority.

### Reasoned Economic Judgment v1.0

Track REJ methodology independently of canonical and legacy research semantics. Qualify dated applicability before preserving historical points, keep direct current N/R visible, and preserve confidence separately from points and validity. Only CA-REINV and CA-DIL have approved REJ research band semantics. See the [approved REJ baseline](../../docs/03%20SCORING/REASONED_ECONOMIC_JUDGMENT_v1.0.md).

### Unified research workflow reference

Distinguish first assessment, incremental evidence, material events, dated provisional review, annual baseline, methodology migration and full re-score. Reopen only approved affected rows; a quarterly filing does not by itself reopen all rubrics. [Unified methodology and precedence](../../docs/fundamental-data-engine/vn30-research-consolidation/fa01-fa05-v1.0/VN30_UNIFIED_RESEARCH_METHODOLOGY_v1.0.md) · [Skill responsibility matrix](../../docs/fundamental-data-engine/vn30-research-consolidation/fa01-fa05-v1.0/VN30_SKILL_RESPONSIBILITY_MATRIX.json)

## M1 reasoned risk assessment

Reopen the M1 gate only where dated new evidence or a changed material assumption affects its conclusion. Preserve prior issuer outcome and never port a pilot gate by carrying historical points. [Method and validator command](../../docs/fundamental-data-engine/fpt-m1-reasoned-risk-assessment/v1.0/M1_REASONED_RISK_ASSESSMENT_v1.0.md)

## Company Assessment purpose

Retain historical origin, direct N/R, dated applicability and review triggers for provisional Company Assessment credit. A research carry does not automatically grant a formal carry. [Separation contract](../../docs/fundamental-data-engine/scoring-investment-eligibility-separation/v1.0/SCORING_INVESTMENT_ELIGIBILITY_SEPARATION_v1.0.md)

### Shared membership and BANK refresh

Resolve the centrally maintained effective membership version from native Prepare. A cutoff inside qualified coverage reuses the same universe and authority. Use the concrete returned version on an exact candidate or replay. Verify constituent changes in the shared register once per effective event.

For a BANK successor, read back the exact predecessor dataset and preserve original fact IDs, hashes, reporting periods, source clocks and authorizations. Review the delta window, qualify the new raw close and share/action bridge, and bind unchanged facts by reference. Keep original validity on the predecessor evidence. A successor eligibility bridge must be verified by the consuming adapter before the new cutoff can use those facts. Company Assessment has independent dataset, method, substantive review, executable and publication bindings.

## Prospective reasoned risk and distribution research

For RG-RISK and CA-DIST, keep detailed and existing Method A results ahead of the isolated reasoned fallback. Preserve the full eligible predecessor result even when the fallback suggests more points. Bind the exact prospective research scope, dated evidence, separate proposal and review, materiality and historical applicability. Unknown exposure and missing disclosures cannot establish safety, harm or discipline. Keep genuine N/R if uncertainty could reverse the band. This candidate starts with isolated BANK validation. Preserve approved issuers and historical hashes, decline automatic rescoring, and escalate material correctness findings to CIO. Formal scoring and publication retain their separate authority requirements. [Methodology precedence v1.1](../../docs/fundamental-data-engine/vn30-research-consolidation/fa01-fa05-v1.0/VN30_METHODOLOGY_PRECEDENCE_AND_CONFLICT_REGISTER_v1.1.md)

## Targeted BANK evidence acquisition

For IC-POS, RG-RISK and CA-DIST, apply the [BANK evidence checklist](../../docs/fundamental-data-engine/acb-three-rubric-evidence/2026-11-30/BANK_TARGETED_EVIDENCE_CHECKLIST.md). Reuse retained documents and comparator definitions, retrieve only eligible missing sources, and resolve extraction gaps before evaluating the economics. Keep registered and outstanding shares separate and distinguish qualified no-event evidence from incomplete coverage. Execute eligible existing routes before using the authorized reasoned research fallback or retaining N/R.

## Public Information Financial Analyst Standard

Apply [PA01–PA05](../../docs/03%20SCORING/PUBLIC_INFORMATION_FINANCIAL_ANALYST_STANDARD_v1.0.json) inside the exact isolated research scope. Use latest eligible public statements and subsequent-event review. For treasury, use the separate documented treasury transfer category with disclosure and cancellation cross-checks. Evaluate whether a remaining gap can reverse the economic band. Keep observable emerging risk separate from actual loss. Preserve detailed, existing Method A and reasoned route priority, confidence, eligible zero and versioned historical carry. Keep formal and publication authority separate.

## BANK RG-RISK freshness-only research carry

After exact registration and execution authorization, use the [RG19a–h eligibility reference](../../docs/fundamental-data-engine/bank-rg-risk-freshness-amendment/2026-12-04/BANK_RG_RISK_IMPLEMENTATION_REPORT.md). Use an accepted, unexpired annual assessment, bound PA05, independently validated freshness-only finding and evidence-backed risk-perimeter continuity. Keep direct N/R, historical points, provisional effective classification, both confidence measures and original clocks. Suspend or invalidate reliance on the documented triggers. Keep WP7 distribution and dilution routes intact.

## Annual Baseline Continuity

Use the existing SEGM Prepare companion with `--annual-reassessment <packet> --annual-continuity-plan` to see KEEP, REASSESS or SUSPEND by dependency. A plan is read-only. Apply the existing rubric consumer, original validity and WR01 scope before any carry. Refresh cutoff-sensitive outcomes with the approved sector model when market, entitlement or model inputs change.

For BANK RG-RISK, the [approved retention-only clauses](../../docs/fundamental-data-engine/annual-baseline-continuity/2026-12-04/VN30_ANNUAL_BASELINE_CONTINUITY_AMENDMENT_PROPOSAL.md) require separate executable registration and issuer authorization. Bind the accepted annual assessment and scoped independent PA05 review. Authenticate original availability and clock precision, test ordering across date-only intervals and keep UNKNOWN explicit. Preserve direct N/R or NOT_RUN, provisional effective points, both confidence values and reassessment triggers.

### Annual receipt recovery

Keep an approved annual result as historical evidence when a later retention route cannot authenticate original receipt-to-approval ordering. Apply the route's existing DATE_ONLY and causal-proof rules to the exact records. A new verification timestamp cannot substitute for original receipt. A distinct retrospective annual lineage may reuse equivalent economics only after genuinely qualified new intake, independent equivalence review and exact new acceptance under the governing rubric. Preserve the original result and clocks. If eligibility remains substantively blocked after the authorized bounded review, close the remediation as genuine N/R and preserve partial research coverage. [TCB recovery example](../../docs/fundamental-data-engine/tcb-rg-risk-final-evidence/2026-12-04/TCB_RG_RISK_FINAL_ANNUAL_BASELINE_RECOVERY_REPORT.md)

For an owner-approved recovery preparation, pin the original accepted outcome, evidence and authority and distinguish retained-byte verification from an actual new source receipt. Prepare a separate equivalent annual lineage only with a qualified intake, independently checked fiscal period, control scope, facts, method, points and confidence, and actual receipt, admission, review and approval clocks. The owner's in-principle policy does not supply those receipts or an issuer grant. Then apply the existing rubric-specific continuation review to incremental changes. [Recorded recovery application](../../docs/fundamental-data-engine/tcb-rg-risk-final-evidence/2026-12-04/TCB_RG_RISK_APPROVED_RECOVERY_EXECUTION_REPORT.md)


## RG-RISK WP6 successor pilot

For the explicitly authorized isolated RG-RISK cycle, use the existing rollout Prepare for one ticker. Set `parameters.rubric` to `RG-RISK` and `parameters.validationMode` to `ISOLATED_CANDIDATE`. Prepare selects the candidate and sector mapping from the versioned research registry and binds the registry hash into the operation identity. Preserve exact source and independent review authority at execution. Existing RG-RISK route references above apply to their historical lineage during the pilot. PA and REA remain available for their separately governed rubric uses. The candidate has no prospective active selection until final CIO acceptance. Keep historical continuity downstream of direct assessment and route formal escalation through Risk Policy.

### Unified rubric resolution candidate planning

Use the existing one-ticker assessment Prepare with parameters `validationMode: UNIFIED_RESOLUTION_PLAN` and one canonical `rubric`. The returned scope binds the candidate catalog digest and grants no executable authority. Preserve native family selectors as compound operations. Resolve each prospective execution against exact method, version, source/review proof, sector and incoming-gap conditions. Keep the isolated WP6 v2.0.0 scoring candidate outside this chain.
