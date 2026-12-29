# VCB BANK · 2026-11-30 · macOS Codex

Run from the repository root. This supersedes the WR01-only profile example. [Resume outcome](PILOT_20261229.json) matched byte for byte. No new business approval requested. Never send credentials, private keys or signing tokens in chat.

## 1. Trusted host administrator

Launch Codex through the registered Mac launcher. Supply the previously authenticated external Owner public key and signed registry with their trusted pins via VN30_OWNER_PUBLIC_KEY, VN30_OWNER_PUBLIC_KEY_SHA256, VN30_SHARED_TRUST_REGISTRY, VN30_SHARED_TRUST_SHA256, VN30_UTO_EXECUTOR, VN30_UTO_PROVIDER=codex. All six were absent. Do not derive pins from unverified local files. The active, unexpired, unrevoked host entry must cover wr01, research, company_assessment, formal_scoring and publication for discovery only. If no matching enrollment exists, use [signed enrollment](../../uto-v1/production-enrollment/HANDOFF.md) with the assigned executor, independent BANK INDEPENDENT_CIO reviewer and existing protected store. No self-enrollment or automatic authority expansion.

```sh
set -eu
python3 -B -m tools.scoring.vn30_uto verify --provider codex
sg=outputs/vn30-rollout/acceptance/annual-baseline-first/final-release/VCB_SG01_CANDIDATE.json
wr=docs/maintenance/uto-v1/wr01-VCB-2026-11-30.subject.json
printf '%s  %s\n' f398fe85637f2245b7cbbe93dd7a07acb09a91e10d45acb2fc2aacc2c8301cd7 "$sg" 9c9883425f0b14863f748145ec115c0cc489dd98610b93b39c3346cfa3cb4244 "$wr" | shasum -a 256 -c -
```

Require ENROLLMENT_VERIFIED and two OK results. If already registered, verify the exact existing release first and skip assembly on a match. Stop on revocation or conflict.

## 2. Signature custodians and release operator

Owner key SHA-256 e5e24770d92f9838365949f2b9114923d023031224a719232bbb96e8c2531277 and distinct reviewer key SHA-256 65abc1f37ca5e73026f44ddfb4df25b6bbc151f5d691e9515444db9b072c0af4. Use the authorized signing services for detached binary RSA-SHA256 signatures over the exact sg file bytes, no newline added. OWNER_SIGNATURE and REVIEWER_SIGNATURE denote returned signature paths. No local signer is available here.

```sh
stage=$(mktemp -d)
python3 -B -m tools.scoring.vn30_uto assemble-release --provider codex --owner-signature "$OWNER_SIGNATURE" --reviewer-signature "$REVIEWER_SIGNATURE" > "$stage/sg01-VCB-2026-11-30.release.json"
printf '%s\n' "$stage"
```

Only after successful exit, the authorized operator installs that verified envelope and the exact wr intake under their original basenames via the protected store procedure. Never overwrite conflicting entries. Resolve WR01 independently if release signing is pending.

```sh
python3 -B -m tools.scoring.vn30_uto resolve --provider codex --workflow wr01 --ticker VCB --cutoff 2026-11-30 --universe-version vn30-20260803-lifecycle-20261130 --subject "$wr"
```

Expect NATIVE_WR01_SELECTED for freeze a7eebdb4bd26f3ff3d21fa304502e4dc4b1b15e03a506d854f84090366c1229c. Zero direct matches here. Only after authenticated standing discovery fails, check [held subject](../../uto-v1/production-enrollment/VCB_WR01_DECISION_SUBJECT.json) against the current identity and freeze. No grant issued.

## 3. FR and S4 owners

The native FR controller must reconcile the 76 pending observations across 23 rubrics to independently reviewed execution receipts. First failure 2026-03-27 BQ-EQ NATIVE_RESEARCH_RECEIPT_PENDING_FORMAL_ADMISSION. Preserve VCB_FR_PORTABLE.json SHA-256 7ce3f6b19e0512c8f48bef8fb99957ad8de7381b4e7efa928537b437f6c95e25. Use the governed successor process if any pin changes. Do not reissue the existing research decision or treat it as an execution receipt.

The data steward must bind [raw price and share evidence](VCB_S4_REPLAY.json) to the approved BANK route. Verify effective allotments, cancellation, rights, treasury movement and buybacks from October 1 through November 30 against issuer or exchange records. The November 3 permission alone cannot prove placement completion or absence. Keep [isolated dataset](VCB_S4_ISOLATED.json) outside production. Require live revocation checks, actual later knowledge time, admission and consumer replay before Company Assessment.

## 4. Resume under the same protected launcher

```sh
python3 -B -m tools.scoring.vn30_uto verify-release --provider codex
python3 -B -m tools.scoring.vn30_uto resume --provider codex
```

Require REGISTERED_PREFLIGHT_ONLY for the exact successor before resume. Resume preserves auto delegation and target close. Company Assessment, formal scoring, independent review, release, publication and verified closure retain their separate gates. No queue advancement before PRODUCTION_CLOSED.
