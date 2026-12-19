# Proposed WP6 amendment for BANK RG-RISK freshness-only provisional carry

Proposed methodology version `wp6-risk-governance-research-v1.1.0`  
Status `AWAITING_EXACT_AMENDMENT_APPROVAL`  
Baseline `wp6-risk-governance-research-v1.0.0`

## 1. Approved baseline and insertion

The following wording is retained from WP6 v1.0 and the approved Public Information Financial Analyst Standard.

| Rule | Existing approved wording |
|---|---|
| RG11 | Record distinct loss channels and prior category ownership. |
| RG12 | Separate planned, implemented and evidenced-effective mitigation. |
| RG13 | Require applicable evidence after a material event. |
| RG18 | Reuse RV01–RV06 and RB01–RB05 with at most one revision. |
| RG19 | Resolve numeric zero, genuine N/R and qualified carry separately. |
| RG20 | Preserve research-only authority and stop after isolated assessment. |
| PA05 | Monitor emerging risks separately. Preserve historical eligibility, verify continued applicability and keep confidence separate from points. |

Add the clauses in §2 under RG19 as **RG19a–RG19h**. Preserve RG01, RG06–RG07, RG09 and RG11–RG14, RG18 and RG20 as approved. Preserve PA01–PA05 and the existing detailed, Method A, reasoned and public-information route order. No existing approved wording is deleted or replaced. The proposed version applies only to the exception below; the v1.0 direct evaluator, its method identity, and its approved historical artifacts retain their original meaning.

## 2. Exact additional rule text

### RG19a — Scope, authority and precedence

Apply this exception only to **RG-RISK in an explicitly authorized isolated BANK research assessment**. Verify the exact registered methodology approval and a separate execution authorization binding issuer/security, sector, rubric, purpose, assessment cutoff, source manifest and trusted successor executable. A current eligible numeric direct result has priority, including zero and an eligible reasoned or public-information direct result. Preserve the existing `ROUTE_NOT_SUPPORTED`-only carry decision and its original predicates. This exception shall not change any direct WP6 evidence requirement, route ceiling, canonical band, rubric weight, formal veto, or treatment of another rubric or sector.

### RG19b — Accepted baseline, validity and expiry

Require an owner-accepted, numeric **annual RG-RISK research baseline** with a receipt bound to the exact historical assessment, evidence, methodology and executable. Verify matching issuer/security, BANK sector, rubric and comparable economic/control scope. The baseline’s economic cutoff must be strictly earlier than the requested cutoff. The baseline must still be eligible for use and must have no revocation, invalidation, controlling supersession or unresolved approval/lineage defect. An applicable original expiry or effective eligibility limit remains binding. Use a dated, evidence-backed `validUntil` from the continuity review that cannot exceed an applicable earlier limit. Evaluate validity at the requested economic cutoff using the authorized retrospective information scope. For a dated horizon, carry is allowed through `validUntil`, inclusive. A missing or unsupported horizon fails. Calendar age alone does not establish validity or expiry, and a review cannot revive an expired or otherwise ineligible baseline. Never chain a provisional carry as a new annual baseline.

### RG19c — Bound PA05 and risk-perimeter continuity review

Require PA05 `continuedApplicability: true` from the unchanged public-information evaluator, with verifiable proposal/review lineage. Bind a separately validated continuity determination to the annual receipt and assessment, actual current route outputs, exact cutoff, current evidence manifest, applicable methodology/executable identities, review date and validity horizon. Use the existing RV01–RV06 and RB01–RB05 review structure and review/revision limit under RG18. Reject mismatched, stale, unsigned or unreviewed bindings and caller-supplied flags without the underlying result and reasoned review.

Map historical to current material channels, control populations, exposure, consequence, scope and ownership. Affirmatively establish that the historical risk perimeter and the relevant implemented controls continue on a materially comparable basis. Record dated post-baseline evidence, credible counterevidence and emerging-risk monitors. A lack of public loss reports, absence of a fresh annual report, policy announcement or scheduled test cannot by itself establish continuity or effectiveness.

### RG19d — Separately validated freshness-only finding

