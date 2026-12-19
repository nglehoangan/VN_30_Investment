# TCB Personal Mac production bridge qualification

The [verbatim policy approval receipt](VN30_PERSONAL_MAC_POLICY_OWNER_APPROVAL.json) binds the approved policy SHA-256. The existing cryptographic executable, proxy and historical routes retain their prior bytes.

The Personal Mac bridge now derives the exact activation subject, verifies host-custodied activation and scoped grant, supports read-only grant preparation, and serves separate loopback deployment handlers for the API and existing partial website view. Host trust is read from the external protected directory identified by `VN30_TCB_PERSONAL_MAC_HOST`. Before the first production write the serial resume command checks the canonical loopback TCB API for the Personal Mac authority header. The existing installed Mac deployment has not been switched. Deploy the new handlers and map only `/api/company-assessment/TCB` and `/company-assessment/TCB` to their corresponding `tcb-personal-mac` handlers on that origin. Preserve the existing cryptographic and historical routes.

Delegation regression passed 10/10, including both complete isolated executions and eight durable local-mode receipts. Five TypeScript API and renderer tests passed. Repository typecheck still has two existing ACB Instant errors. SQLite integrity passed and the live DB hash remains `2b48497ea108c32a5c38a6f5908311b5c5c63ff6c6dfbaa5d4486ebd96a0323a`. The live Personal Mac executable returned `PERSONAL_MAC_HOST_NOT_ENROLLED` on resume. No live stage receipt was issued.

The [activation proposal](TCB_PERSONAL_MAC_PRODUCTION_BRIDGE_ACTIVATION_PROPOSAL.json) binds exact production manifest `5389912e1d641a6fdf4d4dd68dd9c4410472f986f60b3a4e4a529730d61f837d`. The now-available exact activation statement is:

> Activate exact Personal Mac production bridge ed00e1fb52e07dddea270786fa77c0e8eb18707c5b790436777cd34afc103c51 for COMPANY_ASSESSMENT_ONLY

After exact approval, the protected host must hold `activation.json` with the exact proposal subject, statement, and `ownerAuthority` set to `PROJECT_OWNER`. Preserve the verbatim approved statement as `activation-owner.txt`. The independent reviewer should use the [exact CA01 request](TCB_PARTIAL_E2E_CA01_REVIEW_REQUEST.json) and [mode-specific decision template](TCB_PERSONAL_MAC_CA01_DECISION_TEMPLATE.json). The owner binds the actual decision in `decision.json` to `reviewer.json` and `provenance.json`. The provenance must identify the independent source, analyst and reviewer, raw decision file SHA-256, canonical decision hash, reception time and attestation time. Place a UTC validity window of no more than seven days in `grant-window.json`. All host files are outside the repo and temporary directories, with a private directory and private file modes.

```sh
python3 -B -m tools.scoring.tcb_personal_mac_lifecycle --mode prepare-activation
python3 -B -m tools.scoring.tcb_personal_mac_lifecycle --mode prepare-grant
python3 -B -m tools.scoring.tcb_personal_mac_lifecycle --mode resume
```

The second command emits the exact lifecycle grant only once activation and the review files exist. The owner-approved grant is installed as `grant.json` with its exact `payload`, `statement`, and `ownerAuthority` set to `PROJECT_OWNER`. Preserve the verbatim owner statement as `owner-authorization.txt`. Resume validates the real review and each exact stage authority. The owner may revoke via the host revocation record named by the grant digest. No approval per stage is required.

[Isolated stage receipts](TCB_PERSONAL_MAC_BRIDGE_ISOLATED_RECEIPTS.json). Actual production closure remains pending.
