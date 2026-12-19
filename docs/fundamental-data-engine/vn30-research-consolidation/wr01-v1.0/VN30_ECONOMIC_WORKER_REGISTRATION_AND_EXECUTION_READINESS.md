# VN30 economic worker registration and execution readiness

**RESEARCH_EXECUTION_READY_WITH_LIMITATIONS**. The registered Codex-assisted adapter supports full and same-method incremental research assessment for INDUSTRIAL, RETAIL and BANK. Full transactions were exercised in four retained sector contexts with synthetic assessment inputs. The incremental transaction was exercised on RETAIL. The serial CLI handles validation, lifecycle and aggregation. Each live research run still requires exact owner authorization, qualified retained inputs, an authorized Analyst and an independent Reviewer. The authorization registry is empty.

## 1. Predecessor and denial

FA01–FA05 implementation `b9daa3eb3587bc02e28b78d75bde4b313f538696` and acceptance `d6e811b5d691d0f25622fa7af028c931b15da8de` established `RESEARCH_ROLLOUT_READY_WITH_LIMITATIONS`. Both execution modes previously reached the unconditional `RESEARCH_WORKER_NOT_REGISTERED_AND_FUTURE_SCOPE_REQUIRED` in `run()` before loading the universe. They now resolve the adapter and enforce membership and an exact grant. The eligible cutoff window for `vn30-20260803-reviewed-20261115` is 3 August through 15 November 2026. Later cutoffs require qualified successor membership. [FA01–FA05 acceptance](../fa01-fa05-v1.0/VN30_RESEARCH_SCORING_FA01_FA05_FINAL_ACCEPTANCE_REPORT.md)

## 2. Registration and reused infrastructure

The worker registry binds adapter v1.0, unified methodology v1.0, both modes, all 23 matrix rubric requests, the three supported sector routes and staged input/output contracts. The adapter reuses `Universe`, `prepare`, input identity checks, source hashing, the serial `Rollout` store and immutable results. It uses the existing methodology and route matrix, coverage validation, and TypeScript `validateRej` for the two REJ rubric routes. Research checkpoints follow Prepare → Adoption → Preflight → Scoring and retain the analysis and validation lineage. The formal workflow and issuer adapters retain their original contracts. [Worker registry](RESEARCH_WORKER_REGISTRY.json) · [Owner grant registry](RESEARCH_EXECUTION_AUTHORIZATIONS.json)

| Retained context | Route | Reusable components |
|---|---|---|
| FPT, 13 November 2026 | INDUSTRIAL | REJ fact, review, applicability and result contracts. Existing FPT executable remains exact replay. |
| VNM, 30 October 2026 | RETAIL | Governed current-data receipt, exact normalized issuer inputs and original formal reference. |
| ACB, 30 October 2026 | BANK | V4 candidate, accepted bank data and stored readback. |
| TCB, 30 October 2026 | BANK | Isolated approved 20-rubric artifact and BANK route inputs. Publication acceptance remains separate. |

Sector dispatch passes the approved sector and exact rubric route references to the Analyst. The other sectors require execution qualification. The adapter depends on the seven FA03 skills and their pinned route references. The command line does not drive an analyst session or rerun every issuer-specific executable. Reviewer analysis remains necessary for economic interpretation, route precedence and supported ceilings, especially alternate sector routes. Structured arithmetic is checked when furnished. Narrative calculations and source-to-claim interpretation remain Reviewer responsibilities. [FA03 responsibilities](../fa01-fa05-v1.0/VN30_SKILL_RESPONSIBILITY_MATRIX.json) · [Codex task template](CODEX_RESEARCH_EXECUTION_PROMPT.md)

## 3. Authority, retained inventory and dispatch

This is a trusted local operator boundary. Only an owner-authorized operator adds exact grant pins to the dedicated registry and supplies the separately authored submissions. The runtime verifies bytes, actor labels, exact bindings and cross-record hashes. The labels do not authenticate actors or establish reviewer independence by themselves.

Use UTF-8 JSON. A pin is `{"path":"repo-relative/file","sha256":"<raw file SHA-256>"}`. `digest(value)` is the existing `tools.maintenance.common.digest_json` canonical JSON digest. The shared `identity` has `ticker`, `cutoff`, `sector`, `mode`, `universe` (full universe pin from Prepare) and `methodology` (`vn30-unified-research-methodology-v1.0`).