Use the unmodified current direct assessment and preserve its original gap codes. This exception requires an actual `RESIDUAL_CONTROL_EFFECTIVENESS_UNQUALIFIED` finding and no additional current direct-route gap other than `ROUTE_NOT_SUPPORTED`. The same continuity review must contain a separate, reasoned, independently validated freshness-only determination, with exact evidence references for each control that contributes to the finding. Establish that the historical control had verified effectiveness for the materially comparable population and period; dated current evidence confirms continued implementation; and the only missing direct ingredient is eligible evidence of that outcome through the requested cutoff. Check evidence contrary to continued operation and to comparability. The presence of the gap code, by itself, never qualifies.

Fail the exception if the evidence leaves substantive uncertainty about whether the control exists, is implemented, worked within the historical scope, is materially comparable, or can continue to support the accepted historical risk band. Fail for any other substantive current, continuity or review gap, even if the same effectiveness code is also present. Obtain any positive direct score only through the existing direct validators.

### RG19e — Deterioration, escalation and changed perimeter

Block this exception for verified material deterioration, material adverse developments or a changed material risk perimeter. Also block for unresolved information that could reverse the band, any unreviewed material event, active policy veto, unresolved reporting-reliability escalation or non-monitor finding. A reviewed emerging risk may remain monitor-only only if affirmative evidence and reasoning support a materially comparable risk perimeter and no band-reversing effect. Treat a material event requiring new applicability assessment under RG13 as a blocker until the existing applicable requirements are met. Preserve Stage 0, Hard Veto and formal risk authority separately.

### RG19f — Output, score cap and confidence

Leave the current direct score null and its status N/R. A qualifying exception produces only a separate **PROVISIONAL** Effective Score and identifies the basis as the latest valid historical annual assessment under the freshness-only exception. The effective points must equal the accepted historical points, with no upward revision, imputation, or band recalibration. Preserve the original band, assessment/approval dates and historical confidence as historical metadata. Report current applicability confidence and its reasons separately, with no automatic promotion of either confidence measure and no use of confidence to alter points. Preserve original current gaps, review and source clocks, assessment and owner receipt fingerprints, PA05 output, independent freshness determination, comparability record, executable and methodology pins, provenance and monitoring triggers. The output confers no direct current result, historical PIT, formal residual-risk rating, ranking, actionability, scoring or publication authority.

### RG19g — Reassessment and invalidation

Record explicit triggers for newly verified control outcomes, change or lapse of controls, a newly material channel or exposure, verified incident/loss, enforcement or escalation, a material related-party or ecosystem change, source correction, authority revocation, and the validity horizon. At any trigger, review applicability before further reliance. Suspend the provisional result when the horizon expires or the trigger creates unresolved band-reversing uncertainty, and invalidate it when a verified disqualifying change or revocation applies. Where new direct evidence qualifies, evaluate through the existing direct route, which takes priority. Preserve all dated source, assessment and decision history.

### RG19h — Effective date and predecessor compatibility

The exception becomes available on or after the timestamp at which the exact amendment and compatible successor executable are approved and registered, and only for an execution authorized under RG19a. No earlier default activation is allowed. An older economic cutoff may be addressed only by a separately authorized and dated retrospective successor using the original availability and receipt clocks. Keep all previously accepted assessments, scores, publications, exact executable bindings and WR01 records readable and unchanged. Never reopen or supersede any accepted candidate automatically. Isolated results remain candidates until separately reviewed and accepted.

## 3. Implementation impact defined by this proposal

This is an additive **WP6 lifecycle amendment**. The affected implementation surface is the existing `resolveRiskEffectiveScore` eligibility branch, its trusted research caller and bound input/effective-score provenance contract. Use the existing `assessPublicInformation` PA05 output, its source and review validation, and the unmodified `evaluateRiskGovernance` direct outcomes. The future successor implementation and authority registry will need their own approved identities. The named methodology version is reserved by this proposal and has no runtime effect until registered. No canonical weight, band, v1.0 approval artifact, approved executable bytes, formal consumer, or data admission contract is changed by this proposal.
