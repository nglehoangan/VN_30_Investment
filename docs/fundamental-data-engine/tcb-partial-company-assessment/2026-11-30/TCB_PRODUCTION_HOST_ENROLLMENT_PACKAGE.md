# TCB production host enrollment and signing package

**Live status** BLOCKED — TCB_PRODUCTION_HOST_NOT_ENROLLED

The Mac is already serving the historical local production origin at `http://127.0.0.1:3000`. Its current Node process runs from the retained ACB deployment directory. The origin is prefilled for the proposed TCB grant. It becomes authorized for TCB through the signed production scope. The live ACB process and its configuration were left in service.

Live checks returned FPT 47/100 and ACB 40/100. The TCB API returned HTTP 404. The website returned HTTP 200 carrying a Next.js not-found fallback, with neither the TCB Company Assessment heading nor 43/96. The delegated route returned HTTP 404. No live lifecycle receipt table exists. The registered TCB reader returned null. SQLite integrity passed and the admitted dataset, pinned profile, reviewed membership and authorized research bindings reverified.

## Enrollment inputs

Copy the [host template](TCB_LIFECYCLE_HOST_ENROLLMENT_TEMPLATE.json) to a host-controlled, non-temporary location outside the repository. Template nulls are required inputs. The template contains the verified security, cutoff, universe, dataset, candidate, original profile and successor executable pins. It specifies the registered live SQLite target and the empty cleanup allowlist.

| Field | Required source |
|---|---|
| Origin | Existing Mac loopback origin, subject to the signed TCB scope. |
| Operator store and owner key | Absolute host-controlled operator store with the owner's existing authorized `owner-public.pem`. Set `ownerKeySha256` to its raw file SHA-256. No eligible lifecycle key was located in the checked host configuration. |
| Independent reviewer | A trusted, separately enrolled reviewer with an authoritative CA01 reviewer receipt and public key. Use absolute paths for `reviewerAuthority`, `reviewerPublicKey` and the reviewer's signed envelope at `reviewDecision`. |
| Named executor and clocks | Actual operator identity, distinct from the reviewer. Set UTC `validFrom` and `expiresAt` within a window of at most seven days. The operator must bind actual dates for the intended release window. |
| Revocation | An owner-signed revocation record in the same operator store. The existing SQLite revocation checks also apply at the gates. |

The reviewer authority uses contract `company-assessment-independent-reviewer-v1`, role `INDEPENDENT_FORMAL_REVIEWER`, the template's exact identity as `scope`, the real reviewer and analyst references, actual `recordedAt`, and the raw reviewer public-key SHA-256 as `reviewerKeySha256`. Enter the canonical JSON digest of this authority in `scope.reviewerAuthorityHash`. Keep the host and trust files outside temporary directories and protected against group or world writes. If no eligible keys are already trusted, the owner must identify the owner and independent reviewer and authorize their public-key enrollment. No new identity was generated or enrolled.

## Reviewer submission

Give the authorized reviewer the [CA01 request](TCB_PARTIAL_E2E_CA01_REVIEW_REQUEST.json), [candidate](TCB_PARTIAL_E2E_CA01_CANDIDATE.json) and [unsigned decision template](TCB_CA01_AUTHENTICATED_DECISION_TEMPLATE.json). All 23 review subjects are prefilled. The reviewer independently fills the disposition, rationale, qualified evidence, counterevidence, and the three provisional lifecycle records, and binds the enrolled authority and actual decision clock. A genuine N/R disposition is required for RG-RISK if the reviewer accepts the candidate. The operator cannot fill or sign the reviewer's decision.

With the reviewer on their trusted signing session, set `TCB_REVIEW_PAYLOAD` to their completed JSON, `TCB_REVIEWER_PRIVATE_KEY` to their existing private-key path, and `TCB_REVIEW_DECISION` to the enrolled submission path. Run from the repository root. The signer reads the private key locally. The written record contains only the public decision envelope and signature.

```sh
python3 -B - <<'PY'
import os, json
from pathlib import Path
from tools.maintenance.common import atomic_json
from tools.scoring.vn30_delegation_operator import envelope
payload = json.loads(Path(os.environ['TCB_REVIEW_PAYLOAD']).read_text())
signed = envelope(payload, Path(os.environ['TCB_REVIEWER_PRIVATE_KEY']))
atomic_json(Path(os.environ['TCB_REVIEW_DECISION']), signed, immutable=True)
PY
```

## Exact owner grant

Set `VN30_TCB_LIFECYCLE_HOST` to the absolute enrolled host JSON path. Set `TCB_OWNER_PAYLOAD` to an output file outside the repository. Prepare the exact canonical signing subject:

```sh
python3 -B -m tools.scoring.tcb_delegated_lifecycle --mode prepare-grant > "$TCB_OWNER_PAYLOAD"
```

The owner verifies the emitted payload and its SHA-256, then uses their existing private key from their trusted signing session. Set `TCB_OWNER_PRIVATE_KEY` to that local key path. The command rederives the enrolled payload, verifies the signature with the trusted public key and installs only the exact scoped grant. No individual stage approvals are required.

