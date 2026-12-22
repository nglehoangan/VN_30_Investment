# VCB · 2026-11-30 · BANK

Use the existing trusted native operator session. No Hybrid activation is needed for this check. Never put private keys or passphrases in the workspace.

1. Native administrator confirms VN30_OPERATOR_STORE and VN30_DELEGATION_EXECUTOR from the registered launcher. Verify owner-public.pem against e5e24770d92f9838365949f2b9114923d023031224a719232bbb96e8c2531277 and reviewer-public.pem against 65abc1f37ca5e73026f44ddfb4df25b6bbc151f5d691e9515444db9b072c0af4.
2. Owner and independent reviewer custodians supply distinct native detached RSA-SHA256 hex signatures over the canonical payload of ../VCB_SG01_PREFLIGHT_20261130.json (f0fc846631d8e62cdd6ebe61b07446905d4d6d4c1c8e43cfee47dd931f5040a8). Administrator verifies and installs the existing release envelope with payload, ownerSignature and reviewerSignature as sg01-VCB-2026-11-30.release.json. Stop on conflict or revocation. Scope is REGISTERED_PREFLIGHT_ONLY.
3. In parallel verify and install ../uto-v1/wr01-VCB-2026-11-30.subject.json unchanged under its basename in the protected store (9c9883425f0b14863f748145ec115c0cc489dd98610b93b39c3346cfa3cb4244). Never overwrite conflicting intake. Run from repository root.

    python3 -B docs/maintenance/vcb-20261130/verify_native.py

The check reuses existing validation functions without enrollment or dispatch. Only if authenticated discovery establishes no eligible grant, reconcile ../uto-v1/production-enrollment/VCB_WR01_DECISION_SUBJECT.json (5ffc3a7dd1e6271baa4d5e1faa33a523b93643269b83efa11b32c9359f02db92) against current pins for Owner decision. Ambiguity or configuration failure requires operator resolution first. After both gates pass run the native coordinator.

    python3 -B -m tools.scoring.vn30_lifecycle --ticker VCB --cutoff 2026-11-30 --universe-version vn30-20260803-lifecycle-20261130 --mode goal --target-stage close --delegation auto

## Independent preparation

BANK_MAPPING.json and RUBRICS.json are unsigned preparation. Source custodian must bind the authentic Q3 and June capital mirror records with document IDs, role, source URL, retrieval time and SHA-256. Resolve calendar coverage and raw close unit before cutoff valuation. FR service owner must supply security-bound dated observations and a trusted execution receipt. FR_ADAPTER_INPUT_CANDIDATE.json checks identity only. See DOWNSTREAM.json for service pins and unresolved checks. Service maintainers must qualify the VCB adapter, assessment, reference and executable pins and register downstream goal handlers. Independent review, adoption, dataset admission, consumer readback, formal scoring and publication remain gated. No score or cleanup from this package.
