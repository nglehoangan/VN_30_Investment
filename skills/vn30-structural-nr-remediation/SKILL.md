---
name: vn30-structural-nr-remediation
description: Diagnose existing N/R rubrics for one VN30 ticker in one bounded research pass. Reuse retained evidence and escalate structural blockers.
---

# Structural N/R remediation v1.0

Accept exactly one ticker, qualified sector, baseline cutoff and pinned universe version. Use the [single-ticker contract](../vn30-rollout-orchestrator/references/single-ticker-contract.md). The validator calls the prepare guard with the exact packet digest. Route multiple issuers through the [sequential orchestrator](../vn30-rollout-orchestrator/SKILL.md) at concurrency one.

1. Open the exact scorecard or official limited-coverage readback, its authority and its sector methodology. Record economic and knowledge clocks independently. Inventory existing N/R.
2. Perform one evidence-improvement pass. Read the [owner confirmation](../../docs/03%20SCORING/M3_M4_OWNER_SOURCE_CONFIRMATION_2026-11-16.md) and adjacent JSON. Trace retained evidence to the exact document revision, issuer, period, scope, unit, publication date, known-at clock, hash and locator. Apply original admission and purpose checks. Use [PDF JSON first](../read-pdf-json-first/SKILL.md) for targeted PDF work. Seek a specific new field only when retained inputs cannot answer it and a search could change the disposition.
3. Check all four causes, record all that apply and select one primary. Complete FUTURE_DATA_TEST with YES, NO or UNKNOWN, evidence and rationale. NO requires structural escalation. Set a specific qualifying reopening trigger.
4. Complete one resolution and validation review. Compare with approved sector topics and bands, challenge adjacent bands, verify against raw source for a mapping repair and check scope and clocks. Record VERIFIED for a defensible band, CONSERVATIVE at the minimum of the lowest supported approved band, or N/R with null points. End each row RESOLVED or ESCALATED. Version proposals and record blockers and approval requirements.
5. Retain one final diagnostic packet per execution and the decision matrix. Retry the same packet deterministically. A substantive new input or approved rule requires a separately scoped execution. Apply the existing assessment, trusted review, scoring and publication gates for any successor.

    # Historical ACB example. Use the requested ticker and its packet.
    python3 -B tools/scoring/structural_nr.py --ticker ACB --universe-version vn30-20260803-reviewed-20261115 --packet docs/fundamental-data-engine/structural-nr-remediation/2026-11-23/ACB_DIAGNOSTIC.json

The [governance contract](../../docs/03%20SCORING/STRUCTURAL_NR_REMEDIATION_v1.0.md) defines the validation rules. The tool reads pinned files and emits to stdout. A trusted orchestrator host can call diagnose(context, packet) with the packet digest bound in the prepared request, then return ticker-scoped evidence and blockers using the existing queue contract. The validator checks recorded reviews. Economic judgment and receipt verification remain with the designated reviewers and existing gates.

For gaps in Prepare, S5 inputs or M6.5 dependencies, use the [shared evaluation register](../../docs/03%20SCORING/STRUCTURAL_EVALUATION_GAPS_v1.0.md). Reuse the retained rubric diagnosis, map its cause to the shared taxonomy, and attach the scoped feasibility packet to read-only Prepare.

## Retained historical recovery

Use the admitted fact inventory before collecting another period. Match ticker, item ID, consolidation scope, period and source revision. Verify the stored hash before deriving a metric. Retain the original knowledge clock and source locator. Keep cash-flow and per-share comparisons on a comparable basis when consolidation or corporate actions change.

For valuation gaps, anchor sensitivities to retained observations or explicitly dated scenario assumptions. Keep as-reported run rates, reverse hurdles and illustrative cash-flow values separate from normalized valuation inputs. An uncertainty band may be supported by measured sensitivity even when fair value, return and margin-of-safety bands remain unresolved. Review the exact band and dependencies before proposing a successor.

For a new annual or interim observation, use the [SEGM v1.2 annual contract](../../docs/fundamental-data-engine/structural-evaluation-gaps/2026-11-23/SEGM_V12_ANNUAL_REASSESSMENT.md) to recover the latest eligible FY before reopening N/R. Review the affected rubrics only. A numeric conversion from N/R requires a new reviewed assessment, the approved band and admissible evidence for every mandatory topic.

For a combined Prepare readback, supply the same pinned packet through `--rubric-completion` to `tools/scoring/vn30_prepare_evaluation.py`. A mismatch with the native ticker, sector or cutoff blocks the companion. For annual inputs, require filing publication by the economic cutoff and apply the separate historical knowledge-time checks. Route any proposed proxy through an approved governed consumer.

## SEGM v1.3 research-to-scoring reconciliation

