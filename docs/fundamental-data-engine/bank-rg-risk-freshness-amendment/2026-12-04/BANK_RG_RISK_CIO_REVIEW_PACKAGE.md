# BANK RG-RISK exact amendment and CIO review package

**AWAITING_EXACT_AMENDMENT_APPROVAL**  
**Owner decision recorded** — APPROVED_IN_PRINCIPLE, subject to RG-C01–RG-C12.  
**Independent review status** — ready for CIO review, with no independent sign-off recorded.

The full exact amendment is the companion normative text. SHA-256 is computed over that file's raw UTF-8 bytes, including its final newline. This review package, the original proposal, and any later commentary are outside that hash. [Exact amendment text](BANK_RG_RISK_FRESHNESS_CARRY_AMENDMENT_v1.1.0.md)

**SHA-256** `3d0a3316ac5e468cae413c430a0b8db89013a03b96e8c6fecb96c48825f1c619`

## Before and after

The proposal comes from the previously completed consistency review. The new text resolves its omissions by specifying the exact annual receipt, inclusive validity horizon, separately validated freshness determination, comparable risk perimeter and evidence provenance. [Original proposal and completed review](../../tcb-final-three/2026-12-04/TCB_WP6_WP7_METHODOLOGY_CONSISTENCY_REVIEW.md)

| Governing point | Current approved behavior | Exact amendment |
|---|---|---|
| RG19 and existing carry | Resolve zero, genuine N/R and qualified carry separately. Existing carry accepts only `ROUTE_NOT_SUPPORTED` route gaps. | Preserve that branch. Add RG19a–h for one BANK RG-RISK freshness-only exception. |
| RG11–RG13, RG18 | Assign loss ownership and distinguish planned, implemented and evidenced-effective controls. Review applicability after material events under the existing review structure. Direct score 2+ needs qualifying efficacy within the current scope. | Keep direct validation. Require independent freshness-only review, continued implementation, comparable historical efficacy and unchanged material perimeter. |
| PA05 | Verify continued applicability and keep confidence separate. The evaluator emits a continuity result, which the current WP6 carry resolver does not consume. | Bind that existing result to the exact cutoff, source evidence, annual receipt and a separate freshness determination. PA05 by itself confers no point. |
| RG01, RG06–RG07, RG09, RG14, RG20 | Exact issuer and evidence scope, existing route priority, ceilings, external formal authority and research restrictions. | Preserve them. Limit the proposed v1.1.0 identifier to the isolated research carry extension, activated by exact approvals and registration. |

