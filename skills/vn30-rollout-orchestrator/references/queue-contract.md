# Single issuer execution

Run `python3 -B -m tools.scoring.vn30_lifecycle --ticker TICKER --cutoff YYYY-MM-DD --universe-version VERSION`.
Use one exact official ticker and a pinned membership version. No queue fan-out.
The issuer root is `outputs/vn30-rollout/issuers/TICKER/YYYY-MM-DD/VERSION/`.

The CLI verifies membership and sector, reuses existing research publications and, after software activation,
collects retained candidates. Each of the five folders contains immutable JSON named by its content digest.
The issuer inputs.json binds identity (ticker, sector, securityId, cutoff, universe), analyst, sourceCheckpoint,
nativeBundle (repository path and SHA-256 of an existing vn30-fr-native-inputs-v1 bundle),
s4Review and limitations. Missing data is never an observation of zero.
The existing financial adapter owns annual and incremental execution with its own authorization checks.
The review file named by SCORING digest binds identity, reviewer, snapshot, inputs and trace digests,
rows keyed by rubric (hash, accepted, finding and applicabilityReviewed for inheritance), limitations,
researchDisplayEligible and authorizeUntil. Review must be performed in a separate AI context.
Do not infer reviewer identity from a score. Use the exact Owner subject only after review.
The canonical publication routes are /company-assessment/TICKER and /api/company-assessment/TICKER.
Optional view=research and view=company select distinct publications. Publication grants no downstream permissions.

## Partial annual workpapers for the November 30 retrospective campaign

For the exact research-24-20261230 campaign only, when the verified single-issuer
run returned FR_NATIVE_BUNDLE_REQUIRED, continue INPUT_VALIDATION in the skill.
Reuse that source checkpoint and call the skill's annual_workpapers.resume(ticker,
cutoff, universe) after importing tools.scoring.vn30_lifecycle. Use one scalar
issuer at a time. Prefer an existing matching validation and score. The helper
verifies the active release and binds the prior source checkpoint. No formal or
publication invocation may use it.

Inspect all 23 dispositions. The implemented workpaper adapter consumes the
retained FY25 GQ-HIST proposals, with the original WP3 selector deciding the
route. Other methods and accepted predecessor verification remain with the
native adapters. The reviewer must evaluate the specific SCORING digest and
limitations in a separate context. Store the finding with the stage recorder
as non-display research only. Never use a workpaper as a native bundle, FR
receipt, review authorization, cutoff score or Owner approval. For a changed
source, complete inventory, new issuer, or native manifest, use the standard
single issuer command and revalidate scope and eligibility.
