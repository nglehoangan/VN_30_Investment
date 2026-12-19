# VNM migration execution plan

**Proposed mode** `incremental-research-assessment`, scoped to VNM, RETAIL, 30 October 2026 and unified research methodology v1.0. The membership pin `vn30-20260803-reviewed-20261115` supports this cutoff and ends on 15 November 2026. Future scope is retained-only and isolated research. [Exact proposed grant scope](VNM_MINIMUM_REASSESSMENT_SCOPE.json)

## VNM-specific predecessor requirement

`assessment_scope()` requires an accepted `vn30-wr01-scorecard-v1` predecessor with identical methodology pins, matching ticker and sector, explicit research grant/acceptance lineage and a **strictly earlier** cutoff. The verified formal VNM card fails both the method/contract predicate and the earlier-cutoff predicate. Renaming or backdating it would invalidate lineage. The stock command cannot execute this migration today. [WR01 worker](../../../../tools/scoring/vn30_research_worker.py) · [WR01 readiness](../../vn30-research-consolidation/wr01-v1.0/VN30_ECONOMIC_WORKER_REGISTRATION_AND_EXECUTION_READINESS.md)

The minimum mechanism is a VNM-specific import of the **owner-accepted** crosswalk as a distinct same-date migration input, pinned to the exact formal card, PUB-04 subject, research method and independently reviewed per-row qualifications. It must allow only qualified B rows to seed the isolated successor, dispatch only the exact authorized C rows, preserve both method identities and original cutoff, and prevent unqualified rows from supplying points. Keep the ordinary same-method earlier-cutoff guard intact. Reuse WR01 dispatch, freeze, Analyst/Reviewer, Effective Score and isolated result contracts downstream. This bridge is an acceptance dependency of the actual VNM migration, not a generic readiness package. Nothing in this packet registers it or grants execution authority.

## Verified commands and future handoff

The read-only and planning commands below use the current checkout. Registry readback shows RETAIL and both modes. Prepare and dry-run verify the VNM identity, 30 October cutoff and route. The isolated WR01 test suite exercises RETAIL full and same-method incremental dispatch, Analyst ingestion, distinct Reviewer submission, missing-record failures, provisional/Effective Score handling and isolated readback. These tests establish the worker pieces and do not exercise a formal-to-research bridge.

```sh
vnm_wr01() {
  python3 -B tools/scoring/vn30_research_readiness.py \
    --ticker VNM --cutoff 2026-10-30 \
    --universe-version vn30-20260803-reviewed-20261115 \
    --methodology-version vn30-unified-research-methodology-v1.0 "$@"
}
vnm_wr01 --mode prepare-only
vnm_wr01 --mode plan-only
vnm_wr01 --mode dry-run
vnm_wr01 --mode readback --worker-registry
python3 -B -m unittest discover -s tests/unit -p 'test_vn30_research*.py'
```

The following is the existing WR01 command interface. Completion of the VNM-specific bridge, exact owner grant, eligible freeze and research role bindings is required before using it with real VNM inputs. No bridge flag exists in the current CLI.

```sh
store="$(mktemp -d)/vnm-research"
grant='REPLACE_WITH_REGISTERED_OWNER_GRANT_SHA256'
vnm_migration() {
  vnm_wr01 --mode incremental-research-assessment \
    --authorization "$grant" --store "$store" "$@"
}
vnm_migration
vnm_migration --analyst /path/to/vnm-analyst.json
vnm_migration --reviewer /path/to/vnm-review.json
vnm_migration --result-readback
```

Use the orchestrator for serial scope and receipts, evidence coverage for retained inventory/freeze, S1–S5 for RETAIL normalization, and structural N/R remediation for specific dependencies. Incremental scoring owns the qualified carry and reviewed affected set. External evidence skill applies only to material already retained and eligible. Publication hygiene retains the original formal record and submits the isolated research successor for separate acceptance. Preserve direct versus provisional status, evidence dependencies, expiry and confidence. [FA03 responsibility matrix](../../vn30-research-consolidation/fa01-fa05-v1.0/VN30_SKILL_RESPONSIBILITY_MATRIX.json) · [Codex execution prompt](../../vn30-research-consolidation/wr01-v1.0/CODEX_RESEARCH_EXECUTION_PROMPT.md)