- Grant contract `vn30-wr01-grant-v1` has status `OWNER_AUTHORIZED`, the `identity`, canonical `worker` digest from registry readback, exact `methodologyPins` from the adapter, `evidencePolicy: RETAINED_ONLY`, `outputScope: ISOLATED_RESEARCH_ONLY`, an `ownerDirection` pin, a `freeze` pin, distinct `analyst` and `reviewer` labels, `alternateRoutes`, and `incremental`. Only the retained-use policy is supported. The grant cannot authorize formal scoring, acquisition, deployment, publication or ranking.
- The authorized Analyst inventories retained sources using the existing evidence skill. Freeze contract `vn30-wr01-freeze-v1` binds `identity`, `evidencePolicy`, text `utilization` and `sectorNormalization`, a `sources` object keyed by evidence ID and a `dependencies` object mapping each of the 23 rubric IDs to evidence IDs. Each source records `ticker`, `cutoff`, `periodEnd`, `availableBy`, `scope`, `unit`, `qualification`, `locator` and `pin`. Record only eligible evidence at the grant cutoff. The adapter checks identity, time, hash and dependency membership, then dispatches against that freeze. Qualification of underlying source assertions remains part of the evidence and Reviewer work.
- `alternateRoutes` maps rubric ID to route name to the exact `method`, approved `source` pin, `provisionalAllowed` boolean and `bands` (label/min/max, when using a noncanonical numeric route outside REJ). Derive bounds from the referenced approved route. The CLI checks approval provenance and rubric membership, validates canonical bands from the matrix, and delegates REJ judgment validation to the existing implementation. Put `incremental: null` in a full grant.

## 4. Full and incremental execution

Full dispatches all 23 rubric requests. Every dispatched rubric requires an Analyst and a Reviewer record, including genuine N/R. The consumer preserves zero, distinguishes current and provisional points, and emits a complete 100-point research total only when all 23 Effective Scores are numeric. Partial results report assessed points and rated weight. The staged result is pending owner acceptance and carries category coverage, rubric reasoning, sources and limitations.

- Analyst envelope `vn30-wr01-analyst-v1` includes `identity`, `dispatchHash`, `author` and `rows`. Each row has `current` and optional `historical`. An assessment has `route`, nullable integer `points`, `judgment`, and `nrCode` for N/R. Judgment includes `methodology`, `rubric`, `band`, `judgment`, `facts`, `calculations`, `estimates`, `support`, `counterevidence`, `limitations`, five confidence dimensions and any `maximum` support. Cite frozen evidence as `{statement, refs}`. A calculation can include `arithmetic: {operands, operator, result, tolerance}`, using decimal strings and ADD, SUBTRACT, MULTIPLY or DIVIDE. N/R includes `dependency` and `whyNoBand`. REJ uses the approved REJ method ID and band strings. The generic envelope uses the unified method ID with route-specific bounds and source references.
- Reviewer envelope `vn30-wr01-review-v1` binds the same dispatch and identity, its authorized `author`, `analystHash`, and exact scoped `rows`. Each review binds `proposalHash`, six `checks` (RV01–RV06 with evidence references), `disposition` and `blockers` (RB01–RB05 with challenge, requirement, defect, effectOnBand and alternative). The CLI recognizes `ACCEPTED_WITH_LIMITATIONS`, `RETAIN_NR`, `REVISION_REQUIRED` and `REJECTED`. A coordinated revision adds `supersedes` with the initial Analyst hash and needs a new review. The initial handoffs stay on disk.
- If the current proposal is N/R, a qualified historical proposal may supply a provisional point under an explicitly bound eligible route. Include `historical: {cutoff, assessment}` in the Analyst row. The Reviewer includes a separate `historical` disposition and `applicability` with `reviewedAt`, `applicable: true`, `materialInvalidation: false`, evidence-backed `basis`, `expiresOn` and `nextReviewTrigger`. WR01 requires a dated expiry and a trigger for machine-checkable resume.
- Incremental requires the exact predecessor result and separately pinned research acceptance. Set `incremental` to `{result, acceptance, materialChanges, authorizedRubrics, applicability}`. The acceptance contract `vn30-wr01-accepted-predecessor-v1` binds status `ACCEPTED_RESEARCH_ONLY`, `result`, predecessor `identity` and its `executionAuthorization` pin. Compare exact methodology and version pins. The adapter diffs frozen per-rubric dependencies and alternate routes, then unions reviewed material changes specified as rubric-to-reason. It requires exact authorized scope and dated unaffected-row applicability. It writes a successor and preserves original rows and dates. It stops for a scope decision if compatibility fails, the affected scope falls outside authority, or all rows would need refresh. Earlier formal or REJ artifacts require an independently accepted compatibility crosswalk before they can serve as WR01 predecessors.

## 5. Commands

The five read-only and readiness examples were verified against the retained FPT context. The same execution route was exercised with isolated, in-process test grant registries. Live entries require owner direction.

```sh
vn30_research() {
  python3 -B tools/scoring/vn30_research_readiness.py \
    --ticker "$ticker" --cutoff "$cutoff" --universe-version "$universe" "$@"
}
ticker=FPT
cutoff=2026-11-13
universe=vn30-20260803-reviewed-20261115
vn30_research --mode prepare-only
vn30_research --mode plan-only
vn30_research --mode dry-run
vn30_research --mode readback --worker-registry
vn30_research --mode readback
```

For an authorized execution, set the exact ticker and cutoff and the owner grant hash, then choose the mode. Reuse the same store on every resume. For a cutoff with no exact retained sector context, include the owner-bound `--sector` on each invocation.

