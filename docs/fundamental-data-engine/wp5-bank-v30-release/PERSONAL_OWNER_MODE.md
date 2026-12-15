# VN30 Personal Owner Mode on macOS

## Personal Owner Mode

Personal Owner Mode is explicitly selected on the local Mac. The separate host entry validates a root-owned approval record, the actual Mac, invoking Owner UID, exact subject, operation, expiration and executable hashes. Keep the administrative intake copy outside the repository. The Owner verifies its source and installed bytes, uses an actual administrator Terminal session, and types the exact confirmation. Keep the repository checkout, executive caller and public outputs separate from store custody. The cryptographic route remains available for historical and separately enrolled execution. Missing cryptographic setup does not select Personal Owner Mode.

The Owner may revoke an approval by creating the corresponding root-owned approval-ID.revoked marker in the protected store. Removing a configuration binding disables routing. Do not delete audit records. No approval is recreated by Codex. The activation subject gives a bounded research scope and does not authorize publication, actionability or PIT. Actual approval time controls WP5 effective date. A prior cutoff requires the explicitly listed retrospective identity. BANK v3.0 is exclusive after activation; non-BANK keeps its approved dispatcher and historical replay keeps exact pins.

For research acceptance, the Owner attests only to an actual, dated CIO review with matching rubric and proposal hashes, role, methodology, executable pins and limitations. OWNER_ATTESTED_CIO_REVIEW is not a cryptographic reviewer signature. Preserve the original CIO document and label its coverage. A WP5 review does not qualify any other rubric.

A trusted local FR Prepare call additionally needs an exact root-protected execution record written by the enrolled host, bound to native inputs and outputs, actual execution timestamp, identity and full accepted lineage. Analyst-side receipts do not meet that boundary. The adapter then calls the existing FR native verification and accepted-predecessor checks. Local authority cannot dispense with those checks. The current CLI verifies local activation and the selected research binding. The production lifecycle still requires a registered Personal Owner successor intake, trusted receipt writer and formal mutation caller before they can run. Keep exact issuer-specific database and publication grants separate. Back up the authorized database before mutation and verify transactional readback.

## Exact first enrollment on this Mac

Run the following in the Owner's Terminal from the repository root. The new exact subject confirms the local host and preparatory operations through 31 December 2026 at 23:59:59 Vietnam time. It does not attest past reviews or authorize writes. For live activation complete the registered host binding after the protected receipt exists.

```sh
D=outputs/vn30-rollout/acceptance/mbb-2026-11-30/WP5_HISTORICAL_NORMALIZED_CANDIDATE
STORE='/Library/Application Support/VN30/PersonalOwner'
INTAKE_SHA=ec23d728c6338ebd1ebd52f0ae0e7e84d0a365094c05830204a504a9c89e59cf
SUBJECT_SHA=c0192a2a203f2558618884ba185eba63b95e3dfd6d3650d9f37e2f4090957aeb
printf '%s  %s\n' "$INTAKE_SHA" tools/scoring/vn30_personal_owner.py | shasum -a 256 -c &&
sudo -k &&
sudo install -d -o root -g wheel -m 0755 "$STORE" &&
sudo install -o root -g wheel -m 0755 tools/scoring/vn30_personal_owner.py "$STORE/vn30_personal_owner.py" &&
printf '%s  %s\n' "$INTAKE_SHA" "$STORE/vn30_personal_owner.py" | shasum -a 256 -c &&
sudo /usr/bin/python3 -I "$STORE/vn30_personal_owner.py" approve \
  --subject "$D/PERSONAL_OWNER_ACTIVATION_EXACT_SUBJECT.json" --sha256 "$SUBJECT_SHA"
```

At the prompt inspect the subject and enter APPROVE followed by a space and the exact subject hash. Expected output is PERSONAL_OWNER_APPROVAL_RECORDED with a nonempty approvalId.

```sh
python3 -B -m tools.scoring.vn30_personal_host \
  --subject "$D/PERSONAL_OWNER_ACTIVATION_EXACT_SUBJECT.json" \
  --approval-id "$APPROVAL_ID" \
  --request "$D/PERSONAL_OWNER_MBB_RETROSPECTIVE_REQUEST.json"
```

Expected output is PERSONAL_OWNER_MODE_ACTIVE with BANK_V30_ONLY, classified as retrospective and not PIT. This verifies the local binding. The existing closure runner remains blocked until that binding is registered and it has the actual independent review, accepted local FR lineage and approved formal mutation host.

```sh
python3 -B -m tools.scoring.vn30_lifecycle --ticker MBB --cutoff 2026-11-30 \
  --universe-version vn30-20260803-lifecycle-20261130 --mode resume \
  --target-stage close --delegation auto
```

The Owner must run the confirmation directly. Keep the privileged intake installed solely from reviewed bytes. If a later revision is needed, pin the new bytes and explicitly verify them before replacing the administrative copy.
