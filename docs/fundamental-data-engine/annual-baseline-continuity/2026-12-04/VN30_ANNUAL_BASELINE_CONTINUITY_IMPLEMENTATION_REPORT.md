# VN30 Annual Baseline Continuity implementation

**REGISTERED — TCB DRAFT BLOCKED BY ELIGIBILITY**

The exact registration was recorded and verified through the pinned authority reader. The research trust registry contains a single registration entry and no issuer execution grant. Registry SHA-256 is `79c1365084d306aa9ab6e0c731c71c01fbe8a06444fdbdd87be666507cc7ad4e`. [Registration receipt](VN30_ANNUAL_BASELINE_CONTINUITY_EXECUTABLE_REGISTRATION_RECEIPT.json) · [Research trust registry](VN30_ANNUAL_BASELINE_CONTINUITY_RESEARCH_TRUST_REGISTRY.json)

## Implementation validation record

**IMPLEMENTATION_VALIDATED — AWAITING_EXECUTABLE_REGISTRATION** (prior checkpoint)

Verified the exact approved amendment SHA-256 `1408d4c2647191194b4767f037601746e3f4f0eaa164bcd9726f172ba925dd0a`. The original methodology receipt remains in force and the separate implementation receipt binds the owner direction and exact amendment. The implementation checkpoint preceded registration. [Text receipt](VN30_ANNUAL_BASELINE_CONTINUITY_OWNER_APPROVAL_RECEIPT.json) · [Implementation receipt](VN30_ANNUAL_BASELINE_CONTINUITY_IMPLEMENTATION_RECEIPT.json)

## Implementation and traceability

| Clause | Implementation |
|---|---|
| ABC01 | `tools/scoring/vn30_prepare_evaluation.py` adds opt-in `--annual-continuity-plan` to existing SEGM Prepare. It exposes KEEP, REASSESS and SUSPEND planning decisions without changing the native outcome, rubric consumer requirements or WR01 authority. The BANK route consumes the pinned accepted annual assessment, not a replay. |
| ABC02 | `src/domain/current-scoring/bank-annual-risk-retention.ts` requires the independently bound evidence review to cover channel, exposure, loss mechanism, consequence and band impact. It blocks unresolved changes and routes new annual evidence or verified deterioration to reassessment. SEGM's existing dependencies drive the market and valuation work queue. |
| ABC03 | The BANK RG-RISK branch binds known direct dispositions, the exact annual receipt and review, and runs unchanged PA05. Direct results including zero retain priority. Known direct attempt gaps require a qualified resolution and stay visible. An eligible retention request can state NOT_RUN for direct assessment. Historical effectiveness, current implementation and matched control population remain substantive gates. Existing WP6 routes remain independently available. |
| ABC04 | `src/domain/current-scoring/annual-retention-clock.ts` compares verified date-only records as bounded timezone-aware intervals. Original timestamp offsets and precision up to nanoseconds are preserved. Overlapping intervals need an independently authenticated relation for the exact records. Unknown availability and ambiguous chronology fail. Review, registration and grants retain exact canonical UTC instants. PIT and source admission are unmodified. |
| ABC05 | The effective result copies exact annual points, band and historical confidence only when eligible. It records PROVISIONAL, null direct points, direct disposition, separate applicability confidence, evidence pins, original clocks, review and triggers. Trusted active-state lookup and horizon checks block expiry, revocation and supersession. |
| ABC06 | `src/infrastructure/source-admission/bank-annual-retention-authority.ts` uses the existing pin reader and canonical hash. A host-supplied exact registration, separate issuer grant and trusted attestations are required. No activation entry was added. |

Tests were added in `tests/unit/bank-annual-risk-retention.test.ts` and the existing SEGM price-only case gained assertions for the Prepare plan. The existing `equity-s1-s5-assessment`, `vn30-incremental-scoring` and `vn30-rollout-orchestrator` skills now describe the shared routing and WP6 gates. This report, receipts, proposal and blocked TCB draft are the only new workflow records. The canonical 23-rubric dependency map and its 13 SEGM FY flags are unchanged. [Dependency map](VN30_ANNUAL_BASELINE_CONTINUITY_REPORT.md)

## Validation

| Approved cases | Outcome |
|---|---|
| Accepted annual retained after affirmative review; missing fresh annual without a relevant event | PASS. Existing unchanged SEGM cases and the fixture's 2-point provisional retention run with direct NOT_RUN and historical points taken from the accepted result. |
| Insufficient review, failed PA05, substantive direct gap | PASS. Independent evidence, actual unchanged PA05 and known direct-gap resolution are required. |
| Material deterioration, band-reversing uncertainty or changed control perimeter | PASS. REASSESS or SUSPEND as applicable; no effective points. |
| New annual and price, share or entitlement changes | PASS. Existing SEGM new annual, price-only and corporate action cases plus the opt-in valuation reroute. |
| Date-only ordering, ambiguous chronology, original source clock and unknown publication | PASS. Date-only ordering succeeds with definite bounds or a trusted exact causal relation. Unproved same-day ordering fails. Microsecond ordering and expiry boundary are preserved. |
| Expiry, missing or revoked trust, wrong scope | PASS. Earlier validity limit, missing authority and non-BANK eligibility block carry. |
| Direct precedence, provisional score and historical confidence | PASS. Direct numeric zero wins and the retained fixture preserves distinct provenance and confidence. |
| Compatibility and deterministic replay | PASS. Identical isolated fixture input produced an identical canonical result. Existing WP6 v1.0 and v1.1.0, PA05, WP7, authority and ACB V4 replay suites passed. No issuer successor ran. |

