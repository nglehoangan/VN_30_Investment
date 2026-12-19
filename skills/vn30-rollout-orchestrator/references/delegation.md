# Automatic delegation resolution

| Prompt | Lifecycle CLI | Behavior |
|---|---|---|
| `delegation auto` | `--delegation auto` | Discover a grant through the trusted operator store at a supported, qualified gate. |
| `delegation none` | `--delegation none` | Use the existing direct-authority path. |
| `delegation DELEGATION_ID` | `--delegation DELEGATION_ID` or `--delegation-id DELEGATION_ID` | Use the existing explicitly selected grant and adapter options. |

The operator configures `VN30_OPERATOR_STORE` and `VN30_DELEGATION_EXECUTOR` in the trusted host environment. The store contains the provisioned `owner-public.pem`, signed delegation records and signed revocations. The existing `--isolated-operator-store` and `--isolated-executor` options also work for fixture campaigns with the existing location checks. The host settings take precedence in auto mode. Read-only status reports configuration readiness. Discovery runs against the exact qualified subject at the owning gate. Keep grant configuration out of queue job payloads and keep queue concurrency at one.

The selector verifies signature, payload hash, revocation, validity, executor, exact scope, methodology, criteria and requested operations. Signed v1 records bind security through the exact pinned universe and its ticker-to-security mapping. The consuming gate verifies the affected subject. The selector requires a single grant covering the full requested operation set. It selects the unique least-privilege match across allowed operations, methodology versions, retry cap, expiration and explicit prohibitions. It reports ambiguity when grants tie or trade off across those dimensions. A matching persisted checkpoint pins the original delegation ID and hash. An unavailable pinned grant requires reconciliation of that checkpoint. The service verifies the selected hash, checks the subject and prior receipts, and checks active authority again under the operator lock before applying protected effects.

An explicit owner scoring-run request is the one approval for that exact ticker/cutoff scoring workflow. Do not turn the internal stages below into repeated owner approval prompts. Discover and reuse the exact existing trusted grant, have agents prepare the internal subjects and evidence, and continue all authorized scoring work. If the required signing identity or operator host is not provisioned, do not forge or bypass it; finish safe work and report the exact unresolved dependency once in the final result. This run authorization does not extend to publication, deployment, allocation or trading unless those effects are expressly included in the request and a trusted host supports them.

| Gate | Signed operation scope | Existing prerequisites |
|---|---|---|
| `research_adoption` | `ISOLATED_RESEARCH_ACCEPT` | Completed, retained WR01 result with exact execution grant, frozen inputs, bound methodology and review. |
| `publish` | `ISOLATED_COMPANY_MATERIALIZE` and `ISOLATED_COMPANY_PUBLISH` | Qualified isolated release entry, disposable database, exact direct executable/review/release approvals. The adapter runs both operations in order. |
| Installed reversible cleanup host | `REVERSIBLE_CLEANUP` | Call the existing registered host with `auto=True, delegation_id=None`. The host needs the exact cleanup plan, verified publication and readback, archive and historical reference checks. Its existing consumed-operation receipt fences retry. |

For `NO_MATCH`, `AMBIGUOUS`, or unavailable trust configuration, continue direct-authority stages and eligible read-only work. Reuse SG-01 only for its qualified preparation scope. An exact qualified lifecycle subject with a known executor and no pinned checkpoint may return an unsigned proposal when no grant matches or the store is unavailable. Agents should resolve this using already provisioned trusted authority and must not ask the owner to re-approve individual subjects or records. If owner signing or operator provisioning is genuinely indispensable and unavailable, retain the proposal and report the exact dependency once in the final result; never sign for the owner, widen a grant or bypass verification.

The Owner uses their pre-existing key outside the retained campaign, after verifying the exact payload and its target scope. Run these commands on the trusted operator host.

```sh
python3 -B -m tools.scoring.vn30_delegation_operator --store "$VN30_OPERATOR_STORE" \
  issue --payload "$APPROVED_PAYLOAD" --key "$OWNER_PRIVATE_KEY_PATH"
python3 -B -m tools.scoring.vn30_delegation_operator --store "$VN30_OPERATOR_STORE" \
  verify --id "$DELEGATION_ID" --operation "$REQUIRED_OPERATION"
```

Verify each required operation before resuming with the same ticker, cutoff, target and campaign store. If authority is unavailable on a partially executed checkpoint, reconcile its recorded effects through the owning service before any replacement grant is considered. Use the registered direct authorities for WR01 execution, dataset admission, formal Company Assessment, production publication and closure. The isolated operations and SG-01 preparation do not grant those authorities.
