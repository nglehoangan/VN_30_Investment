# VCB Windows/macOS dual-host formal handoff

## Shared exact subject

- ticker: VCB
- securityId: 32002fe9-b6cd-4760-91ba-8b7a59d4758e
- cutoff: 2026-11-30
- sector: BANK
- universe: vn30-20260803-lifecycle-20261130
- purpose: formal candidate only

## Windows lane

Current live lane:

- operator store: `C:\secure\vn30-operator`
- Owner public key: `C:\secure\vn30-owner-public.pem`
- Reviewer public key: `C:\secure\vn30-reviewer-public.pem`
- standing grant and exact subject are retained locally
- isolated effective-scores result is completed
- formal route remains blocked

Windows can:

1. prepare exact formal dataset/registry candidates;
2. sign exact formal subject/CA01/CA02 requests;
3. run isolated replays and VCB suite;
4. keep formal write gates closed.

Windows must not:

- insert a formal admitted dataset without the trusted admission validator;
- activate `vn30-score-routes.json` without exact VCB pins;
- publish or write formal score tables;
- infer formal authorization from standing isolated authority.

## macOS lane

Use the macOS Personal Owner/Operator lane only for the same exact subject.

Before activation:

1. provision a root-owned operator directory;
2. install the exact Owner and Reviewer public-key pins;
3. validate the macOS host UID and machine identity;
4. copy the exact payload files and use a real Terminal TTY;
5. never copy private keys from Windows into the repository;
6. preserve the signed grant, reviewer and FR receipts outside the repository.

The macOS lane can prepare, verify and resume isolated authority after enrolled trust. It still cannot activate formal admission, CA01/CA02 or publication without exact registered subjects and separate approval.

## Shared signed requests

Use the generated VCB artifacts for both hosts:

- `VCB_NATIVE_REGISTRY_CATALOG_REQUEST.json`
- `VCB_CURRENT_DATASET_ADMISSION_REQUEST.json`
- `VCB_CA01_CA02_FORMAL_REQUEST.json`
- `VCB_NATIVE_EXECUTABLE_REGISTRATION_SIGNATURES.json`

## Host-specific authority retention

The host executing the workflow owns its signing identity and operator store:

- Windows host:
  - private key remains under `C:\secure\vn30-*private.pem`;
  - public key and operator records remain under `C:\secure\vn30-operator`;
  - use Git for Windows OpenSSL or an enrolled equivalent;
  - verify signatures locally before creating a delegation.
- macOS host:
  - use the separately enrolled macOS Personal Owner/Operator store;
  - keep private keys outside the repository and outside the Windows key directory;
  - use exact host UID/machine evidence and the registered public-key pin;
  - do not copy Windows private keys to macOS.

Host selection is automatic by runtime platform:

- Windows: `win32`/`NT` lane;
- macOS: `darwin` lane;
- no private-key fallback or cross-host key copy is authorized.

The host may prepare and sign its own exact formal subject. Cross-host handoff contains only canonical payload, public public-key pin, signed detached envelope and receipt hash. Private keys, signed reviewer payload, operator stores and database credentials stay host-local. A macOS/Windows review is valid only for the exact same subject, cutoff, universe, sector and executable hashes.

## Formal activation status

The exact formal requests are signed and verified, but they remain non-active:

- native registry/catalog activation: PENDING
- exact admitted VCB dataset: PENDING
- formal CA01: PENDING
- formal CA02: PENDING
- formal scoring: PENDING
- publication/production: PENDING

Use [VCB_FORMAL_LANE_FINAL_STATUS.json](../../outputs/vn30-rollout/acceptance/vcb-2026-11-30/VCB_FORMAL_LANE_FINAL_STATUS.json) only as the exact lane status; do not infer formal authority from a signed request.

Both hosts must verify equal subject, universe, cutoff, security, modules and candidate hashes. Any host-specific key or signature must identify the host and signer role.
