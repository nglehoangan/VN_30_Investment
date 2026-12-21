# Unified Trusted Operator v1.0

**Pilot status — host enrollment required.** The Mac verified the public signature on its existing Personal Owner activation. No trusted shared RSA profile was available. The VCB decision stands. No new scoring, production or investment permission follows from enrollment.

## One operator handoff

The authorized host administrator should reuse the already-enrolled Owner RSA public key, independent reviewer public key and assigned executor. Do not create another identity solely to match this package. If the existing public identities cannot be recovered, stop for a separate trust-anchor decision with verified fingerprints. No replacement key has been approved. The historical Windows signing records are references and do not enroll a Mac.

1. On the trusted launcher, locate the operator-controlled directory outside Git, project artifacts and temporary storage. Keep it free of group/world write permissions on macOS. Enforce an equivalent operator-only ACL on Windows. Install only public verification material and signed records there. Use `owner-public.pem` and `reviewer-public.pem`. The approved VCB reviewer file must hash to `65abc1f37ca5e73026f44ddfb4df25b6bbc151f5d691e9515444db9b072c0af4`. Independently compare the Owner key to the existing operator enrollment. The enrolled Mac P-256 key is not an RSA identity.
2. Prepare one public profile with the command below. Use the operator's actual ID, registered independent reviewer ID and approved UTC validity window. Add the returned object to `operatorEnrollments` in the existing [signed shared host registry](../../fundamental-data-engine/wp5-bank-v30-release/SHARED_PRODUCTION_OPERATOR_WORKFLOW.md). Keep prior entries and all native authorization fields. Each platform needs its own profile, executor and local store. The reviewer must have an active INDEPENDENT_CIO record with BANK scope and the same public-key fingerprint. The authorized Owner signs the updated registry through the existing host process. This step authorizes discovery only.
3. The host administrator pins the signed registry and Owner public key through the host's protected configuration. Supply absolute paths in `VN30_SHARED_TRUST_REGISTRY` and `VN30_OWNER_PUBLIC_KEY`, with independently verified file digests in `VN30_SHARED_TRUST_SHA256` and `VN30_OWNER_PUBLIC_KEY_SHA256`. Bind `VN30_UTO_EXECUTOR` to the profile ID and `VN30_UTO_PROVIDER` to the assigned launcher. Do not accept these from an agent or ticker job. Existing conflicting environment bindings fail closed. The adapter supplies `VN30_OPERATOR_STORE` and `VN30_DELEGATION_EXECUTOR` only to the scoped native handoff. No global shell configuration is changed.
4. Run `verify`. Resolve any profile, custody, time, provider, host or revocation mismatch before signing. The provider binding relies on a trusted launcher, not a provider-issued identity token. Protect its environment and executable installation. Removing the active profile, updating the independently pinned registry, or placing an executor-ID file ending in `.revoked.json` in the store disables UTO discovery. Native grant and Owner revocation mechanisms remain mandatory.

On macOS the profile command uses shell variables supplied by the authorized operator. On Windows use `py -3 -B -m tools.scoring.vn30_uto`, PowerShell environment variables and provider `github-copilot`. The Windows machine binding uses the registered machine GUID and account SID. macOS uses the existing Personal Owner machine fingerprint and account UID. Only hashes enter the profile.

```sh
python3 -B -m tools.scoring.vn30_uto profile --provider codex \
  --executor "$EXECUTOR_ID" --store "$OPERATOR_DIRECTORY" --reviewer "$REVIEWER_ID" \
  --start "$VALID_FROM" --end "$EXPIRES_AT" \
  --workflow research --workflow evidence_preparation --workflow wr01 \
  --workflow company_assessment --workflow incremental_scoring \
  --workflow formal_scoring --workflow publication
python3 -B -m tools.scoring.vn30_uto verify --provider codex
```

## VCB signing and controlled continuation

