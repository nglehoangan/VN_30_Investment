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
