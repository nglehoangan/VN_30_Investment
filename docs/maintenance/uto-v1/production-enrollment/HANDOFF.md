# Production enrollment and acceptance • VCB • 30 November 2026

**The accepted baseline is isolated. Live enrollment remains open.** [Decision receipt](OWNER_BASELINE.json) · [Mac evidence](MAC_ACCEPTANCE.json) · [Enrollment proposal](ENROLLMENT_PROPOSAL.json) · [Operator procedure](../README.md).

## Decision and identity recovery

The proposed decision is to reuse the two documented public identities for discovery-only enrollment on the recorded Mac. Proposal SHA-256 is `57d64827b9464fef9c018219d29057c59fdb5da1a4ae0b9a62f9d8a992702cd3`. This proposal grants no execution rights. The native signing subject for enrollment is the updated shared host registry after the administrator supplies the actual executor, reviewer ID, host directory and validity interval. Its bytes cannot be determined in advance. Do not sign a draft or adopt an unknown key.

| Identity | Classification | Evidence |
|---|---|---|
| Mac Personal Owner P-256 | VERIFIED_EXISTING | Native signature verified, UID and hardware matched, activation valid through 2026-12-31 23:59:59 +07, no revocation at check. Scope ACTIVATE_PERSONAL_OWNER_USER only. |
| RSA Owner | EXISTS_BUT_UNAVAILABLE | Windows isolated receipt. Expected public PEM SHA-256 `e5e24770d92f9838365949f2b9114923d023031224a719232bbb96e8c2531277` |
| RSA independent reviewer | EXISTS_BUT_UNAVAILABLE | Same receipt and approved SG-01 subject. Expected public PEM SHA-256 `65abc1f37ca5e73026f44ddfb4df25b6bbc151f5d691e9515444db9b072c0af4` |
| Mac UTO executor | NOT_ENROLLED | No enrolled profile supplied to the active launcher. Existing root Mac retrospective scope covers MBB. |
| Windows UTO executor and current signing custody | UNVERIFIABLE | Windows unavailable. Historical isolated activity supplies no current enrollment proof. |

1. The Windows operator checks the public files in the recorded store against both digests and the independently maintained enrollment register. Each custodian confirms availability of their own signing service. Do not move credentials, change PEM formatting, share an executor, or substitute a test store. Transfer only authenticated public files, signed registry records and detached signatures through the authorized channel.
2. The Mac administrator installs the two verified public files as `owner-public.pem` and `reviewer-public.pem` in an operator-controlled, non-temporary directory outside Git. Keep it non-writable by group and others. On Windows verify an equivalent restricted ACL. Use assigned local executor IDs, different on each host. The reviewer must be an active INDEPENDENT_CIO with BANK scope. Use an authorized time window. If either original signer cannot be recovered, stop for a new proposal with independently verified replacement fingerprints.
3. Run the profile command below. The administrator preserves all existing registry entries and adds the exact profile to `operatorEnrollments` once. The Owner signs the updated shared registry payload using the [existing procedure](../../../fundamental-data-engine/wp5-bank-v30-release/SHARED_PRODUCTION_OPERATOR_WORKFLOW.md). Record its canonical payload SHA-256 before signing and the signed envelope's file SHA-256 afterwards. The trusted launcher provisions VN30_OWNER_PUBLIC_KEY, VN30_OWNER_PUBLIC_KEY_SHA256, VN30_SHARED_TRUST_REGISTRY, VN30_SHARED_TRUST_SHA256, VN30_UTO_PROVIDER and VN30_UTO_EXECUTOR. Never derive trust solely from an unsigned job. Do not change a verified matching profile.
4. Only after ENROLLMENT_VERIFIED do both custodians sign the same [approved SG-01 file](../../VCB_SG01_PREFLIGHT_20261130.json) with RSA-SHA256 over the exact canonical UTF-8 bytes, without a BOM or newline. SHA-256 is `f0fc846631d8e62cdd6ebe61b07446905d4d6d4c1c8e43cfee47dd931f5040a8`. This fulfills the existing decision. No second business approval. Verify detached binary signatures with assemble-release. Install only a successful envelope as `sg01-VCB-2026-11-30.release.json`, without overwriting conflicting evidence.
5. Install the [existing intake](../wr01-VCB-2026-11-30.subject.json) under the same filename in the Mac operator store. SHA-256 is `9c9883425f0b14863f748145ec115c0cc489dd98610b93b39c3346cfa3cb4244`. Its [freeze](../VCB_WR01_FREEZE_V2.json) hashes to `a7eebdb4bd26f3ff3d21fa304502e4dc4b1b15e03a506d854f84090366c1229c`. These are execution inputs, not new signing authorizations. Preserve the old subject separately. Match [the exact binding](../PILOT.json) using direct authority or the native standing selector. If no eligible grant exists, stop. Do not issue a new grant under this approval.

## macOS • Codex

Run from the repository root on the protected launcher. The operator supplies the variables from the enrollment register. Use provider codex. The assembly command prints a public envelope only. Save it outside the repository after checking exit code zero. The operator installs it before running pilot.