Pass `--research-bridge` alongside both `--annual-reassessment` and `--rubric-completion` in the single-ticker Prepare companion. The bridge checks the exact limited-score ID and hash against SQLite inventory, then emits all rubric dispositions and their review links. A research candidate with a supported band still needs topic-level assessment, independent reviews and exact successor approval. Use a pinned issuer publication-date proof to repair missing FY metadata for current-purpose diagnostics. Keep the original knowledge clock and historical PIT eligibility. Only reconstruct reported FCF from matched, admitted CFO and cash-capex cells. Reuse it across cash, stress and valuation reviews with the reported label.

## Public-data assessment routes

Apply the approved public route before reopening a structural N/R. Close with an exact reason and reopening trigger when the one bounded improvement cannot establish a band. Follow the [Approved Baseline v1.0 and stopping rules](../../docs/03%20SCORING/PUBLIC_DATA_PROXY_SPECIFICATION_23_RUBRICS.md#evidence-discovery-workflow-and-stopping-rule).

## Governed category rollout

Category execution parameters use one ticker with `category`, `cutoff`, `methodologyVersion`, `priorAcceptedCategories` and `executionScope`. Resolve the cutoff and category from the approved candidate. Preserve prior accepted categories on identical inputs.

Distinguish genuine economic N/R, eligible historical Effective Score, pending update, unresolved material impact, confirmed invalidation, expired assessment, obsolete completeness requirement, Prepare-to-Scoring integration defect, legitimate authority blocker and outside-scope rubric. Evidence discovery requires a specific unresolved economic dependency.

[Approved Financial Health baseline](../../docs/03%20SCORING/WP2_FINANCIAL_HEALTH_AMENDMENT_v1.0.json)

### Approved Financial Health A/B routes

Record why B detailed evidence is insufficient and whether A can independently establish a band. Do not switch to A to avoid adverse B evidence or treat uncertainty alone as failure.

For FH-LIQ and FH-STRESS, apply the [approved v1.2 amendment](../../docs/03%20SCORING/WP2_FINANCIAL_HEALTH_ANALYST_RISK_v1.2.json) to one ticker and the requested Financial Health periods. Method B retains the canonical direct bands and takes priority. For eligible detail gaps, Method A assesses a distinct public-data risk profile, capped at 3/4 for FH-LIQ and 4/5 for FH-STRESS. Reuse the qualified source-bound financial product and sector normalization, including bank and property conventions. Preserve observed facts, calculations, estimates and scenario assumptions separately. Avoid repeat discovery.

Record an explicit analyst band or N/R before validation, with evidence for the selected conclusion, adjacent-band rationale, counterevidence disposition and limitations. Review whether each unresolved dependency affects that band. Never infer points from a ratio or treat unverified resources or actions as certain. Record the five confidence dimensions independently of points, and enforce the existing freshness, invalidation and historical eligibility checks. Carry method and band semantics through research consumers with no formal gate credit or assumed cross-route cardinal equivalence. Keep genuine N/R distinct from outside scope.

[Historical v1.1 replay contract](../../docs/03%20SCORING/WP2_FINANCIAL_HEALTH_DUAL_ROUTE_v1.1.json)


### Approved Growth Quality research routes

For one ticker and an eligible cutoff, apply the [WP3 Growth Quality baseline](../../docs/03%20SCORING/WP3_GROWTH_QUALITY_AMENDMENT_v1.0.json). Use B first for History and Forward, and Direct → unchanged PX02 → Capital Productivity Profile for Incremental. Method A uses route-specific bands capped at 4/5, 4/5 and 3/5 respectively. Record proposals before validation and preserve sector normalization, confidence, counterevidence, method identity and research-only authority. Preserve the separate economic channels and mixed-route comparability limits.

Distinguish direct detail gaps, failed PX02, analyst N/R, rejected proposal, source or scope problems, eligible historical provisional scores, genuine N/R and outside scope. Evaluate alternate profiles before opening an evidence gap.


### Approved Industry & Competitive Position research routes

Apply the [WP4 baseline](../../docs/03%20SCORING/WP4_INDUSTRY_COMPETITIVE_POSITION_AMENDMENT_v1.0.json) for one ticker, a pinned cutoff and sector. Use Direct before Public Industry Structure or Cycle Exposure. Competitive Position uses Direct → unchanged PX03 → Competitive Capability. Method A ceilings are 3/4, 3/4 and 1/2. Preserve canonical bands, sector normalization, source eligibility, counterevidence and confidence. Qualify evidence ownership against accepted BQ, FH and GQ. Keep shared observations distinct from independent corroboration and research separate from formal gates.

Separate invalid market scope, no external industry evidence, PX03 comparator mismatch, unsupported capability, unsupported cycle channel, evidence rejection, stale provisional history and genuinely out-of-scope rows.


### Approved Valuation & Forward Return research routes

For one ticker and the pinned cutoff, apply the [WP5 baseline](../../docs/03%20SCORING/WP5_VALUATION_FORWARD_RETURN_AMENDMENT_v1.0.json). Select the sector method, qualify the exact raw close and share basis, and distinguish reported or annualized earnings from supported normalized economics. Prefer detailed Method B, then bounded quantitative Method A with canonical ceilings 6/8, 6/8 and 3/4. Separate enterprise WACC, equity discount rate, shareholder IRR and investor hurdle rate.

Record assumption provenance, materiality, scope, downside, counterevidence and freshness before scoring. Preserve the scenario, no-rerating, reverse return and conservative impairment analyses. Sensitivities convey no scoring authority. A change in raw price requires fresh band assessment even when the financial model remains eligible. A material share or financial change requires model review. Retain genuine N/R and its dependency blockers. Bind predecessor Effective Scores through the serial cumulative workflow and retain reproducible research receipts. Preserve formal gates and publication restrictions.


### Valuation v1.1 external research and independent rubric eligibility

Use the [external research intake skill](../vn30-external-research-evidence/SKILL.md) for approved inputs only. Bind material dependencies, cross-check and adverse evidence per rubric/model/route/period. Keep publication eligibility, source-family revisions, investor corporate-action entitlement and terminal horizon traceable. Explicit zero dividend credit makes no payout prediction. Same-basis no-rerating may use the scale-free return when normalized economics, growth, dilution and contraction review qualify. Preserve independent conservative MOS, price-bound recalculation, sensitivity-only labels, exact replay and research authority.


### WP5 bounded shareholder IRR

For one ticker and cutoff, use the [scoped VAL-RET v1.2 amendment](../../docs/03%20SCORING/WP5_VALUATION_FORWARD_RETURN_AMENDMENT_v1.2.json). Distinguish qualified point, conservative case, single-band range, unexplained cross-band range and sensitivity only. Low or negative supported returns can score; zero points and N/R are distinct. Qualify the complete coherent uncertainty set, endpoints and material adverse cases. Review entitlement, terminal horizon, distribution credit and contraction. Use admitted analyst forecasts as evidence, and qualify material bounds independently. Exclude irrelevant model dependencies. Keep the existing cumulative workflow, price and share binding, counterevidence, model and band lineage, exact assessment record and research-only authority.

### WP5 v2.0 analyst-driven valuation

For one ticker and an eligible sector model, follow [RR01–RR20](../../docs/03%20SCORING/WP5_VALUE_INVESTING_ANALYSIS_AMENDMENT_v2.0.json). Pin a Data Freeze per period. Separate facts, reproducible calculations and analyst-generated estimates. Persist the model proposal and reasonableness challenge separately. External corroboration is optional. Classify material blockers RB01–RB05, allow a single revision, and bind the final economic disposition and limitations to the exact proposal. Preserve model-specific lineage, Method B priority, bounded return forms, five confidence dimensions, current-price Effective Score and existing research authority.

### WP6 Risk & Governance research

Use the [RG01–RG20 amendment](../../docs/03%20SCORING/WP6_RISK_GOVERNANCE_AMENDMENT_v1.0.json) for one ticker, eligible sector and frozen information window. Preserve factual audit, governance, sanctions and veto evidence separately from judgments. Review public governance and distinct residual loss channels. Record the prior rubric owner and distinguish planned controls, implementation and demonstrated effectiveness at the assessment date. Recompute thesis sensitivities using eligible retained scenarios and record shared dependencies separately from score levels. Use RV01–RV06, RB01–RB05 and at most one revision. Apply Effective Score freshness and material-event rules. Preserve formal Stage 0, Hard Veto and Risk Policy status independently from research classifications.

### WP7 Capital Allocation Quality research

Use the [CA01–CA24 research amendment](../../docs/03%20SCORING/WP7_CAPITAL_ALLOCATION_AMENDMENT_v1.0.json) for one eligible ticker and sector. Freeze factual decisions, deployed capital, commissioning and attributable outcomes. Reconcile parent cash retention, paid distributions and buyback applicability. Separate new issuance, treasury transfers and pro-rata entitlement changes. Calculate event-aligned transfer, ESOP break-even benefits and sequential per-share effects. Prioritize detailed, unchanged PX04/PX05 and then applicable bounded routes. Bind both comparative share basis and distinct cycle-adjusted support before awarding binary maxima. Preserve any N/R and provisional origins in the complete 23-rubric display. Aggregate complete research totals only when all Effective Scores qualify, with existing formal authority kept separate.

### WP7 v1.1 bounded economic closure

Apply [CA25–CA34](../../docs/03%20SCORING/WP7_CAPITAL_ALLOCATION_AMENDMENT_v1.1.json) for one eligible ticker and sector. Group capital decisions only where deployed resources and observed economic outcomes support attribution. Consider the latest eligible parent cash assessment with a dated subsequent-event review. Keep the original date and direct N/R visible when provisional research carry applies. Distinguish unresolved scope or materiality from proven invalidation. Use event-aligned analyst valuation and benefit materiality with dated facts, economic bounds and share-entitlement reconciliation. Unknown ESOP offsets remain unknown. PX04/PX05, canonical maxima and formal gates continue to apply. Finalize the bounded review with at most one analyst revision.

### Targeted capital-allocation evidence updates

Audit retained materials first and distinguish extracted, unextracted, derivable, unused, missing and nonrequired inputs. Pin the narrow evidence inventory and its availability window. Match project identities and classify outcomes as financial, operational or execution evidence. For ESOP, verify each cohort's terms, KPI, rights, event dates, eligible raw prices and actual gross versus net proceeds. Use human-capital indicators as scoped proxies, calculate reverse benefit thresholds and challenge overlap across annual programmes. Stop after the authorized pass and preserve unaffected Effective Scores, proxy behavior and formal authority.

### Reasoned Economic Judgment v1.0

Challenge specific economic contradictions using RV01–RV06 and RB01–RB05. Missing exact project IRR or causal ESOP benefit alone does not justify rejection. Missing data do not support zero and no proven harm does not establish positive discipline. Only CA-REINV and CA-DIL have approved REJ research band semantics. See the [approved REJ baseline](../../docs/03%20SCORING/REASONED_ECONOMIC_JUDGMENT_v1.0.md).

### Unified research workflow reference

Use the N/R taxonomy and bounded stop rule. Distinguish denied authority from insufficient evidence before remediation. [Unified methodology and precedence](../../docs/fundamental-data-engine/vn30-research-consolidation/fa01-fa05-v1.0/VN30_UNIFIED_RESEARCH_METHODOLOGY_v1.0.md) · [Skill responsibility matrix](../../docs/fundamental-data-engine/vn30-research-consolidation/fa01-fa05-v1.0/VN30_SKILL_RESPONSIBILITY_MATRIX.json)

## M1 reasoned risk assessment

Distinguish bounded uncertainty from a missing dependency that changes a veto. Scope the missing economic fact and the minimum correction. A PENDING conclusion can complete the pilot. [Method and validator command](../../docs/fundamental-data-engine/fpt-m1-reasoned-risk-assessment/v1.0/M1_REASONED_RISK_ASSESSMENT_v1.0.md)

## Prospective reasoned risk and distribution research

For RG-RISK and CA-DIST, keep detailed and existing Method A results ahead of the isolated reasoned fallback. Preserve the full eligible predecessor result even when the fallback suggests more points. Bind the exact prospective research scope, dated evidence, separate proposal and review, materiality and historical applicability. Unknown exposure and missing disclosures cannot establish safety, harm or discipline. Keep genuine N/R if uncertainty could reverse the band. This candidate starts with isolated BANK validation. Preserve approved issuers and historical hashes, decline automatic rescoring, and escalate material correctness findings to CIO. Formal scoring and publication retain their separate authority requirements. [Methodology precedence v1.1](../../docs/fundamental-data-engine/vn30-research-consolidation/fa01-fa05-v1.0/VN30_METHODOLOGY_PRECEDENCE_AND_CONFLICT_REGISTER_v1.1.md)

## Targeted BANK evidence acquisition

For IC-POS, RG-RISK and CA-DIST, apply the [BANK evidence checklist](../../docs/fundamental-data-engine/acb-three-rubric-evidence/2026-11-30/BANK_TARGETED_EVIDENCE_CHECKLIST.md). Reuse retained documents and comparator definitions, retrieve only eligible missing sources, and resolve extraction gaps before evaluating the economics. Keep registered and outstanding shares separate and distinguish qualified no-event evidence from incomplete coverage. Execute eligible existing routes before using the authorized reasoned research fallback or retaining N/R.

## Public Information Financial Analyst Standard

Apply [PA01–PA05](../../docs/03%20SCORING/PUBLIC_INFORMATION_FINANCIAL_ANALYST_STANDARD_v1.0.json) inside the exact isolated research scope. Use latest eligible public statements and subsequent-event review. For treasury, use the separate documented treasury transfer category with disclosure and cancellation cross-checks. Evaluate whether a remaining gap can reverse the economic band. Keep observable emerging risk separate from actual loss. Preserve detailed, existing Method A and reasoned route priority, confidence, eligible zero and versioned historical carry. Keep formal and publication authority separate.
