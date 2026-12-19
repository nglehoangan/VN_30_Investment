# WP5 v3.0 production integration and MBB closure

**Actual state** — WP5 v3.0 registration design and executable preparation approved and recorded. Production research activation pending. MBB economic research closed, independent signed acceptance and PRODUCTION_CLOSED pending.

## Evidence and prior approval

Verified the consolidated approval package **2da4579957b59d938978aed3e2757ac7ff3077387622fb06c04d205555a90cce**, its 36 distinct referenced artifacts, the candidate exact pins, and the historical archive member inventory. The repository [Owner approval record](../../../../../docs/fundamental-data-engine/wp5-bank-v30-release/OWNER_APPROVAL_RECORD.json) records the instruction as approval of the already eligible methodology registration design, executable preparation and CIO intake. Its SHA-256 is **02859310a6eb58ac103be365f790ed496423b4f5caaa5089eef7dba6a6ea4bf8**. Nothing already approved is requested again.

MBB retained final proposals **5/8, 2/8, 0/4** and **7/20 WP5**. Combined **41/100 proposed points across 23/23**. Reverified all 23 exact economic lineages using the historical archive and sealed candidate without rerunning economics or changing proposal bytes. August 12 and September 8, 2026 remain OPEN on stock-dividend/rights entitlement mismatch. June consolidated regulatory CAR/CET1 remains formally deferred. Substantive CIO disposition remains ACCEPT_WITH_LIMITATIONS and awaits cryptographic enrollment and independent signature.

## Host chronology and routing

The approved release_preflight.py compares methodology effectiveOn against request cutoff. This rejects a legitimate retrospective run when the methodology was approved later than the evidence period. The successor host in tools/scoring/wp5_bank_host.py compares method effective date against host-clock execution date. Its signed retrospective authorization separately binds ticker, security, exchange, BANK sector, cutoff and universe. It verifies evidence availability against the original cutoff, checks exact method and source pins and can dispatch the existing native runner only in proposal-only mode. Historical replay resolves the original pin. Non-BANK hands off to the existing sector dispatcher. PIT is rejected and a failed BANK v3.0 selection does not fall back. The host can verify a trusted FR issuer signature and call the existing generalized FR Company Prepare and predecessor verifiers. Formal materialization still needs a reviewed successor Company qualifier and exact destination authority.

The chronology/caller and FR-Prepare code is new. Its [superseding exact implementation subject](WP5_V30_CHRONOLOGY_HOST_SUPERSEDING_SUBJECT.json) has SHA-256 **0c402dd94ee67a93c3b97ebd1e3f64ccbaf45356fd20d33e76748f9ddb0bd58f**. Only these successor host bytes and their scope need the new decision. The old approved pins remain immutable. The successor module is staged in the repository. The active host has not been pointed at it.

## Actual lifecycle attempts and unresolved dependencies

