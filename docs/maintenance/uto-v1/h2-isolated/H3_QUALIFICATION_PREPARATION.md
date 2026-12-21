# H3 protected-infrastructure qualification preparation

Status: **NOT AN APPROVAL SUBJECT; NO ENROLLMENT OR ACTIVATION**. H1 authorized
isolated H2 work only. This document identifies the minimum qualification
dependencies; it does not invent an executor, credential, trust anchor, host
binding, validity window or approved executable manifest. A complete exact H3
authorization subject and its SHA-256 cannot yet be prepared.

## Reuse and remaining qualification

| Existing capability | Reuse boundary | Still required |
|---|---|---|
| `vn30_personal_owner.py` | Root-owned macOS intake, exact subject, local UID and machine checks, expiry and revocation for its existing operation set. | Qualify the installed protected copy, host, caller and new operation contract; do not extend its authority by inference. |
| `vn30_personal_owner_user.py` and `vn30_owner_presence.swift` | Existing user-presence P-256 verification for its original operations; no RSA substitution. | Qualify credential, exact H2 operations, protected prompt/caller and same-user tampering protections. |
| `vn30_uto.py`, `vn30_delegation_operator.py`, `control.py` | Preserve native resolver, delegated-signature verification, locks, serial checkpoint and resume contracts. | Independently protected launcher and source closure before imports; tamper-resistant monotonic checkpoint and replay consumption bound to exact operation. Locks and hash-linked local state alone do not provide rollback resistance. |

These are source-level observations, not proof of actual macOS or Windows
host qualification. The existing macOS user-space approval backend and its
revocation files can be controlled by the same OS user; the source alone
cannot establish a protected independent approval boundary. No H2 fixture
callback is an operational verifier.

## Platform-specific requirements

- **macOS / Codex:** independently verify actual machine and account binding,
  the approved executor, trusted root-owned launcher and immutable executable
  closure before repository code executes; verify the existing Secure Enclave
  credential and user-presence semantics under its own qualified contract.
  Prove the presented subject and authorized caller cannot be substituted by
  same-user code. Existing P-256 operations must remain unchanged.
- **Windows / GitHub Copilot:** independently qualify actual machine, SID,
  executor and provider binding, a protected launcher and exact executable
  closure, plus an existing or separately authorized owner-presence credential
  and trusted verifier. No qualified H2 Windows credential is assumed.
- **Both:** independently controlled, authenticated review provenance;
  protected per-execution lock and monotonic checkpoint/replay-consumption
  state; current expiry and revocation; exact subject, issuer, cutoff,
  operation, methodology, source and executable bindings. Test wrong host,
  user, executor and provider; modified dependencies and subjects; copied,
  expired or revoked approvals; restored old state; safe crash resume;
  concurrent execution; and explicit refusal of production mutations.

## Candidate source identities

Measured Windows worktree SHA-256 values below are **inventory only**, not
qualified pins or an approval. A protected launcher must independently identify
and verify the complete runtime and transitive source/dependency closure before
loading code. Any changed bytes or platform-specific artifact need separate
qualification.

| Artifact | SHA-256 |
|---|---|
| `tools/scoring/vn30_uto_h2.py` | `686ffb1349cb42c395bee8af9645174739dc92882ea2cd9ed90706823a2738e1` |
| `tests/unit/test_vn30_uto_h2.py` | `3c4461b9e7167c01836d8213bbe1428047d2b35984238ead9d5f97eb6b1b501d` |
| `tools/scoring/vn30_uto.py` | `9b2fb576c5be360dace28ee6860fb3b22caf1655dce27b0270fae36a65f6e4ae` |
| `tools/scoring/vn30_personal_owner.py` | `ba06c82143b76f3735ed56dc9a9d5e2a596d74909c55246b784e2e169687b269` |
| `tools/scoring/vn30_personal_owner_user.py` | `141a63386d268508397fa6b4e4aeec962360ccc7870e254c4bd7f35145375105` |
| `tools/scoring/vn30_owner_presence.swift` | `3c757fecf2ba02bd3b95c2e352ecb48ec7375c1a6cd4db90345ce3f3b1526040` |
| `tools/scoring/vn30_delegation_operator.py` | `ecd95fef5e67a53ad751e4ca9ada2d7a4e8ab80bf3435956854c22bd550ac973` |
| `skills/vn30-rollout-orchestrator/scripts/control.py` | `0c5f9f2b23c370249b9d0c71dfe3366a24e668d3fe8fe4c6833269864439418e` |

## Acceptance, human actions and rollback

An independent technical review must verify the actual implementation and
platform evidence, including same-user tampering and rollback tests; fixture
tests are not platform acceptance. The human Owner must authorize a complete
future exact subject only after actual host, credential, executor, protected
launcher, source closure, role, scope, validity and independent reviewer
evidence are established. Required independent analytical and native
cryptographic gates continue unchanged until an exact approved successor
expressly replaces the relevant gate.

Keep the H2 branch unintegrated while qualifying. A later authorized migration
must preserve legacy RSA and existing Personal Owner paths, signed subjects,
publication records and checkpoints. Roll back by disabling only the new
versioned route and restoring the previously qualified launcher and trust
configuration; do not delete, rewind or rewrite history, approvals, revocations,
checkpoints or publications. Actual migration and rollback remain untested.

## VCB dependency

The successor freeze points to the missing
`outputs/vn30-rollout/acceptance/vcb-2026-11-30/VCB_Q3_MAPPING_20261221.json`,
SHA-256 `cd8618cc8655dc4ce8940d57b493f8b0dda4e2ab2cc441691faf8b540df8d5af`.
It is a VCB Q3 2026 financial mapping; the consuming native path is
`vn30_uto.intake` -> `vn30_research_worker.load_freeze` -> `control.pinned`.
The original builder reads a separate
`VCB_FREEZE_CANDIDATE_20261221.json` and the mapping's `financialSource`;
both the candidate pointer and mapping are missing here, so the exact original
source cannot be independently established from those absent bytes. A VCB Q3
consolidated disclosure PDF is retained, but is not proof of the missing
mapping's exact contents or provenance. Restore only independently retained,
exact hash-matching bytes; never regenerate economic evidence to bypass the
pin. The native intake remains blocked; historical and successor authority
are distinct.