```sh
store="$(mktemp -d)/vn30-research"
grant='REPLACE_WITH_OWNER_GRANT_SHA256'
mode=full-research-assessment
# Use mode=incremental-research-assessment with a separate matching grant.
execute() {
  vn30_research --mode "$mode" --authorization "$grant" --store "$store" "$@"
}
execute
execute --analyst /path/to/analyst.json
execute --reviewer /path/to/reviewer.json
execute --result-readback
```

Start returns `AWAITING_ANALYST` with the dispatch and its digest. Analyst submission returns `AWAITING_REVIEWER`. The reviewer submission returns a challenge or a validated `COMPLETED` receipt. For an authorized revision, repeat Analyst and Reviewer submissions with new files and the exact supersession binding. To resume, rerun `execute` with the same inputs. Readback emits the immutable receipt with the `SCORING` scorecard. It requires the same grant and scratch store. Archive the result and its lineage through the existing hygiene skill when the owner accepts.

## 6. Isolated validation and regression

Synthetic transactions exercised exact grant → worker → sector dispatch → immutable freeze → Analyst → Reviewer → executable validation → Effective Scores → research aggregation → isolated readback. The incremental test changed only BQ-MOAT, preserved the other 22 rows and the original scorecard, and tested methodology mismatch and scope mismatch. Historical CA-REINV carried a provisional point while its direct current judgment stayed N/R. Synthetic tests include a bounded revision and immutable initial records.

Negative checks cover missing registration or grant, wrong ticker, cutoff or method, unsupported sector, unverified membership, wrong role/scope, missing Analyst or Reviewer, invalid rubric band, missing facts, cross-ticker submission, evidence acquisition, production scope, publication fields and completed-score mutation. Dry-run dispatches zero economic workers and writes zero scores.

| Verification | Result |
|---|---|
| Python readiness, WR01, single-ticker and retained FPT REJ replay | 32 passed |
| TypeScript capital allocation research/bounded/targeted and proxy | 43 passed |
| Formal parity | CURRENT_PARITY_PASS |
| Formal Node suite | 33 passed with `NODE_OPTIONS=--experimental-sqlite` |
| Official FPT V8 | Exact-scope isolated replay and retained body hash verification passed |
| FPT REJ | Exact replay, 47/100, all 23 Effective Scores, formal score null |
| Typecheck | Same five baseline diagnostics, zero new |

Retained VNM, ACB, TCB and FPT score records and canonical/REJ methodology, PX04/PX05, Risk Policy and formal authority were checked against the starting tree. [Validation receipt](TEST_RESULTS.json)

## 7. VNM future migration preparation

The FA05 comparison anchor is `VNM-current-remediation-unadopted`, RETAIL, formal methodology `current-scoring-proposed-20261117` v1.0.0, 43/100, economic cutoff `2026-10-30T23:59:59.999Z`, input known-at `2026-11-18T00:52:58.768Z`. Raw scorecard SHA-256 is `e8b15cf20f7c51676e8430f25c1d4270f9f7d3545c5f9905dabd1007e9437e2f`. Resolve any later accepted publication and matching authority before migration, and preserve the isolated anchor independently. The October cutoff and November known-at date are different eligibility predicates. Test availability on each input and record separately any allowed retrospective evidence. [Retained VNM anchor](../../vnm-publication-blocker-closure/2026-11-18/real-rehearsal/ISOLATED_SCORECARD.json)

Reuse the retained RETAIL scope, qualified observations and the subset of historical rubric records whose facts, period, route meaning and approval survive the crosswalk. The retained source includes 23 scored rows. Candidate review starts with CA-REINV and CA-DIL where REJ changes the route, checks the applicable WP1–WP7 amendments against each other rubric, and widens only for concrete changed dependencies. Valuation reviews separately trace price, share basis and information-window changes. Existing zero-point rows need affirmative support under the successor route. Formal current-purpose rows require an owner-approved research compatibility crosswalk before entering WR01 as exact predecessor rows. VNM incremental execution therefore remains contingent on that crosswalk, a qualified RETAIL freeze, an authorized affected set, named Analyst and Reviewer and exact owner acceptance. [FA05 migration plan](../fa01-fa05-v1.0/VN30_EXISTING_SCORECARD_MIGRATION_PLAN.md)

## 8. Scope, changed files and handoff

Actual assessments, accepted score mutations, new financial evidence, canonical methodology or weight edits, REJ semantic edits, PX04/PX05 edits, Risk Policy changes, formal authority changes, production activations and production publications all total zero. All new score-bearing test records were synthetic and isolated. Approved FPT results were replayed in isolation.

Implementation commit `ee73436aa5de329672ec1214ce4a0c6119256ad7`. Changed paths are the readiness CLI, WR01 staged worker, REJ adapter, readiness and worker Python tests and this WR01 package. Refer to the artifact manifest for exact paths and hashes. No push. Submit for owner acceptance and stop. [Artifact hashes](ARTIFACT_SHA256.txt)