```sh
python3 -B -m tools.scoring.vn30_uto profile --provider codex \
  --executor "$EXECUTOR_ID" --store "$OPERATOR_DIRECTORY" --reviewer "$REVIEWER_ID" \
  --start "$VALID_FROM" --end "$EXPIRES_AT" --workflow research --workflow evidence_preparation \
  --workflow wr01 --workflow company_assessment --workflow incremental_scoring \
  --workflow formal_scoring --workflow publication
# After signed registry installation
python3 -B -m tools.scoring.vn30_uto verify --provider codex
# After both custodians return detached signatures
python3 -B -m tools.scoring.vn30_uto assemble-release --provider codex \
  --owner-signature "$OWNER_SIGNATURE" --reviewer-signature "$REVIEWER_SIGNATURE"
# After protected installation of the envelope and exact intake
python3 -B -m tools.scoring.vn30_uto pilot --provider codex
```

Require REGISTERED_PREFLIGHT_ONLY and READY_FOR_NATIVE_HANDOFF. Resume only then with `python3 -B -m tools.scoring.vn30_uto resume --provider codex`. This rechecks authority before using the original serial close goal, automatic delegation and retained checkpoints. A changed binding blocks handoff.

## Windows • GitHub Copilot

PowerShell commands below are for the actual Windows operator. They were not run here. Use a byte-preserving checkout of the approved files and Python 3 with the required project dependencies. Stop on any failed check. The Windows operator must confirm the recorded path before using it.

```powershell
$Store = 'C:\secure\vn30-operator'
$ErrorActionPreference = 'Stop'
function Assert-Vn30PublicDigest([string]$File, [string]$Expected) {
  if ((Get-FileHash -LiteralPath $File -Algorithm SHA256).Hash -ne $Expected) { throw "Digest mismatch in $File" }
}
Assert-Vn30PublicDigest "$Store\owner-public.pem" 'e5e24770d92f9838365949f2b9114923d023031224a719232bbb96e8c2531277'
Assert-Vn30PublicDigest "$Store\reviewer-public.pem" '65abc1f37ca5e73026f44ddfb4df25b6bbc151f5d691e9515444db9b072c0af4'
Assert-Vn30PublicDigest 'docs/maintenance/VCB_SG01_PREFLIGHT_20261130.json' 'f0fc846631d8e62cdd6ebe61b07446905d4d6d4c1c8e43cfee47dd931f5040a8'
Assert-Vn30PublicDigest 'docs/maintenance/uto-v1/VCB_WR01_FREEZE_V2.json' 'a7eebdb4bd26f3ff3d21fa304502e4dc4b1b15e03a506d854f84090366c1229c'
Get-Acl -LiteralPath $Store | Format-List Owner,AccessToString
function Invoke-Vn30OperatorCheck {
  py -3 -B -m tools.scoring.vn30_uto @args
  if ($LASTEXITCODE -ne 0) { throw 'UTO check failed' }
}
Invoke-Vn30OperatorCheck profile --provider github-copilot --executor $env:EXECUTOR_ID --store $Store --reviewer $env:REVIEWER_ID --start $env:VALID_FROM --end $env:EXPIRES_AT --workflow research --workflow evidence_preparation --workflow wr01 --workflow company_assessment --workflow incremental_scoring --workflow formal_scoring --workflow publication
# Pause for the signed Windows registry entry and protected launcher settings.
Invoke-Vn30OperatorCheck verify --provider github-copilot
Invoke-Vn30OperatorCheck resolve --provider github-copilot --workflow research --ticker VCB --cutoff 2026-11-30 --universe-version vn30-20260803-lifecycle-20261130
py -3 -B -m tools.scoring.vn30_delegation_operator --store $Store inspect --id vcb-standing-20261219 --operation RESEARCH_EVALUATE_ISOLATED
if ($LASTEXITCODE -ne 0) { throw 'Historical grant unavailable or ineligible' }
# Only after the authorized operator installs the signed release in this store
$env:VN30_OPERATOR_STORE = $Store
Invoke-Vn30OperatorCheck verify-release --provider github-copilot
```

Capture the signed profile hash, launcher/provider evidence, assigned executor, protected ACL, registry digest, UTC window, revocation checks and command results. Expect ENROLLMENT_VERIFIED, research discovery without production permission, and REGISTERED_PREFLIGHT_ONLY for the signed release. Historical grant inspection never qualifies a different freeze. Windows cannot claim the Codex analyst identity. Windows WR01 needs a separately attributable approved analyst subject for its own execution. No Windows production run is requested here.

## Recovery and revocation

On pin drift, duplicate identity, wrong host, expiry or signature failure, disable the affected launcher, preserve both records and reconcile with the authorized register. Never overwrite an active or revoked record to force acceptance. Revoke enrollment by disabling the profile in a newly signed registry and repinning it, or by the operator's protected executor-ID.revoked.json marker. The SG-01 marker is `sg01-VCB-2026-11-30.revoked.json`. Use the existing signed delegation revocation process separately. Recheck status before resuming the same operation. Reconcile ambiguous side effects first. Do not reopen prior publications.
