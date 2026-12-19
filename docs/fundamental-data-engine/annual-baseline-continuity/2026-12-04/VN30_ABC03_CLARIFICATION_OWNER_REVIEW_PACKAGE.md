# ABC03 clarification owner review

**ABC03_CLARIFICATION_READY_FOR_EXACT_OWNER_APPROVAL**

The exact normative text is [Annual Baseline Continuity v1.1.0 — ABC03 clarification](VN30_ABC03_PRESUMPTION_OF_CONTINUITY_CLARIFICATION_v1.1.0.md). SHA-256 `ccd1d8655e712461816c4ec3a53933eed79320068898df48c5ae4b8f13a14534`. It specifies the application of ABC01 for already eligible annual-retainable rubrics and replaces ABC03 for future authorized isolated retrospective research. It implements the [recorded owner principle](VN30_ANNUAL_BASELINE_PRESUMPTION_POLICY_DISPOSITION.md) at the methodology level once exactly approved.

## Implementation boundary

- Use a versioned successor of the registered BANK annual-retention executable and its existing authority mechanism. Preserve the exact registered v1.0.0 bytes and bindings. The proposed change affects the successor's review contract and the two predicates below. The SEGM dependency map, Prepare output, WR01, WP6 direct evaluators, PA05 and WP6 v1.1.0 freshness-only executable retain their existing contracts.
- **Continuity and materiality.** Replace the blanket post-baseline control-evidence gate with an evidence-bound review of relevant historical channels. The successor must still validate the material perimeter, comparability, historical effectiveness provenance and adequate review coverage. Bind the reviewer's continuity rationale and evidence to the material channels under review. If the reviewer identifies a credible material change, contradiction, material coverage gap or potential band reversal, enforce qualified additional evidence where needed. Otherwise suspend or reassess. A missing fresh fact by itself cannot be a rejection. A caller flag, unreasoned silence or absence of reported loss cannot qualify a row. [Current perimeter and control checks](../../../../src/domain/current-scoring/bank-annual-risk-retention.ts:166)
- **Known direct gaps.** Keep exact direct dispositions and gap codes in the record. For a known gap other than the existing unsupported-route case, accept an evidence-backed finding in the bound material-change review itself if the gap is solely missing newer disclosures or an unchanged accepted historical limitation. Require the finding to cover the actual route and gap and explain why the band is unaffected. Remove the need for a second resolution record in that case. Mixed or substantive gaps still require qualified resolution. A gap code is never an automatic exemption. [Current direct-gap check](../../../../src/domain/current-scoring/bank-annual-risk-retention.ts:154)
- **Authority and output.** Continue to require trusted review and exact issuer authority, PA05, valid chronology and a justified horizon. Preserve original and expiry clocks, accepted points and confidence, separate reviewed applicability confidence and provisional classification. Keep eligible direct numeric priority, including zero. No new source admission, Historical PIT, formal or production permissions.

## Regression acceptance specification

