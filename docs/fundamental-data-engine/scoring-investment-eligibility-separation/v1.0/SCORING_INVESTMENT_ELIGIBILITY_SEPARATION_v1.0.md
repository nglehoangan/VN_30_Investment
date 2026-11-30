# Scoring & Investment Eligibility Separation v1.0

SEP01–SEP06 are approved policy for FPT at 13 November 2026. FSA-D01–D06 apply to the underlying assessment methods and provisional lifecycle.

The versioned COMPANY_ASSESSMENT_ONLY qualification distinguishes scoring validity, effective and provisional coverage, disclosed M1 risk, publication eligibility, ranking eligibility and investment actionability. A company-only record carries a companyAssessmentScore. It supplies no legacy totalScore and has no authority to rank or allocate capital. The applicant’s risk rubric and adopted M1 residual risk are separate. PENDING and ACTIVE are valid risk disclosures on a separately qualified assessment.

The candidate reuses the current accepted-result readback and coverage checks. It pins all 23 research rows, supporting category artifacts and required lifecycle fields. The qualification step requires 23 assessment-bound formal dispositions from an independently trusted reviewer and exact executable authority. A hash match is an integrity check. The deployer must establish reviewer trust and independence through governance. Neither a CLI field nor an AI self-review can supply that trust.

The tool prepares a review candidate, with no authorized write path. It exposes the candidate and code/configuration proposal hashes. The final approval payload also depends on the actual independent review hash. The proposed contract and its review/authority envelopes are unregistered. After exact review, the publisher must use existing governed persistence and catalog facilities with a distinct publication purpose and explicit disclosure. Legacy readers and investment consumers retain their existing contracts.

```sh
python3 -B tools/scoring/vn30_company_assessment.py \
  --ticker FPT --cutoff 2026-11-13 \
  --universe-version vn30-20260803-reviewed-20261115
```

[Owner decisions](SEP01_SEP06_OWNER_APPROVAL.json) · [Contract audit](SCORING_PUBLICATION_CONTRACT_CHANGE_REGISTER.md)