[Approved WP6 RG01–RG20](../../../03%20SCORING/WP6_RISK_GOVERNANCE_AMENDMENT_v1.0.json) · [PA05 wording](../../../03%20SCORING/PUBLIC_INFORMATION_FINANCIAL_ANALYST_STANDARD_v1.0.json#L10) · [ACB owner approval of prospective isolated BANK use](../../acb-public-information-resolution/2026-11-30/ACB_FINAL_RESEARCH_OWNER_APPROVAL.txt#L5)

## Safeguard compliance

Status grades the **original** proposed paragraph. The correction column identifies the exact clause in the new amendment. The 12 safeguards are covered in the prepared text, subject to independent review.

| Safeguard | Original status and exact clause | Existing governing rule | Correction in exact text |
|---|---|---|---|
| RG-C01 BANK RG-RISK only | **PASS** · “WP6 RG-RISK provisional continuity exception for isolated BANK research only” | RG01, RG20 and approved BANK PA scope | RG19a binds security, sector, rubric, purpose, exact approval and execution authority. |
| RG-C02 Approved numeric annual baseline | **PARTIAL** · “owner-accepted historical numeric assessment” | RG19 and WP6 owner direction §25 | RG19b specifies annual baseline and exact receipt, method, executable and assessment lineage. |
| RG-C03 Valid, unexpired baseline | **PARTIAL** · “through a documented validity horizon” | RG19 and existing `historical.reviewCutoff < current.reviewCutoff` and `current.reviewCutoff <= validUntil` | RG19b preserves earlier original limits, rejects stale or revoked history and prevents chains of provisional scores. |
| RG-C04 PA05 continued applicability | **PASS** · “PA05 finds continued applicability” | PA05 and the public-information continuity predicate | RG19c requires verified and bound PA05 output, plus substantive separate review. |
| RG-C05 Separate freshness-only finding | **PARTIAL** · “gap concerns the currency of outcome evidence for materially comparable controls” | RG12–RG13 and the direct outcome-through-cutoff predicate | RG19d specifies independent determination, actual historical efficacy, current implemented controls, exact references and substantive failure cases. |
| RG-C06 No additional substantive gap | **PASS** · “with all other route gaps limited to `ROUTE_NOT_SUPPORTED`” | RG19 and current all-gaps carry predicate | RG19d preserves the actual route outputs and additionally rejects substantive continuity or review defects. |
| RG-C07 No deterioration or escalation | **PASS** · “unreviewed or invalidating material event, evidence of deterioration, an out-of-scope control, or any non-monitor escalation” | RG09–RG13 and existing material-event and monitor predicates | RG19e enumerates veto, escalation, changed perimeter, and affirmative monitor-only treatment. |
| RG-C08 Historical risk-perimeter continuity | **PARTIAL** · “materially comparable controls” and “continued implementation is evidenced” | RG11–RG13 and PA05 | RG19c requires a historical-to-current material channel, population, exposure, consequence, scope and ownership map. |
| RG-C09 Preserve direct N/R | **PASS** · “Preserve the current direct N/R” | RG19 and existing separate `currentReassessmentPoints` | RG19f keeps the direct score null with original gaps; RG19a preserves eligible direct-result precedence. |
| RG-C10 Effective score provisional | **PASS** · “used as a provisional Effective Score” | RG19 and existing conditional `PROVISIONAL` output | RG19f explicitly restricts the new output to provisional historical carry. |
| RG-C11 No increase above baseline | **PASS** · “owner-accepted historical numeric assessment to be used as a provisional Effective Score” | RG14 and existing carry copies `historical.points` | RG19f expressly requires exact equality and rejects recalibration or uplift. |
| RG-C12 Provenance, confidence and triggers | **PARTIAL** · “bound to the historical receipt, current evidence and exact cutoff” and “Keep the historical assessment date and confidence visible” | RG02, RG18–RG20 and PA05 | RG19c, RG19f–g require versioned bindings, separate current confidence, enumerated triggers and expiry/invalidation history. |

[Current WP6 direct efficacy and carry conditions](../../../../src/domain/current-scoring/risk-governance-research.ts#L111) · [Existing carry resolver](../../../../src/domain/current-scoring/risk-governance-research.ts#L161) · [PA05 evaluator](../../../../src/domain/current-scoring/public-information-assessment.ts#L65)

## Implementation and boundaries for later review

- The smallest change would add a named freshness-only eligibility branch to the existing carry resolver or a compatible successor adapter. The old branch and all direct gates retain their exact behavior. No gap filtering, rewriting or suppression occurs.
- The bound input needs the accepted annual receipt, verified prospective authority, current raw A/B gate outputs and eligible-direct disposition, exact PA05 output, dated independent freshness/perimeter review and validity horizon. The output needs the original current gaps, null direct score, old historical metadata and separate provisional provenance. A legacy caller gains no new permission from optional input absence.
- The future executable must be registered under separate trusted authority. The exact owner statement below approves the methodology text only. Implementation and isolated execution remain separate authorizations. No WR01, formal scoring or publication changes are included.
- The approved v1.0 evaluator, accepted historical artifacts and approved point records keep their exact identities. Old economic cutoffs can enter only through separately authorized retrospective successors, with the original information clocks and actual decision dates.
- Review risks include treating direct substantive failure as freshness, copying PA05 from another cutoff, granting positive continuity from a lack of adverse news, broadening the risk perimeter under a monitor label, and overwriting approved history. An evidence-backed horizon is required. The proposal leaves its duration to the bound continuity review and original expiry, with no invented universal period. CIO should specifically review these choices and the separate policy and execution authorization sequence.

## Regression acceptance specification

These are acceptance criteria for a future authorized implementation. They were not implemented or executed in this preparation.

| Case | Input | Required result |
|---|---|---|
| Legacy positive | Existing valid carry with all route gaps `ROUTE_NOT_SUPPORTED`, no exception packet | Exact existing provisional result and history. |
| Legacy negative | Existing carry with adverse event or expired horizon | Existing null outcome and decision lineage. |
| BANK freshness positive | Accepted annual 2, one actual efficacy gap, bound PA05 pass and separately validated freshness-only finding on comparable continuing controls | Direct null, effective 2, `PROVISIONAL`, correct historical basis and both confidence fields. Actual gap retained. |
| Substantive efficacy failure | Gap code present, but historical efficacy unverified, current implementation unverified or materially incomparable | No carry, even with PA05 true. |
| Additional gaps | Efficacy gap plus source, review, scope, ownership or any other substantive gap | No carry; preserve all gaps. |
| Unverified favorable continuity | PA05 true with only silence, announcement, plan or caller flag; no qualifying dated implementation evidence | No carry. |
| Material deterioration | Documented lapse, loss, materially worse exposure or unreviewed material event | No carry or suspend/invalidate an existing provisional result. |
| Escalation | Non-monitor finding, unresolved reporting-reliability escalation or policy veto | No carry and escalation is preserved. |
| Changed risk perimeter | Material unbridged channel, population or control scope change | No carry. A documented, immaterial emerging monitor does not by itself disqualify valid carry. |
| Invalid annual baseline | Missing receipt, substituted hash, wrong issuer/security, sector/rubric mismatch, provisional predecessor, revoked, invalidated or superseded result | No exception. |
| Expiry boundary | Same valid review at its inclusive horizon and one day later; original earlier limit takes priority | Eligibility at the horizon, rejection after it. No inferred validity for missing horizon. |
| Failed/unbound PA05 | False continuity, evidence mismatch, duplicate/stale or unsigned independent review, or mismatched cutoff/hash | No carry. |
| Outside sector or rubric | Non-BANK issuer, another WP6 rubric, or another assessment purpose | No new branch; existing behavior and authorities are preserved. |
| Missing/incorrect authority | In-principle approval only, missing exact method or executor registration, or wrong issuer/cutoff/purpose grant | No exception execution. |
| Direct precedence | Eligible current direct A, B, reasoned or public-information result, including numeric zero | Existing direct result wins; no inherited substitution. |
| Preservation and score cap | On valid annual 2 request a carried 3, a direct 2, a higher historical confidence or chained provisional input | Only exact historical 2 with null direct points when legitimately eligible; no altered band, history or upward revision. |
| Temporal and release safety | Exact method pending or predates registration; accepted TCB/ACB and WR01 fixtures; separately requested historical economic cutoff | No pre-registration activation. Retroactive economic cutoffs require a separately authorized successor. Prior records and release bytes remain unchanged. |

## Conditional TCB impact

The accepted 2026-11-30 candidate remains **20 numeric, two provisional, three effective N/R, 41 points across 94 assessed weight**. TCB’s FY2025 RG-RISK **2/4, confidence 6/10** already has exact retrospective owner acceptance. Its November direct result remains N/R. The retained PA05 continued-applicability result is relevant but does not prove the new independent freshness-only and risk-perimeter determinations. Those must still pass in an authorized successor. [TCB accepted candidate receipt](../../tcb-final-three/2026-12-04/TCB_FINAL_THREE_23_RUBRIC_ACCEPTANCE_RECEIPT.json) · [Approved annual RG-RISK receipt](../../tcb-final-three/2026-12-04/TCB_FY2025_RG_RISK_ACCEPTANCE_RECEIPT.json)

If every gate passes, **RG-RISK 2/4 provisional** would give **21 numeric, three provisional, two effective N/R, and 43 points across 98 assessed weight**. The 18 current numeric rows remain 18. CA-DIST and CA-DIL remain genuine N/R, so the full research score remains unset. This is arithmetic from the approved baseline and candidate, with no scoring execution or mutation. If any gate fails, coverage remains 20 numeric and 41 points across 94 weight.

## Exact owner approval statement

> Approve exact BANK WP6 RG-RISK freshness-only provisional carry amendment v1.1.0, SHA-256 3d0a3316ac5e468cae413c430a0b8db89013a03b96e8c6fecb96c48825f1c619, for isolated BANK research methodology only. This approves the amendment text. Implementation, executable registration, and any successor execution or acceptance require separate authorization.

**AWAITING_EXACT_AMENDMENT_APPROVAL**
