# TCB partial research CA01 preparation closure

**BLOCKED_BY_EXACT_CONTRACT_OR_AUTHORITY.** The existing candidate shape can represent partial research. The approved CA01 preparation routes do not bind that shape to TCB’s accepted partial WR01 ledger. There is no eligible TCB CA01 candidate hash or owner approval statement under the installed contracts.

## Exact contract and scope

- **Representation.** In `tools/scoring/vn30_company_assessment.py::candidate`, a review candidate holds 23 rubric rows, computes a full research total only if every Effective Score exists, and sets `companyAssessmentScore` to null. `tools/scoring/vn30_research_readiness.py::validate_coverage` requires null Effective Score for N/R and separately reconciles numeric subtotal, assessed weight and full score. TCB’s accepted ledger passes that validator as-is with 23 completed rubrics, nine numeric, 14 genuine N/R, 23 points across 43 weight, zero provisional rows and null full research and official scores.
- **Approved FPT scope.** `docs/fundamental-data-engine/scoring-investment-eligibility-separation/v1.0/SEP01_SEP06_OWNER_APPROVAL.json` /scope and /decisions/SEP06 bind the initial pilot to FPT at 2026-11-13. The same scope is enforced by `vn30_company_assessment.py::candidate` (`COMPANY_PILOT_SCOPE`). The general representation therefore does not give TCB authority to use that pilot.
- **Approved BANK scope.** The BANK preparation mechanism `tools/scoring/vn30_bank_company_readiness.py::reconcile` verifies an ACB-approved research baseline and sums a fully numeric ledger. `tools/scoring/acb_live_company_prepare.py::bind` pins the exact ACB candidate, dataset and consumer, requiring 14 facts and the 19,600 VND observation. The BANK release checks the approved numeric score in `tools/scoring/acb_bank_company_release.py` (`COMPANY_BANK_APPROVED_RESULT_MISMATCH`). No registered BANK preparation adapter accepts a TCB partial ledger. The data approvals bind the TCB observation, shares and dataset for Company Assessment use. The WR01 acceptance remains `ACCEPTED_RESEARCH_ONLY`.
- **Formal coverage is separate.** `vn30_company_assessment.py::qualify` and `vn30_company_assessment_release.py::qualify` reject a null reconciled full score with `COMPANY_MANDATORY_COVERAGE`. This is a formal qualification predicate. The preparation representation itself permits null. A review-only successor could leave that formal predicate intact.
- **Exact approval subject.** The installed ACB CA01 pattern in `acb_live_company_prepare.py::verify_ca01_owner` and `vn30_company_assessment_release.py::review_policy_statement` binds the canonical digest of an actual scoped content review. The ACB authority is issuer-specific and authorizes procedural AI self-review. It does not authorize a TCB review identity or mode. A standalone TCB hash under an unregistered route would not be an exact CA01 approval subject. No candidate or reviewer approval was manufactured.

## Regression evidence

| Check | Result |
|---|---|
| ACB native Prepare with approved BANK research | PASS. Returned `CA01_REVIEW_CANDIDATE`, canonical hash `be4360f01bd42efa9201fb8bb96b95c95cea2cb2af6ec82b8164268e93da86f4`. |
| TCB accepted partial ledger | PASS for existing coverage validator. All 14 direct and effective N/R points remain null; subtotal 23, assessed weight 43, full totals null. CA01 remains blocked at issuer/route authority. |
| Wrong ticker, digest and purpose | PASS. Existing TCB Prepare rejected ACB input, a mismatched binding hash and a supplied historical-PIT purpose in isolated negative probes. No retained record was edited. |
| Dataset, knowledge clock and historical PIT | The retained admission readback and post-admission SQLite hash match. Dataset SHA-256 `0f59b61bce2750d98ed808741039fb205bc99e782fbb9723dd0cf7247e518c6c`. Actual receipt `2026-12-02T15:01:49.867618+00:00` and `historicalPitGranted: false` remain unchanged. |
| SQLite and protected records | SQLite `integrity_check` returned `ok`. All 32 protected non-database file hashes and five retained ACB/FPT production score hashes checked matched. No data, score, registry or publication write. |

`ANNUAL_BASELINE_INCOMPLETE` remains recorded. FY2025 sustainable common ROE, cost of equity and annual BQ-EQ band were never finalized. Existing incremental and retention rules remain in force. The economic estimate artifacts were preserved without rerun.

## Smallest corrective action

Qualify a **review-only BANK CA01 preparer for accepted partial WR01 ledgers**, with exact supported owner scope for TCB/BANK, cutoff 2026-11-30, `COMPANY_ASSESSMENT_ONLY`, the already-bound dataset above and WR01 canonical SHA-256 `5d6841f64e92105df2222e6148a69ef4d43eae16986aa92390806e71f671c829`. Reuse the current coverage and candidate shape, retain nulls and leave formal qualification untouched. The authority must identify the permitted review mode and trusted reviewer binding. After that route is qualified, Prepare can emit the exact review candidate and the applicable approval subject. Existing admissions need no replay or reapproval.

There is no CA01 approval or execution resume command for TCB under current authorization. The [existing scoped Prepare readback](TCB_ANNUAL_BASELINE_COMPANY_PREPARE_READBACK.json) remains the checkpoint. No methodology amendment was made.
