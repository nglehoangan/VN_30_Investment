# VCB • 2026-11-30 • macOS Codex

## One decision ready for Owner review

Approve registration of the [exact SG-01 successor](../../../../outputs/vn30-rollout/acceptance/annual-baseline-first/final-release/VCB_SG01_CANDIDATE.json) SHA-256 `f398fe85637f2245b7cbbe93dd7a07acb09a91e10d45acb2fc2aacc2c8301cd7` for VCB BANK 2026-11-30 retrospective preflight only, subject to distinct trusted signatures and revocation checks. Preserve the previous registration history and all other gates. No evaluation, enrollment, grant, admission, scoring, publication or investment authority.

The prior decision covers f0fc846631d8e62cdd6ebe61b07446905d4d6d4c1c8e43cfee47dd931f5040a8 only. Four prospective replacements remain identical. The only changed evidence is tools/scoring/vn30_goal.py. [Delta and native checks](ROOT_VERIFICATION.json) record the two hashes and separate AI review. The existing focused regression checked the annual chain, substituted signature, altered payload, revocation and immutable catalog. It did not certify a production signer.

## Trusted administrator and custodians

Run at the repository root in the existing protected launcher. Do not send credentials through chat. Check bytes before signing.

```sh
set -eu
sg=outputs/vn30-rollout/acceptance/annual-baseline-first/final-release/VCB_SG01_CANDIDATE.json
wr=docs/maintenance/uto-v1/wr01-VCB-2026-11-30.subject.json
printf '%s  %s\n' f398fe85637f2245b7cbbe93dd7a07acb09a91e10d45acb2fc2aacc2c8301cd7 "$sg" 9c9883425f0b14863f748145ec115c0cc489dd98610b93b39c3346cfa3cb4244 "$wr" | shasum -a 256 -c -
python3 -B -m tools.scoring.vn30_uto verify --provider codex
```

Expect both OK and ENROLLMENT_VERIFIED. Current result UTO_HOST_TRUST_NOT_PROVISIONED. Have the administrator use the existing signed Mac enrollment if available. Otherwise only an authorized administrator under [existing enrollment procedure](../../uto-v1/production-enrollment/HANDOFF.md) can supply authentic IDs, validity and controlled store. The following generates discovery metadata only for WR01 using actual assigned values. Preserve existing profiles and stop on a conflict.

```sh
python3 -B -m tools.scoring.vn30_uto profile --provider codex \
 --executor "$EXECUTOR_ID" --store "$OPERATOR_DIRECTORY" --reviewer "$REVIEWER_ID" \
 --start "$VALID_FROM" --end "$EXPIRES_AT" --workflow wr01
```

The Owner must sign any new enrollment registry through its existing process. Only the trusted launcher supplies the verified registry, provider, executor and store settings. Require the administrator to check the approved public identities against the enrollment register. The operative independent reviewer must have INDEPENDENT_CIO and BANK scope. No substitute Personal Owner credential.

After exact successor approval the two custodians use their own authorized signing services for detached RSA-SHA256 signatures over the same canonical file bytes without a trailing newline. There is no authorized local signer command in this session. The administrator can verify returned binary signatures with these commands using paths supplied by the protected session.

```sh
set -eu
cd "$VN30_OPERATOR_STORE"
printf '%s  %s\n' e5e24770d92f9838365949f2b9114923d023031224a719232bbb96e8c2531277 owner-public.pem 65abc1f37ca5e73026f44ddfb4df25b6bbc151f5d691e9515444db9b072c0af4 reviewer-public.pem | shasum -a 256 -c -
cd - >/dev/null
openssl dgst -sha256 -verify "$VN30_OPERATOR_STORE/owner-public.pem" -signature "$OWNER_SIGNATURE" "$sg"
openssl dgst -sha256 -verify "$VN30_OPERATOR_STORE/reviewer-public.pem" -signature "$REVIEWER_SIGNATURE" "$sg"
```

Expect two Verified OK results. Verification alone does not install authority. **Release maintainer prerequisite** — the current vn30_uto_vcb.SUBJECT and APPROVED point to the previous payload. assemble-release and verify-release reject this successor. Before using those commands require a separately qualified successor binding under the existing release process. Preserve the old bytes. Do not overwrite the prior subject, change constants locally to pass, or manually fashion a release envelope. The expected commands after that binding is supported are

```sh
python3 -B -m tools.scoring.vn30_uto assemble-release --provider codex \
 --owner-signature "$OWNER_SIGNATURE" --reviewer-signature "$REVIEWER_SIGNATURE"
```

Require exit zero and an envelope bound to the above hash. The authorized operator installs the verified envelope as sg01-VCB-2026-11-30.release.json and the unchanged intake under its existing basename in the protected store. Preserve conflicting records and revocations. Then verify the release. WR01 discovery may run independently once enrollment and intake qualify.

```sh
python3 -B -m tools.scoring.vn30_uto verify-release --provider codex
python3 -B -m tools.scoring.vn30_uto resolve --provider codex --workflow wr01 \
 --ticker VCB --cutoff 2026-11-30 --universe-version vn30-20260803-lifecycle-20261130 --subject "$wr"
```

Require REGISTERED_PREFLIGHT_ONLY with the new hash and NATIVE_WR01_SELECTED for the exact freeze a7eebdb4bd26f3ff3d21fa304502e4dc4b1b15e03a506d854f84090366c1229c. No direct grant matched. Standing discovery remains unverified. Keep the existing WR01 decision on hold until authenticated discovery. Its scope is isolated research. The current FR trace has 76 pending observations across 23 rubrics. A grant cannot convert the accepted manual scorecard into that receipt.

## Data steward and release operator

Use [F2/D2 qualification](F2_D2.json). Preserve the staged release, old runtime and existing releases. Require reviewed direct CAPTURED receipts with actual retrieval clocks, exact final URLs and explicit empty redirect lists. The two ISOLATED_CAPTURE_ONLY records lack that provenance. Reuse eligible originals if located or recapture through the authorized provider and compare exact hashes. Never relabel the old records.

For TT14 require a dated issuer or exchange posting linking UUID c38f453f-95f7-425a-9994-eec81f2bad2c and PDF SHA-256 00398b608ac1b0d6d3aafe958e4d041ee8c1972812550a744c7fb2146c9c7481. A qualifying DATE_ONLY day must be no later than 2026-11-29 under the staged strict boundary. The retained menu identifies the document only. The September signature, October mirror retrieval and December issuer retrieval cannot establish publication. Q3 letter p.2 and the [existing crosswalk](../f2-release/VCB.md) support 2026-10-30, pending reviewed proof binding.

After evidence qualification, bind the verified receipts and proofs, resolve revisions, freeze the approved catalog and issuer schedule, and bind the authorized F2 successor registry and policy to the exact BANK version. Require trusted host wiring, independent operational acceptance and revocation checks at intake and consumption before pointer activation. If any check fails withhold the pointer and reconcile committed receipts. No issuer approval subject yet. CURRENT_FORMAL_VALUATION may use the original economic cutoff with real later knowledge after ingestion. Never backdate or treat it as historical AS_KNOWN. Dataset, consumer, native lineage, independent review and production gates remain separate.
