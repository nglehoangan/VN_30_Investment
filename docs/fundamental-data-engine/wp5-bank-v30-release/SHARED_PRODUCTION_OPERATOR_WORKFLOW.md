# VN30 shared production operator workflow

## One-time host enrollment

The trusted operator provisions a real directory controlled by the operator, with owner-public.pem, no group or world write access, and the registered executor identifier. Configure VN30_OPERATOR_STORE with that directory and VN30_DELEGATION_EXECUTOR with that identifier. A scoped signed delegation is eligible only when the existing operator verifies its action, subject and expiry. Use existing registered identities and keys. Keep private keys on the signing hosts.

Provision the independently verified Owner public key at VN30_OWNER_PUBLIC_KEY and its exact SHA-256 at VN30_OWNER_PUBLIC_KEY_SHA256. Configure VN30_SHARED_TRUST_REGISTRY with the Owner-signed public registry file and VN30_SHARED_TRUST_SHA256 with its exact file hash. The registry is an envelope with payload and hexadecimal signature over UTF-8 canonical JSON sorted keys, compact separators, unescaped Unicode and no trailing newline. Payload contract is vn30-shared-host-trust-v1 and active must be true. Its registry fields are:

- reviewers — real registered id, role INDEPENDENT_CIO, approved sectors, exact publicKey file pin and active status.
- frIssuers — real registered id, profile FR_COMPANY_ASSESSMENT, approved sectors, exact publicKey file pin and active status.
- dispatcher — exact shared dispatcher source pin approved for the host.
- reviewSubjects — exact authorized payload digests for reviewer intake.
- companyRegistrations — one exact identity and cutoff per issuer job, profile FR_COMPANY_ASSESSMENT, absolute authorized database, dispatcher pin, FR issuer id, financialResearchIdentity, financialReporting receipt pin, and issuerProof pin when available.

File pins contain path relative to the repository and SHA-256. Host provisioning must control source trust and registry replacement. Register the approved executable with the trusted mutation host separately. WP5 BANK activation still requires the exact approved chronology executable and a signed activation envelope under vn30-wp5-bank-host-release-v2. Required activation payload fields include approvedPackage, successorExecutables, scope BANK_RESEARCH_ONLY, noLegacyFallback true, version wp5-analyst-forecast-v3.0-bank-isolated, effectiveOn and retrospectiveScopes. Each retrospective scope binds ticker, securityId, exchange, sector, information cutoff and the pinned universe. Execution date comes from the host. No historical PIT permission is created.

Use the existing operator verification on the actual matched delegation, without supplying a fixture id or private key:

```sh
python3 -B -m tools.scoring.vn30_delegation_operator --store "$VN30_OPERATOR_STORE" \
  verify --id "$DELEGATION_ID" --operation "$REQUIRED_OPERATION"
```

## Per-assessment CIO and FR

For MBB use the prior exact 23-proposal payload with SHA-256 9da2984575d758ba67434e6e74aa32b119e8ffb691d5b53cfa54fe7bc27c65b8. The enrolled identity is the real independent reviewer assigned as ChatGPT CIO. Verify the bytes and strings before the reviewer signs. The CLI reads a raw detached RSA/SHA-256 signature. No writable production destination is involved in this step.

```sh
shasum -a 256 "$REVIEW_PAYLOAD"
openssl dgst -sha256 -sign "$REVIEWER_PRIVATE_KEY" -out "$REVIEW_SIGNATURE" "$REVIEW_PAYLOAD"
openssl dgst -sha256 -verify "$ENROLLED_REVIEWER_PUBLIC_KEY" -signature "$REVIEW_SIGNATURE" "$REVIEW_PAYLOAD"
python3 -B -m tools.scoring.vn30_shared_production review-intake \
  --payload "$REVIEW_PAYLOAD" --signature "$REVIEW_SIGNATURE"
```

Expected status is INDEPENDENT_SIGNATURE_VERIFIED_PENDING_GOVERNED_ACCEPTANCE. The result binds the exact signed subject and reviewer. It does not turn the read-only intake into a research acceptance artifact. Use the registered successor acceptance consumer to bind independent disposition and actual proposal rows into the existing accepted predecessor protocol. For MBB this consumer must support the retained Campaign V2 and isolated v3 native lineages without reusing or rewriting the old grant.

Once accepted lineage and a complete FR native receipt exist, the enrolled issuer uses the following command on the trusted host. It verifies the native bundle, accepted predecessors, scope and full 100-weight effective coverage with the existing FR Prepare implementation before emitting exact canonical bytes. Sign the bytes out of band and register the issuer proof envelope against the exact receipt.

```sh
export PYTHONPATH="tools/scoring:skills/vn30-rollout-orchestrator/scripts:."
python3 -B -m tools.scoring.vn30_shared_production fr-signing-payload \
  --ticker MBB --cutoff 2026-11-30 --database "$AUTHORIZED_DATABASE" > "$FR_ISSUER_PAYLOAD"
openssl dgst -sha256 -sign "$FR_ISSUER_PRIVATE_KEY" -out "$FR_ISSUER_SIGNATURE" "$FR_ISSUER_PAYLOAD"
openssl dgst -sha256 -verify "$ENROLLED_FR_ISSUER_PUBLIC_KEY" -signature "$FR_ISSUER_SIGNATURE" "$FR_ISSUER_PAYLOAD"
python3 - "$FR_ISSUER_PAYLOAD" "$FR_ISSUER_SIGNATURE" > "$FR_ISSUER_PROOF" <<'PY'
import json
import sys
from pathlib import Path
print(json.dumps({"payload":json.loads(Path(sys.argv[1]).read_bytes()),
                  "signature":Path(sys.argv[2]).read_bytes().hex()}))
PY
python3 -B -m tools.scoring.vn30_shared_production company-prepare \
  --ticker MBB --cutoff 2026-11-30 --database "$AUTHORIZED_DATABASE"
```

After registering issuerProof, expected status is FR_COMPANY_REVIEW_CANDIDATE with rated weight 100, an exact candidate hash and a null formal Company score. The shared dispatcher verifies the issuer’s signature, registered identity and exact destination before calling the installed FR Prepare and research-predecessor checks. Explicit formal review, a reviewed generalized mutation/release qualifier and exact destination authority must bind the resulting Company candidate. Separate publication permission must authorize READ and PUBLISH for that exact issuer output. Resume and verify application readback through the existing orchestrator after these bindings qualify.

```sh
python3 -B -m tools.scoring.vn30_lifecycle --ticker MBB --cutoff 2026-11-30 \
  --universe-version vn30-20260803-lifecycle-20261130 --mode resume \
  --target-stage close --delegation auto
```

The actual host must support the registered stages before the command can return PRODUCTION_CLOSED. Reaching a prepared candidate does not authorize production writes. Do not replace byte-pinned old executable source on a historical or publication path. Separate one-time enrollment from exact issuer materialization, publication and actionability.