- Preserve the [Owner decision](../VCB_SG01_OWNER_DECISION_20261130.json). The Owner and independent reviewer each sign the exact [SG-01 file](../VCB_SG01_PREFLIGHT_20261130.json) with RSA-SHA256 on their respective enrolled signing hosts. File SHA-256 is `f0fc846631d8e62cdd6ebe61b07446905d4d6d4c1c8e43cfee47dd931f5040a8`. Sign the canonical UTF-8 bytes, without a BOM or trailing newline. Transfer only detached public signatures. No repeat business approval is requested.
- Run the following assembly command with the two binary signatures. It verifies both and emits a JSON envelope. Save a successful result as UTF-8 outside the repository. The authorized operator installs it as `sg01-VCB-2026-11-30.release.json` in the protected store, without replacing a conflicting or revoked record. A matching record is reusable.
- Verify and install the [WR01 intake](wr01-VCB-2026-11-30.subject.json) under its existing filename. Its exact [freeze](VCB_WR01_FREEZE_V2.json) references local retained evidence by hash. Verify the source files exist on that machine. Do not overwrite a prior conflicting intake. The operator must reconcile any earlier binding and preserve its history. This candidate names Codex as analyst. A Windows/Copilot analyst must obtain its own attributable subject and review. Do not relabel the existing analyst.
- Run `pilot`. It checks direct authority and then the native signed standing selector. For missing authority use [the pilot binding](PILOT.json) with the existing operator procedure. Only the identified issuer, cutoff, sector, security, methodology, worker, source policy, analyst and reviewer may be used. Keep the exact freeze and input digests in the operator-controlled subject. A grant alone cannot authenticate those bytes. No new grant has been issued. Never infer signing identities, dates or permission from a missing enrollment.
- Require `REGISTERED_PREFLIGHT_ONLY` and `READY_FOR_NATIVE_HANDOFF` before resuming. The native lifecycle checks authorization again and owns its serial lock, receipts, challenge, CA01–CA03 and readback. Any subsequent missing gate remains open. A prior result under the old freeze cannot approve the new one.

```sh
python3 -B -m tools.scoring.vn30_uto assemble-release --provider codex \
  --owner-signature "$OWNER_SIGNATURE" --reviewer-signature "$REVIEWER_SIGNATURE"
python3 -B -m tools.scoring.vn30_uto pilot --provider codex
python3 -B -m tools.scoring.vn30_uto resume --provider codex
```

## Authority architecture

| Existing mechanism | UTO behavior | Boundary |
|---|---|---|
| Root-controlled Mac Personal Owner and user Secure Enclave P-256 | Preserve original native validators and exact receipt lookup | No P-256 to RSA conversion. Mac retrospective scope inspected was MBB. |
| RSA operator and signed shared trust registry | Verify externally pinned Owner, enrolled account, machine, executor, provider, validity, reviewer role and public key | No grant from identity alone |
| Approved methods, direct grants and WR01 v2 | Resolve universe and sector, freeze, financial trace, exact direct authority or unique eligible standing grant | An isolated operation remains isolated |
| Independent review and Company | Keep reviewer signatures distinct. Use registered Company qualification and formal route lookup | Analyst review cannot certify its own proposal |
| Publication | Locate the exact native release and preserve separate approval, revocation, persistence and readback gates | No new publisher or direct database writer |
| Ranking, decision, portfolio, DCA and reconciliation | Return the existing Phase F3 boundary without production dispatch | No new live functions |

For other tickers use `resolve --provider codex --workflow research --ticker VCB --cutoff 2026-11-30 --universe-version effective` with the single required issuer and date changed. Resolution is read-only. WR01 requires an exact `--subject`. The Python resolver also delegates supported scoped discovery to the original least-privilege selector. Only the VCB pilot has a UTO close handoff. Existing independent agents and native skills retain their roles. Enrollment does not replace a separate admission, methodology change, release, ranking, investment or account decision.

## Evidence and acceptance

[VCB freeze builder](../../../tools/scoring/vn30_uto_vcb.py) reuses prior cell mappings. It reproduces historical Windows digests before generating canonical transport copies. Original receipts and scoring methods remain unchanged. The FR validator accepted the chronology with the retained open reasons. The empty original observations are still empty. No economic result was generated.

The separate evidence reviewer checked seven hashes and pointers. IC-IND uses IMF banking system context and a World Bank sample, with distinct coverage and periods. Neither proves VCB market share. RG-GOV uses FY2025 consolidated audit and related-party locators on pages 7, 67 and 68. September shares and NCI are context. OCR amounts, subsequent governance changes and restatements remain unqualified for a band.

Run `python3 -B -m unittest discover -s tests/unit -p 'test_vn30_uto.py'` for isolated security tests. The Windows profile test simulates metadata only. Operational acceptance still requires two real enrolled hosts, their provider-specific executor records and signed verification evidence. Neither platform has full operational acceptance.