**TypeScript 74/74 across 9 suites** with Node environment and experimental SQLite enabled. **Python 69/69 across 9 suites** covering SEGM annual reassessment, evaluation gaps, research bridge, scoring CLI, structural N/R, WR01 worker, WP6 successor, Company Assessment release and FPT preservation. Repository-wide typecheck still reports the two existing branded `Instant` mismatches at `app/server/acb-bank-admission.ts:73` and `:97`, with no errors in the new paths.

Read-only SQLite integrity returned `ok`. Its main file SHA-256 before and after validation matched `2b48497ea108c32a5c38a6f5908311b5c5c63ff6c6dfbaa5d4486ebd96a0323a`. All 25 FPT frozen artifacts and published score pins passed. ACB V4 and the November successor publication hashes matched their receipts. All 35 registered WP6 freshness-only runtime pins remained exact. The TCB annual receipt, accepted WP7 candidate and WR01 result and grant pins matched without rebuilding the annual assessment. No accepted score, registry, publication or authority was modified.

## TCB readiness

The accepted 2026-11-30 WP7 predecessor remains **22/23 numeric, 19 confirmed current, three provisional, one effective N/R, 43 points across 96 assessed weight, full research score null**. FY2025 RG-RISK stays **2/4, confidence 6/10**. November direct RG-RISK remains N/R. [Blocked draft request](TCB_RG_RISK_ANNUAL_RETENTION_DRAFT_EXECUTION_REQUEST.json)

- **Resolved in the new contract:** Verified calendar dates can be used when ordering is provable, and the recovered TCBS microsecond receipt can be consumed at its recorded precision. No fabricated millisecond instant is required.
- **Still unresolved in the records:** The date-only annual approval and key same-day historical receipts lack verified ordering. Several FY issuer readbacks lack verified first-public dates. The TCBS resolution receipt establishes retrospective retrieval, with first-public provenance still distinct. PA05 has to qualify again under the new exact review.
- **Enterprise continuity:** June Android screening supports that control's implementation. It does not establish continued implementation across the comparable enterprise detection and incident-response cohort that supported FY2025 availability.
- **Band risk:** No verified deterioration is inferred. The incremental depository conflict and ecosystem spillover exposures remain credible and unbounded relative to the accepted band. Affiliate derivative notionals and accounting scale are context rather than a net-loss bound. An independently bound scope or safeguards bridge is still needed.
- **Independent review:** No signed RV01–RV06 decision, qualified historical-to-current comparison or evidence-backed horizon is available. Existing TCB grants bind different executables and manifests. The conditional 45/100 is possible only if all gates pass.

## Exact registration checkpoint

Executable identity `bank-wp6-rg-risk-annual-retention-v1.0.0`  
Executable SHA-256 `46048d4f3cefb73ca89c0f90827a97d6babb3e4d0690d494471a5fef1c3804bf`  
Registration subject `88db3b9b2d36e090f6ae903be4ea13aea4d8caac235da7712885a2967f8d03da`  
The executable digest binds 36 ordered local runtime and contract pins. The registration outcome is recorded above. [Registration proposal](VN30_ANNUAL_BASELINE_CONTINUITY_EXECUTABLE_REGISTRATION_PROPOSAL.json)

> Accept and register exact VN30 Annual Baseline Continuity research executable `46048d4f3cefb73ca89c0f90827a97d6babb3e4d0690d494471a5fef1c3804bf` for `vn30-annual-baseline-continuity-v1.0.0`, isolated BANK RG-RISK retrospective research only. This does not authorize issuer execution, successor acceptance, formal scoring or publication.

The blocked TCB draft manifest is `4ac938d692f6aa59ebbe322edd3c3e7ecd2077761eda1db430832a34238d7ac9`. The exact statement below would apply only after registration and only if that manifest still applies. Changes to the manifest require a new execution subject.

> Authorize exact TCB BANK 2026-11-30 RG-RISK annual retention-only execution `0deee0e908866a2bdf124f891b8009334052aec4a44d959065f97f75520bd0e8` for RETROSPECTIVE_RESEARCH only.

Separate acceptance would then require “Approve exact TCB BANK 2026-11-30 RG-RISK annual retention-only research successor `<candidate canonical SHA-256>` for RETROSPECTIVE_RESEARCH only.” No candidate exists.
