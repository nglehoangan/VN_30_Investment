# TCB partial Company Assessment implementation and validation

**Status** IMPLEMENTATION_VALIDATED_AWAITING_EXECUTABLE_REGISTRATION

The [owner receipt](TCB_PARTIAL_E2E_IMPLEMENTATION_OWNER_APPROVAL.json) approves [scope v1.0](TCB_PARTIAL_COMPANY_ASSESSMENT_E2E_QUALIFICATION_SCOPE_v1.0.md), SHA-256 `d411a355ccfca167dd8c151909de48a23742a736a1e68d2e238a5cfa682edf77`, for implementation and isolated validation of TCB BANK, cutoff 2026-11-30, COMPANY_ASSESSMENT_ONLY.

## Exact CA01 subjects

| Binding | Canonical SHA-256 |
|---|---|
| [Executable registration proposal](TCB_PARTIAL_E2E_EXECUTABLE_REGISTRATION_PROPOSAL.json) | `ee5cf4be79660e6deaddd2a8a62b6ccaf1ddc01dc067cda8a8f6df5402348c32` |
| [CA01 candidate](TCB_PARTIAL_E2E_CA01_CANDIDATE.json) | `d4b76f07d47e26be3aa5727e3209814b5a3a5a36f1b08fc3876b9b4eba1d531d` |
| [Unsigned independent-review request](TCB_PARTIAL_E2E_CA01_REVIEW_REQUEST.json) | `37124a090bb0a24a467861de4b4268ec20f0548540092fed640ca2b02a233e5c` |
| Admitted BANK dataset | `0f59b61bce2750d98ed808741039fb205bc99e782fbb9723dd0cf7247e518c6c` |

The candidate reconciles all 23 rows to the accepted predecessor. It has 43 assessed points across 96 assessed weight, 96% weighted coverage, 22/23 numeric rubrics, 19 confirmed current and three provisional. RG-RISK retains the genuine N/R for both direct and effective assessment. The full score remains null and the website displays **Not Rated**. Investment actionability remains **BLOCKED**. The shared coverage validator and limited-coverage policy are traced in the [qualification report](TCB_PARTIAL_COMPANY_ASSESSMENT_E2E_QUALIFICATION_REPORT.md).

## Implementation and verification

- The partial profile reuses the existing membership, dataset, coverage, immutable storage and release primitives. The separate TCB API and website entry points preserve the frozen historical routes. No schema migration was needed.
- CA01 validates the independent reviewer and binds each of the 23 row subjects, including the genuine N/R disposition and provisional lifecycle disclosures. The request is unsigned.
- CA02 validates exact scoring authority. A separate materialization receipt binds the resulting card and SQLite target. The isolated replay preserved the scorecard bytes, N/R and explicit null. CA03 verifies the persisted card, exact qualified release, combined READ and PUBLISH receipt, and active catalog. The test copy rejected missing grants and single-permission release receipts.
- Python Company Assessment suites passed 14/14. TypeScript API, rendered view and publication-view tests passed 4/4. Existing publication and BANK admission integration tests passed 13/13 on Node 22 with experimental SQLite enabled. The API and markup checks used the test read model. The live TCB reader returned no publication.
- Prepare replay produced identical subjects. Live and disposable SQLite integrity checks passed. The live database SHA-256 remained `2b48497ea108c32a5c38a6f5908311b5c5c63ff6c6dfbaa5d4486ebd96a0323a`. The existing exact readers returned FPT 47/100 and ACB 40/100. Prepare verified the retained TCB November WR01 result and authorization pins.
- Repository typecheck still reports the two pre-existing `Instant` errors at `app/server/acb-bank-admission.ts` lines 73 and 97.

## Authorities and path to closure

The next exact owner statement is:

> Accept and register exact TCB partial Company Assessment executable profile ee5cf4be79660e6deaddd2a8a62b6ccaf1ddc01dc067cda8a8f6df5402348c32 for COMPANY_ASSESSMENT_ONLY

Registration binds the executable and target. The independent reviewer must then sign the prepared CA01 subject. The owner accepts the hash of that signed review. The workflow subsequently derives the exact scoring payload, materialization subject, and qualified release from the governed records. The required statement forms are:

- `Accept exact TCB partial Company Assessment independent review <signed review canonical SHA-256> for COMPANY_ASSESSMENT_ONLY`
- `Approve exact company assessment scoring authority <CA02 payload canonical SHA-256> for COMPANY_ASSESSMENT_ONLY`
- `Approve exact TCB partial Company Assessment materialization <materialization subject canonical SHA-256> for COMPANY_ASSESSMENT_ONLY`
- `Approve company assessment READ and PUBLISH <CA03 subject canonical SHA-256> for COMPANY_ASSESSMENT_ONLY; qualified release <qualified release SHA-256>`

The later hashes depend on signed review, authority and persisted release records. No live authority was installed or exercised.