| Operation | Actual outcome | Exact missing prerequisite and owning authority |
| --- | --- | --- |
| Resume to close, auto-delegation | Existing lifecycle returned NO_QUALIFIED_LIFECYCLE_MUTATION_HOST_OR_STAGE_ADAPTERS. Delegation discovery returned OPERATOR_STORE_NOT_CONFIGURED. | Trusted host operator must provision an existing VN30_OPERATOR_STORE and VN30_DELEGATION_EXECUTOR or use an exact registered direct authorization. No matched authority could be applied automatically. |
| Existing goal runner to close | GOAL_ADAPTER_REJECTED at retained WR01 inventory, detail UNIVERSE_SOURCE_HASH_MISMATCH. The member/universe identity passed. | Original review packet assumes historic bytes for research-effective-score and valuation v1.1/v1.2/v2.0; current checkout differs. Existing historical resolver special-cases the old worker only. Use exact archived executable bytes for that historical adapter or register the current successor lineage; do not alter old hashes. This is separate from the verified v3.0 economics. |
| Existing Campaign V2 retained readback attempt | RESEARCH_CAMPAIGN_AUTHORITY_SCOPE. | Legacy grant executable identities differ from current Campaign implementation. Resolve with an exact historical host or a registered scoped successor. No new economic run was dispatched. |
| Owner trusted activation and exclusive BANK caller | No registered signed activation/key/effective-date binding found. Candidate binding fails at WP5_HOST_SIGNED_ACTIVATION_AND_OWNER_TRUST_REQUIRED when absent. | Trusted host Owner/operator supplies enrolled Owner key, signed release for approved successor bytes, lawful actual effective date and exact retrospective scope. Scope and configuration were not inferred from the prior preparation grant. |
| Signed independent review and research acceptance | Read the governing registry. It has no reviewerKeys entry for the Campaign grant and no v3.0 successor intake. | CAMPAIGN_REVIEWER_KEY_UNREGISTERED and CAMPAIGN_REVIEW_PROPOSAL_BINDING on the current protocol if presented as a v2 review. The three v3.0 rows are isolated native receipts. Authoritative reviewer enrollment and a registered intake that understands both lineages are required. A signable subject is attached below. |
| FR issuance and Company Prepare | Actual read-only MBB Company host returned FR_COMPANY_TRUSTED_EXECUTION_RECEIPT_REQUIRED. The only production Company registration is for another issuer. | Trusted issuer identity/key/scope, independently accepted FR lineage and native bundle, an exact signed receipt and host registration. No existing issuer registration for MBB could be reused. |
| Effective score, Company materialization, publication and readback | No effective score was computed, persisted or published. No MBB application release exists to read back. | Accepted row lineage, registered production qualifier and exact destination authority, formal review and separate publication authority. Keep June regulatory-capital deferral. The previous isolated WS2 end-to-end fixture is evidence of disposable transport only. |

[Actual lifecycle goal receipt](WP5_V30_LIFECYCLE_GOAL.json) · [Auto-delegation resume receipt](WP5_V30_LIFECYCLE_RESUME.json) · [Legacy campaign readback receipt](WP5_V30_CAMPAIGN_READBACK.json) · [Actual Company Prepare](WP5_V30_ACTUAL_COMPANY_PREPARE.json)

## Independent signing procedure

[Exact canonical payload for the authorized independent reviewer](WP5_V30_INDEPENDENT_REVIEW_SIGNING_PAYLOAD.json), SHA-256 **9da2984575d758ba67434e6e74aa32b119e8ffb691d5b53cfa54fe7bc27c65b8**. It binds named roles, all 23 proposal lineages, sanctioned executable pins and limits. The authorized CIO must independently check the contents and confirm the proposed disposition before signing. Keep the private key on the authorized reviewer host. Sign the exact file bytes with no reformatting. Verify with the independently enrolled public key and return the original payload and detached signature. For the repository-compatible RSA/SHA-256 detached signature encoding:

```sh
shasum -a 256 "$REVIEW_PAYLOAD"
openssl dgst -sha256 -sign "$ENROLLED_REVIEWER_PRIVATE_KEY" -out "$REVIEW_SIGNATURE" "$REVIEW_PAYLOAD"
openssl dgst -sha256 -verify "$ENROLLED_REVIEWER_PUBLIC_KEY" -signature "$REVIEW_SIGNATURE" "$REVIEW_PAYLOAD"
```

This payload is a successor lineage challenge, not an ingestible v2 Campaign envelope. The trusted intake must first be registered for that successor contract and exact key binding. Do not submit a detached signature as v2 campaign acceptance. The trusted host must verify the authority and lineage before any effective-score transition.

## Validation and preservation

- **16/16 successor host controls** exercised signed authorization, permitted retrospective MBB-shaped scope, unauthorized retrospective use, future information and execution dates, historical replay routing, non-BANK routing, PIT prohibition, bad signature, byte mismatch, no legacy fallback and missing FR issuer/receipt. Test authority was disposable and did not use MBB credentials or re-execute unchanged economics.
- **16/16 FR** and **9/9 Company release** regressions passed. The actual production entry points were invoked for resume, goal and Company Prepare, but stopped at the authority/adapter results documented above.
- Original proposal and evidence hashes preserved numeric zero. Prior disposable WS2 coverage, publication control and application readback are retained. This run did not test positive production activation or MBB production readback because the live bindings are absent.
- Protected hashes and git diff --check passed. No changes to production SQLite, live registry, historical publication files for VNM/ACB/FPT/TCB, authorized investment scope or PIT rules.