| Case | Required result |
|---|---|
| Accepted annual and adequately reviewed unchanged material perimeter | KEEP with exact historical points, historical band and confidence. Effective result PROVISIONAL. No annual replay or new measured outcome. |
| No fresh implementation disclosure or new outcome for an unchanged material control | KEEP if qualified retained evidence supports the independent scoped judgment and remaining gates pass. |
| Direct N/R solely due to missing newer disclosure | Adequate bound review covers exact gap without separate resolution record. Preserve original direct N/R and gap. |
| No direct attempt | When eligible, carry with null direct points and NOT_RUN. |
| Historic limitation whose relevance is unchanged | Preserve the limitation. It does not independently block carry. |
| Same historical limitation after a credible change in relevance | Require qualified resolution or SUSPEND. A reason code alone never decides eligibility. |
| Material or mixed direct gap | Block without substantive qualified resolution. Never relabel a substantive blocker as freshness. |
| Silence, inadequate review coverage, missing or unbound independent review | Reject. |
| Credible change, contradictory evidence or material coverage gap | Require enough control-specific evidence to determine applicability. Reject an unbridged material change. |
| Material deterioration, escalation, veto or credible unresolved band reversal | REASSESS or SUSPEND. Preserve diagnostic findings. |
| Verified immaterial development within reviewed material coverage | Allow reasoned monitor treatment if supported and all gates pass. |
| PA05 failure or mismatched source, receipt, review, cutoff or authority | Reject. |
| DATE_ONLY with provable ordering and original precision | Accept only under unchanged ABC04. Reject ambiguous chronology and unknown required availability. |
| Expired or revoked baseline, new eligible audited annual, or mandatory update | Suspend, invalidate or reassess as applicable. Preserve earlier validity limit and prior output. Price-sensitive dependency handling remains unchanged. |
| Eligible direct numeric and zero | Direct result retains priority. |
| Compatibility and deterministic replay | Preserve exact prior WP6 branches, all registered hashes, SEGM and WR01 behavior, and historical scores and releases. New prospective runtime requires exact registration and scoped issuer grant. |

These are acceptance cases for a later authorized implementation.

## TCB independent material-change review brief

This brief uses the accepted annual receipt, accepted WP7 predecessor and existing new-evidence draft. It prepares questions for a distinct reviewer and carries no review disposition or signer. No additional source discovery, revision to the old approved packet, or issuer execution occurred. [Targeted evidence and RV01–RV06 draft](../../tcb-rg-risk-final-evidence/2026-12-04/TCB_RG_RISK_NEW_EVIDENCE_MANIFEST.json)

| Review | Bounded question |
|---|---|
| RV01 | Verify the FY2025 report's 3 April 2026 DATE_ONLY availability and separately authenticate receipt-to-approval ordering. The matched annual report does not prove the order of the two recorded December 4 events. |
| RV02 | Compare the original detected-security-event population and material enterprise controls with the November perimeter. Weigh the October SOC role and June narrower Android screening alongside retained annual control evidence. Establish whether scoped judgment is sufficient or a specific material coverage gap remains. |
| RV03 | Distinguish the recurring TCBS depository role from incremental round-21 servicing and shared-system exposure. Use the reported share of custody revenue and TCBS growth for economic context. Determine whether plausible incremental exposure can reverse the accepted band. Revenue does not cap operational or legal loss. |
| RV04 | Preserve the accepted cohort-limited availability outcome, planned failover and limited fraud-loss attribution. Ask whether an eligible event changed the importance of these limitations. Preserve the actual November direct N/R and distinguish outcome recency from a material implementation issue. |
| RV05 | Review credible contrary evidence, including business scale growth, hedge costs and shared-system dependencies, without imputing a realized residual loss or counting existing funding, credit and governance exposure twice. Record affirmative PA05 support or identify the exact substantive issue. |
| RV06 | Record an independent dated decision, remaining blocker and supported horizon and applicability confidence if any. No positive outcome is presumed. |

FY2025 stays **2/4, confidence 6/10**. Accepted November remains **22/23 numeric, 43 points across 96 assessed weight**, full research score null. A new executable and fresh execution subject would need to bind the exact admitted evidence and review. The existing draft and prior execution grants cannot authorize that successor.

## Exact owner approval

> Approve exact VN30 Annual Baseline Continuity ABC03 Presumption of Continuity clarification v1.1.0, SHA-256 `ccd1d8655e712461816c4ec3a53933eed79320068898df48c5ae4b8f13a14534`, for isolated retrospective research methodology only. This approves the clarification text. Implementation and validation, executable registration, issuer execution and successor acceptance require separate authorization.

After exact text approval, the owner must separately authorize implementation and regression validation of this hash. Then obtain acceptance and registration of the exact compatible executable. A distinct exact issuer grant must bind the applicable manifest and scope before any run. If an eligible candidate results, it requires separate exact candidate acceptance. No implementation, registered path or accepted record changed in this session.
