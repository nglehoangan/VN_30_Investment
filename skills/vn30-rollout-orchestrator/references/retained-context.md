# Retained context for maintenance v1

Use this by default for presentation of supported 2026-11-30 retrospective files. For other scopes continue the original native workflow without projecting unsupported evidence. It cannot dispatch, sign, issue evidence, authorize scoring or replace a reviewer. Use the active single-ticker guard. Keep the reviewed binary profiles and all original receipts intact.

1. Read the single-ticker contract and FR01–FR12. Resolve one issuer, cutoff, sector, universe and stage. Start with the annual disclosure, separately from interim history. Load only references required by the current operation.
2. Request a bounded projection from the repository root. Use the exact prepared identity. For example, the following reads the accepted research history without re-running scoring.

```sh
python3 -B skills/vn30-rollout-orchestrator/scripts/runtime.py context --ticker VCB --sector BANK \
  --cutoff 2026-11-30 --universe-version vn30-20260803-lifecycle-20261130 \
  --stage incremental --role analyst --rubric CA-DIL
```

3. Annual and incremental packets each allow 4096 UTF-8 bytes. Resume allows 2048 and review allows 8192 including the newline. Overflow returns references. Use --rubric for one exact row. Retrieve a stored projection from outputs/maintenance/retained-context/EXECUTION_ID/FILENAME and verify its SHA-256 on a cache hit. A change to any bound input or projection code produces a different key. The original receipt remains authoritative. Reviewer packets omit the analyst's verdict. Use original evidence in a distinct reviewer context and preserve independent review requirements.
4. For retained evidence, select fields via their original JSON pointers, preserving null, units and zero. Use read-pdf-json-first for missing document fields. Use the owning read-only service for database observations. Reuse approved native calculations and incremental.py manifests only after validating their dependencies. A review projection does not verify expiry, revocation, material events, publication clocks, source coverage or current eligibility. Run native checks at use time and stop on drift.
5. Use shared blocker groups only for reporting. Rebuild on any changed queue receipt. Never skip individual authority or eligibility checks. Record tool bytes and elapsed time outside the signed outputs. Use actual provider usage IDs or cumulative deltas for token accounting. Unattributed requests stay unattributed. A budget overrun narrows the requested fields. It cannot drop mandatory evidence, restrict independent review or silently alter an economic result.

The context operation defaults to resume and analyst. Select --role reviewer explicitly for the independent context. It never calls the lifecycle. For a supported receipt use --receipt FILE relative to outputs/vn30-rollout/acceptance/ticker-cutoff. Only bounded object fields or byte count, path and hash are returned. Use an exact page or field for follow-up. Never relay whole images, raw command streams or base64 through chat for inventory. Preserve original receipts and exit codes. The operational native workflow and its checks remain mandatory if presentation returns CONTEXT_UNAVAILABLE.
