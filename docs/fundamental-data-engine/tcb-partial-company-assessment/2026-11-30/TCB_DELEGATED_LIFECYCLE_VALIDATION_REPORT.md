# TCB delegated Company Assessment lifecycle

**Isolated result** PRODUCTION_CLOSED  
**Actual production result** BLOCKED — TCB_PRODUCTION_HOST_NOT_ENROLLED

The implementation uses the exact approved policy and existing TCB partial BANK profile. The [eight fixture receipts](TCB_DELEGATED_LIFECYCLE_ISOLATED_RECEIPTS.json) record CA01 acceptance, CA02 scoring, materialization, separate READ and PUBLISH authority, publication readback, cleanup and closure. They are isolated audit evidence.

| Changed path | Role |
|---|---|
| `tools/scoring/tcb_lifecycle_delegation.py` | Existing signed grant and review preflight with a pinned universe and security binding |
| `tools/scoring/tcb_delegated_lifecycle.py` | Serial overlay, exact subject derivation, transactional receipts, immutable persistence and publication, signature-bound live host entry point |
| `proxy.ts`, `app/server/tcb-delegated-publication.ts` and the two `tcb-delegated` routes | Opt-in TCB HTTP overlay using existing partial score presentation. Frozen Next configuration and existing issuer routes are preserved. |
| `tests/unit/test_tcb_lifecycle_delegation.py` and `tests/unit/tcb-delegated-publication.test.ts` | Signed fixture lifecycle, failure and resume, isolated HTTP readback and API serialization regression |

A single fixture owner grant and a separately signed fixture reviewer decision were sufficient. The SQLite copy recorded eight ordered receipts. An injected error immediately after persistence rolled back the score write and receipt. Resume committed one materialization. Closed replay reproduced the same closure receipt. The test exercised expiry, revocation, wrong signing identity, mismatched candidate, unauthenticated production access, and read denial before PUBLISH. A closed release remained readable after ordinary expiry and was denied after revocation.

Cleanup for this pilot verified an empty allowlist, recorded retained artifact pins, and closed as a no-op. A nonempty cleanup allowlist fails closed. Historical score and catalog hashes matched before and after the isolated run. Loopback API and website readback returned HTTP 200 against the fixture server. The renderer and API route were also tested separately. A deployed Next.js production readback has not been established.

Delegation tests passed 10/10, Company Assessment tests passed 14/14, and TypeScript route/renderer tests passed 6/6. Live SQLite integrity was ok, with unchanged SHA-256 `2b48497ea108c32a5c38a6f5908311b5c5c63ff6c6dfbaa5d4486ebd96a0323a`. Existing live readers returned FPT 47/100 and ACB 40/100. The TCB governed production reader returned null. The accepted WR01 and research pins were reverified. Repository-wide typecheck retains the ACB Instant errors at lines 73 and 97.

TCB remains at 22/23 numeric, 19 confirmed, three provisional, 43 points across 96 assessed weight, RG-RISK N/R, full score null and investment actionability BLOCKED.

The [production grant checkpoint](TCB_LIFECYCLE_PRODUCTION_GRANT_CHECKPOINT.json) binds executable manifest `a60c52e4cdd8e3efef31e2f6a186a7a21822c309121425f9af971ff70e66758e`, the approved candidate, registered profile, admitted dataset and exact target database. The host enrollment, approved origin, trusted owner and reviewer keys, named executor and validity window are absent. Both live grant preparation and resume returned `TCB_PRODUCTION_HOST_NOT_ENROLLED`. The checkpoint is therefore unsigned and non-signable. The host must supply those pinned bindings before the operator can emit the exact signable payload. Activation requires the owner signature on that one payload and an authenticated independent CA01 decision. No live scoring, materialization or publication was authorized or performed.