```sh
python3 -B - <<'PY'
import os, json
from pathlib import Path
from tools.maintenance.common import atomic_json, digest_json
from tools.scoring import tcb_delegated_lifecycle as lifecycle
from tools.scoring.vn30_delegation_operator import envelope
host = json.loads(lifecycle.trusted_host_file(os.environ['VN30_TCB_LIFECYCLE_HOST']).read_text())
prepared = json.loads(Path(os.environ['TCB_OWNER_PAYLOAD']).read_text())
payload = lifecycle.production_payload(host)
assert prepared == {'payload': payload, 'sha256': digest_json(payload)}
store = lifecycle.trust.LifecycleOperatorStore(host['operatorStore'])
signed = envelope(payload, Path(os.environ['TCB_OWNER_PRIVATE_KEY']))
store.verify(signed)
with store.lock():
    atomic_json(store.path(payload['id'], 'delegation'), signed, immutable=True)
PY
```

## Live resume

The operator must serve the pinned TCB overlay with the same host configuration at the signed origin while retaining the prior FPT and ACB routes. The existing deployment currently serves the historical build. Verify the deployed overlay and old publications before starting the live writes. After the signed owner grant and independent decision are installed, resume with:

```sh
python3 -B -m tools.scoring.tcb_delegated_lifecycle --mode resume
python3 -B -m tools.scoring.tcb_delegated_lifecycle --mode read
```

The resume command advances through all eligible stages and emits their receipts. Live closure requires the final `CLOSE` receipt with environment `PRODUCTION` and exact HTTP readback. TCB remains 22/23 numeric, 19 confirmed, three provisional, RG-RISK N/R, 43 assessed points across 96 weight, full score null and actionability blocked. No new implementation, isolated rerun, or live scores were written in this session.

## Personal Mac enrollment choices

The proposed loopback origin, `PRODUCTION` environment on the personal Mac, Project Owner role, named executor `Codex`, a UTC window of up to seven days, signed revocation and `PRODUCTION_CLOSED` target fit LD01 and LD05. The template now prefills `Codex`. The actual validity window remains unset until activation. The reviewer name “ChatGPT CIO” alone provides no authenticated identity. The implemented verifier accepts only a detached OpenSSL signature over the canonical decision using the separately enrolled reviewer's public key. Neither a ChatGPT transcript nor an owner-signed copy proves reviewer authorship in this implementation. No eligible ChatGPT CIO signing or attestation mechanism was found.

If no approved owner key exists, the owner can explicitly enroll an encrypted PEM locally. The existing signer takes a PEM file path through `/usr/bin/openssl`. It does not directly sign with a non-exportable Keychain key. The owner may keep the passphrase in Keychain and enter it in the trusted terminal prompt. The key file remains encrypted and outside the repository. These commands are for the owner to run upon authorizing their own key enrollment. They refuse to replace an existing key.

```sh
umask 077
TCB_TRUST="$HOME/Library/Application Support/VN30/tcb-production"
mkdir -p "$TCB_TRUST/operator" "$TCB_TRUST/keys"
chmod 700 "$TCB_TRUST" "$TCB_TRUST/operator" "$TCB_TRUST/keys"
export TCB_OWNER_PRIVATE_KEY="$TCB_TRUST/keys/owner-private.pem"
if [ ! -e "$TCB_OWNER_PRIVATE_KEY" ] && [ ! -e "$TCB_TRUST/operator/owner-public.pem" ]; then
  /usr/bin/openssl genpkey -algorithm RSA -pkeyopt rsa_keygen_bits:3072 \
    -aes-256-cbc -out "$TCB_OWNER_PRIVATE_KEY" &&
  /usr/bin/openssl pkey -in "$TCB_OWNER_PRIVATE_KEY" -pubout -out "$TCB_TRUST/operator/owner-public.pem"
fi
shasum -a 256 "$TCB_TRUST/operator/owner-public.pem"
```

Use that public digest and store path in the host template. The independent reviewer must supply their own enrolled public key and sign the exact CA01 decision through a signing environment they control. If ChatGPT CIO cannot provide this authenticated submission, the owner needs to designate an independent reviewer who can. No enterprise identity service is required. Do not send either private key to Codex.

For revocation after enrollment, run from the owner signing session with the installed host config and existing private-key path, and set `TCB_REVOCATION_REASON` to the actual reason:

```sh
python3 -B - <<'PY'
import os, json
from pathlib import Path
from tools.scoring import tcb_delegated_lifecycle as lifecycle
host = json.loads(lifecycle.trusted_host_file(os.environ['VN30_TCB_LIFECYCLE_HOST']).read_text())
store = lifecycle.trust.LifecycleOperatorStore(host['operatorStore'])
record = store.revoke(host['grantId'], Path(os.environ['TCB_OWNER_PRIVATE_KEY']),
                      os.environ['TCB_REVOCATION_REASON'])
print(record['status'], record['sha256'])
PY
```
