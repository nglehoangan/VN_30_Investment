# MBB website cutover validation

The existing signed Current Snapshot release was read only. No receipt, scorecard, publication or authority record was rewritten.

| Check | Actual result |
|---|---|
| Production SQLite | MBB snapshot scorecard `mbb-snapshot-2026-11-30-697d3b4c8ce24a40a7e5f8d159e13d5d` is present. Publication SHA-256 `9ff54f0612e0f3159498abebae02f028ddc56f64d3c88c10d1ac18ee93ce9177`. ACB, FPT and TCB catalog records are present. |
| Updated API on 3001 | HTTP 200, 41 effective points, exact publication SHA-256, cutoff 2026-11-30. |
| Updated page on 3001 | HTTP 200, 41/100, ACCEPT_WITH_LIMITATIONS and the three retained zero rows. |
| Approved origin on 3000 | MBB API HTTP 404; page produces the Next.js not-found fallback. |
| Dashboard and portfolio operations on 3001 | Dashboard, Holdings and Transactions returned HTTP 200 with page markers and without not-found fallback. There is no standalone portfolio route in the application navigation. |
| Legacy website on 3001 | VNM scoring page returned HTTP 200 and displayed the archived 43/100. ACB and TCB scoring-detail pages rendered. Formal Company publication replay still fails for ACB, FPT and TCB. |
| Legacy verifier diagnostics | ACB `COMPANY_BANK_SERVER_RELEASE_REGISTRATION_REQUIRED`; FPT `COMPANY_EXACT_OWNER_APPROVAL_REQUIRED` at the executable-authority statement; TCB `TCB_PROFILE_DRIFT` with the enrolled host configured. None was repaired by changing an authority record or pin. |
| Rollback | No restartable rollback was found. The currently running wrapper and the older ACB rollback project both lack their retained runtime. The running process was left in place. |

The current listener is PID 10023, owned by nglehoangan under GUI launchd job `local.vn30.tcb-personal-mac-production`. It was submitted with the staged project `/private/tmp/tcb-personal-mac-route-2jgj6248`, Node 22.23.2, production mode, port 3000, and the enrolled TCB Personal Mac host. Staged data links to the workspace production database. The wrapper source and its Python shim are missing from the staging directory, so the saved startup invocation alone is not a rollback.

Before cutover restore a verified, restartable legacy runtime from the retained backups or exact release assets, and verify the affected ACB/FPT/TCB publication gates under their existing authority. Stage the updated application alongside that runtime, then replace the launchd listener only after regression and rollback checks pass. The MBB approval and signed port-3000 origin remain intact.

Lifecycle `PUBLISHED_WEBSITE_ORIGIN_BLOCKED`. Shared System Maintenance remains open for legacy replay and safe website cutover.
