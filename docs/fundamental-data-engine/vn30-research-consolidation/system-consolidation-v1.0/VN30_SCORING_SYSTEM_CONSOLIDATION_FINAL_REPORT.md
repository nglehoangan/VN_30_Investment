# VN30 Scoring System Consolidation Final Report

2026-12-02 · Local baseline `8d597cea` · **BLOCKED_WITH_EXACT_DEPENDENCIES**

ACB remains CLOSED at **40/100**, FPT remains CLOSED at **47/100**, and the ACB V4 publication was retrieved through its archived runtime and website. The campaign added a validated 23-rubric execution index, a signed delegation path for reversible cleanup, and a single-ticker entry point for status, retained-publication replay and authorized isolated WR01 research. Full production automation requires qualified live stage adapters and additional gate integrations. The standard checkout build and typecheck still fail on two errors in a frozen ACB adapter.

The [final automation closure follow-up](#g-final-autonomous-production-automation-closure) records the active build PASS and remaining lifecycle dependencies against local baseline `d7bb42b8`.

## A. Rubric completeness

The [execution index](../fa01-fa05-v1.0/VN30_RUBRIC_EXECUTION_INDEX.json) resolves the existing [methodology registry v1.3](../fa01-fa05-v1.0/VN30_RESEARCH_METHODOLOGY_REGISTRY_v1.3.json), [assessment matrix](../fa01-fa05-v1.0/VN30_23_RUBRIC_ASSESSMENT_MATRIX.json), [canonical scoring model](../../../../src/domain/scoring/methodology.ts) and [sector registry](../../../../src/domain/scoring/methodology/sectors.ts). The index points to implementation, tests and the owning Skill. The resolver checks exactly 23 distinct identities, 100 maximum points, matching canonical bands, method and predecessor pins, executable and acceptance pins, structured predecessor order, supported rubric mappings and file references. Route-specific data, ceilings, confidence, counterevidence, applicability and reassessment criteria resolve through the original contracts. Eligibility for each alternate route still depends on the exact method and observation.

The table uses frozen publication replay for the ACB and FPT examples. **P** marks a provisional Effective Score. Confirmed zero remains numeric. The FPT production purpose uses the retained INDUSTRIAL formal binding. The TECHNOLOGY route elsewhere in the repository has its own purpose and qualification.

| Rubric | Max | Governing route and key evidence | ACB | FPT |
|---|---:|---|---:|---:|
| BQ-EQ | 8 | WP1 evidence sufficiency and history. Comparable returns, capital and hurdle. BANK uses common earnings, equity and cost of equity. | 3 | 5 P |
| BQ-MOAT | 6 | WP1 economic mechanism and observable outcomes. Segment, customer and competition evidence, persistence and attributable economics. | 3 P | 3 |
| BQ-CASH | 6 | WP1 sector cash recognition. Industrial CFO, earnings and CAPEX. BANK interest realization, collections and provision scope. | 3 | 3 P |
| BQ-RES | 5 | WP1 sector resilience. Concentration, pricing and historic shocks, including BANK funding and credit sensitivity. | 3 | 3 P |
| FH-BS | 6 | WP2 canonical balance-sheet route. Capital, obligations and sector-appropriate asset quality. | 3 | 3 |
| FH-LIQ | 4 | WP2 v1.2 Method B before eligible Method A, whose ceiling is 3/4. Maturities, accessible funding and applicable proxy qualification. | 2 | 2 |
| FH-STRESS | 5 | WP2 v1.2 Method B before eligible Method A, whose ceiling is 4/5. Earnings, capital and adverse obligations. | 2 | 2 |
| GQ-HIST | 5 | WP3 detailed then normalized public history, capped at 4/5. Comparable earnings and share basis across the cycle. | 2 | 3 |
| GQ-FWD | 5 | WP3 detailed then bounded forward route, capped at 4/5. Current financial basis, drivers and horizon. | 2 | 3 |
| GQ-INC | 5 | WP3 Direct → PX02 → capital productivity, capped at 3/5 for Method A. Aligned earnings and incremental capital. | 2 P | 2 P |
| IC-IND | 4 | WP4 Direct → public industry structure, capped at 3/4. Market perimeter, barriers, demand and competition. | 2 | 2 |
| IC-POS | 4 | WP4 Direct → PX03 → competitive capability, capped at 3/4 for Method A. Capability and operating outcomes. | 2 | 2 |
| IC-CYCLE | 2 | WP4 Direct → cycle exposure, capped at 1/2 for Method A. Observed exposure and survivability. | 1 | 1 |
| VAL-PRIMARY | 8 | WP5 v2.0 analyst-driven valuation. Sector model, eligible raw close, shares and normalized economics. B precedes eligible bounded A. | 2 | 4 |
| VAL-RET | 8 | WP5 v2.0 and retained v1.2 bounded-return semantics. Entitlement, normalized economics, dilution and coherent IRR bounds. | 2 | 0 |
| VAL-MOS | 4 | WP5 v2.0 independent rubric eligibility. Eligible raw close, qualified conservative value and downside. | 0 | 1 |
| RG-GOV | 4 | WP6 governance, audit, shareholder rights and dated control evidence. | 2 | 3 |
| RG-RISK | 4 | WP6 residual loss channels. Detailed → Method A → reasoned → PA fallback within approved scope. Separate emerging risk and realized exposure. | 2 | 1 |
| RG-UNC | 2 | WP6 thesis dependencies, sensitivity, cross-band uncertainty and material counterevidence. | 0 | 0 |
| CA-REINV | 2 | WP7 v1.0/v1.1, unchanged PX04/PX05 where applicable, bounded evidence and scoped REJ. Decisions, execution and attributable outcomes. | 1 P | 1 P |
| CA-DIST | 1 | WP7 parent cash and paid distributions, then eligible reasoned and PA routes. Latest eligible capital, qualified no-event review and dated carry. | 0 P | 1 P |
| CA-DIL | 1 | WP7 v1.0/v1.1, eligible proxy and scoped REJ. Actual issue terms, entitlement, proceeds and event-aligned transfer. | 1 | 1 |
| CA-PSV | 1 | WP7 comparable per-share economics. Comparable equity, earnings, cash, shares, corporate actions and cycle support. | 0 | 1 P |

WP5 keeps the three rubric eligibility decisions separate. The approved baseline bounded quantitative ceilings are 6/8, 6/8 and 3/4 respectively. WP5 v2.0 preserves facts, derivations and estimates separately, with a reasonableness challenge and one allowed revision. The prospective BANK research additions preserve detailed, eligible Method A and existing reasoned precedence. The [precedence register](../fa01-fa05-v1.0/VN30_METHODOLOGY_PRECEDENCE_AND_CONFLICT_REGISTER_v1.2.md) and its predecessors govern the exact conditions. The formal executable contracts retain their own authority and scope.

| Scope | Validation and remaining gap |
|---|---|
| BANK | ACB current and historical publication replay, TCB retained artifact, synthetic worker dispatch and rubric tests. Issuer data remain issuer scoped. Generalized BANK evidence acquisition and formal lifecycle composition need qualification. |
| INDUSTRIAL | FPT current publication replay, VNM legacy catalog comparison, synthetic worker dispatch and rubric tests. Existing validation covers the selected inputs and routes. |
| RETAIL | Registered WR01 staged worker, synthetic dispatch and incremental test. Full real-company evidence-to-publication qualification remains open. |
| REAL_ESTATE, SECURITIES, TECHNOLOGY, MATERIALS, UTILITIES, ENERGY, INSURANCE, CONGLOMERATE | Registered canonical sectors and documented sector rules. Each of the 23 rows reports `DOCUMENTED_NOT_IMPLEMENTED` for its general WR01 worker in these sectors. Existing route logic or historical ticker-specific routes carry their own scope. Each sector needs a qualified evidence contract, route tests and worker registration before activation. |

The index reports `IMPLEMENTED_NOT_FULLY_VALIDATED` for general WR01 coverage in BANK, INDUSTRIAL and RETAIL. Separate real-company and fixture tests cover subsets, including canonical assessment, proxy qualification, conservative bands, valid zero, true N/R, provisional carry, route and evidence checks, and material changes. A complete per-rubric, per-sector, per-route validation matrix with independent evidence remains open.

### BANK reuse and evidence acquisition

The canonical BANK routes and existing validators cover normalized common returns, interest and credit recognition, funding and maturity behavior, stress scenarios, incremental capital productivity, competitive capability, residual income or justified P/B where approved, prudential capital sensitivities, distribution discipline, share actions and per-share economics. ACB's company-level readback proves the selected ACB routes and retained judgments. Peer BANK data require comparable entity boundary, denominator, period, unit and source eligibility. ACB's shares, capital, model assumptions and marks remain ACB-specific. The [BANK evidence checklist](../../acb-three-rubric-evidence/2026-11-30/BANK_TARGETED_EVIDENCE_CHECKLIST.md) and [ACB approved baseline](../../acb-public-information-resolution/2026-11-30/ACB_FINAL_RESEARCH_APPROVED_BASELINE_v1.0.json) anchor treasury transfer, historical distribution and reinvestment continuity, subsidiary risk, fresh capital and materiality treatment.

The owning Skills preserve the retained-first sequence. Inventory existing JSON, extract a retained PDF if necessary, derive reproducible inputs, classify the gap and acquire only eligible missing required evidence. Keep extraction, mapping, perimeter, public availability and immaterial or optional evidence distinct. Use raw close with documented units, separately qualified share actions and dated outstanding counts. Keep classifiable missing facts distinct from zero and from an eligible historical carry. The existing WR01 executable accepts frozen retained inputs and checks analyst and reviewer submissions. Its live evidence acquisition and extraction composition remain open.

### Repository capability inventory

| Capability | Current owner and executable evidence |
|---|---|
| Constitution, risk, methodology and sector routes | AGENTS.md, Investment Policy, Risk Policy, Scoring Model, v1.3 research registry, canonical TypeScript sector rules and current score routes. Their pinned identities govern historical replay. |
| Analysis and incremental changes | `equity-s1-s5-assessment` and `vn30-incremental-scoring` document methods. WR01, `annual_reassessment.py`, category successors and existing validators implement bounded research operations. |
| Evidence acquisition and extraction | `fetch-cafef-price-history` and `fetch-vietstock-dividend-pdfs` have separate collectors. `read-pdf-json-first` defines reuse and lineage. `vn30-external-research-evidence`, `vn30-evidence-coverage-closure` and `vn30-structural-nr-remediation` document targeted discovery, coverage and structural N/R. They do not expose a uniform live stage interface. |
| Market and shares | `vn30-market-price-corporate-actions` has scoped runtime, review and exact-owner decision scripts. Market Boundary and dataset routes keep direct admission and purpose checks. |
| Data and formal production | ACB BANK has current admission, CA01, CA02 and CA03 paths. FPT has its registered Company Assessment server route. These qualified issuer routes and their exact approvals remain usable through replay. |
| Historical display, maintenance and orchestration | ACB V4 has a pinned archived reader. `vn30-scoring-publication-hygiene` uses `scoring_cleanup.py`. `audit.py` inventories references and `archive_backups.py` handles cold presentation snapshots. `vn30-rollout-orchestrator` keeps membership, scalar ticker input, one lock and WR01 checkpoint recovery. |

## B. Delegated Approval Framework

The implemented [resolver](../../../../tools/scoring/delegated_approval.py) verifies the SHA-256 and OpenSSL signature of canonical JSON against an operator-provisioned public key. The [cleanup successor](../../../../tools/maintenance/delegated_scoring_cleanup.py) is the integrated gate. It runs the existing scoring cleanup planner and publication gate, checks resolved universe and security identity, exact scope and plan, current and historical references, writes a pending receipt under the rollout lock and applies the existing verified archive and removal operation. Its isolated fixture restored the exact original bytes and rejected repeat consumption. Existing exact direct approvals continue through their original validators. Existing owner-authorized AI self-review retains its original label. Independent review remains mandatory where a gate requires it.

The envelope contains `payload`, its canonical `sha256` and a hex `signature`. The payload uses `vn30-owner-delegation-v1` and includes `id`, `ownerAuthorizationReference`, `executor`, `scope` (ticker, sector, complete universe identity, cutoff, purpose, environment), `allowedOperations`, `forbiddenOperations`, `methodologyVersions`, `acceptanceCriteriaVersion`, timezone-aware `validFrom` and `expiresAt`, `revoked`, `maximumRetries` and `materialChangePolicy`. The current criteria and methodology identifiers both use `scoring-cleanup-v1`. The only supported delegated operation is `REVERSIBLE_CLEANUP`. The material-change policy is `EXACT_SUBJECT_REVALIDATION_REQUIRED`.

An operator host must provision the owner verification key outside untrusted request inputs and supply authenticated executor identity, environment and authoritative revocation lookup. The host invokes `apply_delegated` with the existing rollout store, inventory, database, archive and expected plan hash. Owner signing covers canonical payload bytes. Keep the signing key at the trusted operator boundary. A revoked, expired or unknown-status grant blocks new consumption. A root grant can cover a later exact child subject. Each operation revalidates the plan and derives its subject from the plan, database and archive. The child receipt keeps the parent ID and hash, exact subject and scope, preceding receipt hash, validation outcomes, reviewer mode, approval time and expiry, policy result and operation ID. Applied receipts serve as historical provenance after revocation. A pending receipt requires explicit reconciliation of filesystem effects. Cleanup performs zero automatic retries.

Five focused tests passed, including real signature verification and a reversible cleanup gate on an isolated fixture. Negative cases covered missing and tampered provenance, expiry, revocation and unknown revocation state, ticker, sector, cutoff, purpose, environment, universe, operation, predecessor, acceptance checks, altered plan, methodology, expansion, duplicate consumption, reviewer mode and attempted publication, permanent cleanup, M1 and actionability. Three original Company Assessment release tests and three original cleanup tests passed, covering direct exact authority and rollback.

Delegation integrations remain open for market observations, share actions, sector dataset admission, research adoption, executable registration, CA01, CA02, formal persistence, materialization, CA03, deployment, production acceptance and lifecycle closure. The production trust anchor and revocation provider are unprovisioned. A production-ready deployment requires actual operator configuration and a qualified successor at each production write gate. Economic methodology, weights, Investment Policy, Risk Policy, new source authority, delegation expansion or renewal, irreversible deletion, M1, actionability, allocation, trading, margin, PIT, backtesting and new external deployment environments remain owner-only.

## C. Single-ticker automation

The [entry point](../../../../tools/scoring/vn30_lifecycle.py) uses the existing membership resolver and sector rules, [rubric execution index](../fa01-fa05-v1.0/VN30_RUBRIC_EXECUTION_INDEX.json), and [ticker lifecycle index](../VN30_TICKER_LIFECYCLE_INDEX.json). Replay calls the exact governed BANK or FPT publication adapter, verifies card identity and hashes, and checks SQLite integrity. The lifecycle entry point can dispatch WR01 for an explicitly authorized isolated full or incremental research run, retaining the existing queue, lock, execution ID, checkpoint, exact request and completed-result verification. Analyst and reviewer artifacts are explicit host inputs. Revoked or unsupported operational authority cannot fall through to a write path.

Run from the repository root with Python 3.14 and the repository runtime Node 22.23.2, pnpm 10.34.5, Next 16.3.4 and Prisma 7.10.0. Local replay needs the registered database and pinned runtime assets.

```sh
python3 -B -m tools.scoring.vn30_lifecycle --ticker ACB --cutoff 2026-11-30 --mode replay
python3 -B -m tools.scoring.vn30_lifecycle --ticker FPT --cutoff 2026-11-13 --mode status
python3 -B -m tools.scoring.vn30_rubric_registry
```

For an eligible unsettled scope with an existing exact registered WR01 grant, the following command reaches the existing staged worker. Set the environment variables to that grant's actual ticker, cutoff, sector and registered hash, with a dedicated temporary store. Reuse the same store and identity when submitting `--analyst` or `--reviewer`, or request `--research-result-readback` after completion. An approved incremental grant must bind the predecessor and change set. Use `--mode incremental --research-mode incremental` for that scope.

```sh
python3 -B -m tools.scoring.vn30_lifecycle \
  --ticker "$VN30_RESEARCH_TICKER" --cutoff "$VN30_RESEARCH_CUTOFF" \
  --sector "$VN30_RESEARCH_SECTOR" --mode resume --research-mode full \
  --target-stage effective_scores --research-authorization "$VN30_WR01_GRANT" \
  --store "$VN30_WR01_STORE"
```

The requested stage graph is exposed in the JSON report in serial order. Verified entry-point operations are membership, status/reconciliation against retained identity, read-only publication replay, SQLite integrity, and isolated staged research with an exact grant. Live source acquisition, normalization, observation and action admission, research adoption, dataset and consumer writes, formal Prepare, CA01, executable registration, CA02, score persistence, materialization, release qualification, CA03, publication, deployment, live verification automation, cleanup and closure remain outside end-to-end dispatch. A frozen scope returns the exact separate-reassessment dependency. Other unavailable production transitions return `NO_QUALIFIED_LIFECYCLE_MUTATION_HOST_OR_STAGE_ADAPTERS`, with reconciliation as the safe resume point.

Six isolated WR01 tests ran full, incremental, resume and bounded-revision paths. Three existing Company Assessment tests exercised actual storage, catalog, revocation and publication readback in disposable SQLite using retained FPT evidence and fixture authority. The delegated cleanup test exercised actual plan, archive, removal, duplicate rejection and restoration. These are separate executed transactions. A single integrated initialization-to-closure execution and CA01/CA02/CA03 resume verification remain open. A live analyst host with a trusted submission interface, per-stage exact approval adapters and idempotent operation-specific checkpoints are the dependencies for advancing beyond WR01.

## D. Repository hygiene

The maintained audit inventoried **12,275 files and 6,042,700,116 logical bytes** across its configured scope, including 10,249 tracked and 2,026 untracked files. It scanned 11,268 textual files, found 8,502 hash-referenced paths and reported zero read errors. Historical result payload scanning included eligible retained data files. The audit excludes VCS internals, private environment files, symlinks, dependency installations and generated cache directories from reference scans. Large data and backup payloads and binaries were inventoried by metadata. Historical Git pickaxe and the current dependency index were checked for the removed paths. A prior audit mentioned both paths only as generated inventory metadata. See the [cleanup receipt](VN30_ARTIFACT_AUDIT_CLEANUP_RECEIPT.json) for hashes, byte sizes, candidate references and recovery.

| Class | Disposition |
|---|---|
| A | Removed `test-results/.last-run.json` and `tsconfig.tsbuildinfo`. They were ignored, generated and regenerable. Recovered **419,714 logical bytes**. |
| B | Ran the existing ACB dry-run. It rejected the first hard-linked draft before producing an eligible plan. The candidate record retains 25 referenced historical paths, including ACB drafts and VNM test runners. Resolve hard-link lineage and provide the required verified readback before forming any eligible exact plan. No actionable approval hash was generated. |
| C | Retained canonical policy, private evidence, unique reports, raw API responses, PDFs, SQLite and backup, governance records, historical runtimes and all publication evidence. |

No repository files were archived or deduplicated during the campaign. Isolated verified archive rollback passed. Recover an authorized archive through the original exact plan with this existing command.

```sh
python3 -B -m tools.maintenance.scoring_cleanup --ticker ACB --rollback \
  --archive "$VN30_CLEANUP_ARCHIVE" --approval "$VN30_CLEANUP_PLAN_HASH"
```

Both Company Assessments replayed after cleanup, the staged HTTP checks passed again, all 25 FPT pins still matched and the SQLite bytes matched before and after cleanup.

## E. Production preservation

| Record | Verified result |
|---|---|
| ACB current | BANK, cutoff 2026-11-30, CLOSED, 40/100, 23/23 Effective Scores, 19 confirmed-current and four provisional. ID `acb-company-2026-11-30-cd27478be33df642`. Scorecard SHA-256 `a817615b361b2e4143a013f8600383f0ad4243441015a8781f2ed36256e6b996`. CA-DIST remains provisional 0/1 with Direct Current N/R. |
| ACB V4 | `acb-official-limited-v4-20261030-60771d30b8aa` returned through the archived runtime and the verified V4 website view. 18 points over 58 rated weight, 14/23 rated. Original catalog hash matched. |
| FPT | Cutoff 2026-11-13, CLOSED, 47/100, 23/23 Effective Scores, 16 confirmed-current and seven provisional. All 25 frozen SHA-256 pins matched. |
| VNM | Legacy read-only SQLite catalog record matched the retained 43-point receipt and hash. |
| TCB | Retained limited result verified at 47/93 rated weight, 20/23 rated and three genuine N/R, with null full score. |
| SQLite | `PRAGMA integrity_check` returned `ok`. All four catalog row hashes matched. File SHA-256 `508ce3def4c161e2c6148d4639fb164620bfbaa883f786c99dd27276b0dae6a7` before and after cleanup. |

Readback used the receipt-qualified local Next build on loopback port 3017, with HTTP 200 for both Company Assessment APIs, both pages and the historical ACB V4 view. ACB and FPT remain M1 PENDING, actionability BLOCKED and ranking INELIGIBLE. This campaign made no new production score, publication or SQLite write. The [validation receipt](VN30_SYSTEM_VALIDATION_RECEIPT.json) records current readback hashes, the frozen FPT set and test counts.

Root `pnpm typecheck` and `pnpm build` both failed on TS2345 at `app/server/acb-bank-admission.ts:73:40` and TS2322 at `97:14`. The production build compiled successfully before failing type validation. The adapter and root build inputs are used by pinned historical releases. A reproducible active-build successor with a typed timestamp adapter and separate archived executable replay is required. The qualified local build proves readback in its recorded environment.

Test results by run are 187 passing out of 190 baseline Python tests, with two failures and one import error. These involve the V8 controller hash, the historical FH Skill text assertion and the missing `scripts.lib.vietstock_source_policy` import. The focused TypeScript run passed 144 of 145 tests. The single ACB V4 fixture failed under the default browser-like test environment because it needed a file URL and passed when rerun in the Node environment. Five new delegation tests, four new registry and lifecycle command tests, three cleanup tests, three isolated Company Assessment tests, six staged research worker tests and 18 existing rollout controller tests passed. The counts are per run and include overlapping baseline cases.

## F. Final readiness

| Objective | Disposition |
|---|---|
| A. Rubric consolidation | **PASS_WITH_LIMITATIONS.** All 23 identities, weights and contract references resolve. Live evidence composition and complete economic route qualification for every sector remain open. |
| B. Delegated approvals | **BLOCKED_WITH_EXACT_DEPENDENCIES.** Signed cleanup gate and isolated security tests passed. Production requires operator trust provisioning and delegation-aware successors at the remaining exact approval gates. |
| C. Single-ticker automation | **BLOCKED_WITH_EXACT_DEPENDENCIES.** Status, governed replay and authorized staged WR01 are executable. The live analyst host, production adapters, persistent lifecycle stage receipts and an integrated isolated run through closure remain required. |
| D. Repository hygiene | **PASS_WITH_LIMITATIONS.** Repository audit and safe scratch removal completed. Historical hard-link lineage and a qualified readback must be resolved before an eligible Class B cleanup plan can be formed. |
| Release preservation | **PASS_WITH_LIMITATIONS.** Protected readbacks, frozen hashes and SQLite passed. The standard checkout typecheck and build remain blocked by the frozen adapter errors. |

Overall disposition **BLOCKED_WITH_EXACT_DEPENDENCIES**. The production rollout requires a reproducible successor build, operator-managed delegation trust, the remaining stage adapters and a passing isolated lifecycle from initialization through closure.

## G. Final autonomous production automation closure

2026-12-02 · Starting revision `d7bb42b8` · **BLOCKED_WITH_EXACT_DEPENDENCIES**

The follow-up reused the original rubric registry, cleanup receipt and production indexes. The active project built and served all protected publications. New owner commands manage signed reversible-cleanup grants, and the existing lifecycle CLI can verify actual API and website responses. Production write gates still need delegation-aware successors, and the integrated isolated lifecycle has yet to reach closure.

### B01. Active build and historical replay

**PASS for the versioned active project.** The historical checkout independently reproduced `TS2345` at `app/server/acb-bank-admission.ts:73:40` and `TS2322` at `97:14`. The original adapter passes plain strings to `Clock.now()` and valuation time arguments requiring branded `Instant` values. The active publication composition binds the existing generated `acb-bank-active-adapter.ts` to `app/server/acb-bank-admission-v2.ts`. The active compiler file list contains both successor files and the v2 admission integration test. The legacy adapter and its historical fixture stay in their historical runtime. Its verified website view calls the archived reader. FPT and ACB current publication readers resolve the original checkout and its existing pins.

The [active build command](../../../../tools/build/active-company-v3/build.py) uses the previously qualified staging composition, verifies ACB V4 override and runtime pins, and runs unmodified `pnpm typecheck` and `pnpm build` in a fresh project. No historical approval hash was changed. Use installed Node 22.23.2, pnpm 10.34.5 and Python 3.14. The historical runtime argument is an already provisioned archive. This build is qualified for the observed local environment and needs that archive for V4 replay.

```sh
VN30_ACTIVE_PROJECT="$(mktemp -d /tmp/vn30-active-v3.XXXXXXXX)"
python3 -B tools/build/active-company-v3/build.py \
  --project "$VN30_ACTIVE_PROJECT" \
  --historical-runtime /private/tmp/acb-v4-release.C7l9FMpB/runtime
pnpm --dir "$VN30_ACTIVE_PROJECT" start --port 3018
```

Active Prisma generation, active typecheck and active standard production build each completed successfully in `/private/tmp/vn30-active-v3.0PTeKXPD`. The historical checkout command `pnpm exec tsc --noEmit --incremental false` exited 2 on the retained diagnostics. The staged build emitted Turbopack file-tracing warnings and exited 0.

### B02. Operator trust and gate coverage

The [operator CLI](../../../../tools/scoring/vn30_delegation_operator.py) uses the existing signed delegation format and verifies issuance against a provisioned `owner-public.pem`. Revocation is a separate signed record scoped to the exact parent ID and hash. Issued IDs are immutable, and inspection reports validity and operation decisions. The [registered cleanup integration](../../../../tools/maintenance/delegated_scoring_cleanup.py) holds the operator lock across loading the grant, rechecking revocation and consuming the write. The existing exact owner validators continue on their original routes.

The owner must provision the trust directory using an account that controls its contents, install their existing public key as `owner-public.pem`, and run issue and revoke with their corresponding private key. Make the public key, signed records and shared lock available to the trusted host with appropriate local filesystem permissions. Keep the private key and trust directory write access under the operator's control. The host must use the provisioned directory and authenticated executor identity from its configuration. A caller-selected directory or self-signed key provides no production trust. The tests used disposable keys. No live owner key or grant was provisioned.

The unsigned JSON input uses the contract in section B. Set one ticker, cutoff and exact resolved universe pin, plus the actual executor, sector, purpose and local environment. Set `allowedOperations` to `["REVERSIBLE_CLEANUP"]`, and the acceptance and permitted methodology version to `scoring-cleanup-v1`. The gate derives the exact subject when it plans the cleanup. These commands are supported for that operation.

```sh
python3 -B -m tools.scoring.vn30_delegation_operator --store "$VN30_OPERATOR_STORE" \
  issue --payload "$VN30_UNSIGNED_OWNER_GRANT" --key "$VN30_OWNER_KEY"
python3 -B -m tools.scoring.vn30_delegation_operator --store "$VN30_OPERATOR_STORE" \
  inspect --id "$VN30_GRANT_ID"
python3 -B -m tools.scoring.vn30_delegation_operator --store "$VN30_OPERATOR_STORE" \
  verify --id "$VN30_GRANT_ID" --operation REVERSIBLE_CLEANUP
python3 -B -m tools.scoring.vn30_delegation_operator --store "$VN30_OPERATOR_STORE" list
python3 -B -m tools.scoring.vn30_delegation_operator --store "$VN30_OPERATOR_STORE" \
  revoke --id "$VN30_GRANT_ID" --key "$VN30_OWNER_KEY" --reason "$VN30_REVOCATION_REASON"
```

| Gate | Existing service and delegation disposition |
|---|---|
| Source observations | Market Boundary and `app/server/acb-f1-runtime.ts` check retained market authorities. Shared resolver integration remains open. |
| Share actions | `vn30-market-price-corporate-actions/scripts/owner-decision.ts` consumes exact owner decisions. Delegation remains open. |
| Dataset admission | `app/server/acb-bank-admission-v2.ts` and `company-bank-incremental.ts` bind BANK market, source and dataset identities. Delegation remains open. |
| Research baseline | WR01 checks exact registered grants and staged review. General delegated research adoption remains open. |
| Formal Prepare and CA01 | `vn30_company_assessment_prepare.py` and registered issuer bindings check exact inputs, review and approval. Delegation remains open. |
| Executable registration, CA02, persistence and materialization | Existing `acb_bank_company_release.py` and `vn30_company_assessment_release.py` preserve exact executable approval and card lineage. Delegation remains open. |
| CA03 and publication | Existing `bank_company_publication.py` and `vn30_company_assessment_release.py` validate exact release subjects and publication authority. Delegation remains open. |
| Deployment, production acceptance and closure | Existing qualified releases and owner closure receipts remain the authority. Reusable protected write adapters and delegated acceptance remain open. |
| Reversible cleanup | Shared resolver and operator-managed signed store integrated with the actual planner and archive operation. Isolated gate validation passed. Live use requires owner provisioning and a separately eligible plan. |

Trading, allocation, margin, M1, investment actionability, historical PIT, backtesting, destructive cleanup and authority expansion remain outside the supported delegated scope. Tests covered unknown or denied operations, signature and payload integrity, scope, expiry, revocation after validation, and existing direct approvals.

### B03 and B04. Actual adapters, integrated execution and resume

| Stages | Current qualification, inputs, authority, receipt and retry |
|---|---|
| Initialize, membership, security and sector | **QUALIFIED_ACTUAL_ADAPTER** for retained replay via the pinned universe, ticker, cutoff and registered publication identity. Replay is read-only and repeatable. |
| Inventory, targeted acquisition, extraction, normalization, market and corporate actions | **IMPLEMENTED_NOT_QUALIFIED** as a common lifecycle adapter. Existing collectors and admission services have distinct input and source authority contracts. A common checkpointed stage that consumes their exact receipts is still required. |
| WP1–WP7, Effective Scores, bounded improvement, preparation and challenge | **EXTERNAL_HOST_REQUIRED.** WR01 validates a frozen packet and structured analyst/reviewer submissions via the existing registered research grant, queue lock, immutable checkpoints and bounded revision. The current CLI can resume that staged workflow. An installed trusted analyst host must produce actual proposals and challenges before an autonomous allocation of these tasks can be qualified. |
| Research adoption, source and dataset admission, consumer registration, formal Prepare, CA01 | **IMPLEMENTED_NOT_QUALIFIED** across arbitrary ticker lifecycles. Existing ACB and FPT artifacts demonstrate exact issuer-scoped inputs and receipts. Generic equivalent bindings and transaction reconciliation need integration. |
| Executable registration, CA02, official scoring, formal persistence, production materialization | **IMPLEMENTED_NOT_QUALIFIED** for common autonomous dispatch. Existing exact-owner paths and disposable FPT release fixtures passed repeatability and mutation guards within their tested scope. |
| Active build qualification | **QUALIFIED_ACTUAL_ADAPTER** for the existing supported local build composition and pinned historical runtime. Fresh project input and exit status determine qualification. |
| CA03, publication and local deployment | **IMPLEMENTED_NOT_QUALIFIED** for common autonomous dispatch. Existing qualified issuer gates accept exact subjects. A reusable authorized deployment and publication adapter with rollback and persisted operation identity remains required. |
| API, website, historical publication and SQLite checks | **QUALIFIED_ACTUAL_ADAPTER** for retained ACB/FPT replay against an already-running loopback deployment. The API is compared with the complete governed readback. The website is checked for ticker, score and cutoff. ACB V4 checks the exact historical scorecard link. SQLite integrity and FPT frozen-artifact hashes are checked in the same invocation. |
| Reversible cleanup, closure and consolidated reporting | Cleanup is **FIXTURE_ONLY** for the newly composed operator path until the live trust boundary and eligible plan exist. Closure remains a **MANDATORY_OWNER_GATE** on the existing route. The CLI emits one JSON report for replay or staged research. |

The existing runner exposes the graph and remains single-ticker. For current ACB and FPT, use the actual verified replay command or status. A connection failure reports `api_verify` as the safe resume point. Restore access to the already authorized local deployment and reissue the read-only replay. For isolated WR01, use the section C resume command with the same store and exact grant. The full production mutation invocation is blocked at reconciliation until the protected stage adapters are registered. Interrupted production write recovery at CA01, CA02, CA03, publication and deployment remains unqualified.

```sh
python3 -B -m tools.scoring.vn30_lifecycle --ticker ACB --cutoff 2026-11-30 \
  --mode replay --verify-port 3018
python3 -B -m tools.scoring.vn30_lifecycle --ticker FPT --cutoff 2026-11-13 \
  --mode replay --verify-port 3018
python3 -B -m tools.scoring.vn30_lifecycle --ticker ACB --cutoff 2026-11-30 --mode status
```

The isolated tests exercised real WR01 full and incremental fixtures, queue resume and duplicate protection, signed grant management, existing exact-owner Company Assessment persistence and catalog operations in disposable SQLite, and reversible archive cleanup. The actual local deployment verified readback of the already published ACB and FPT records. These executions produced **no integrated initialization-through-closure receipt**. Dataset admission, CA01 through CA03 and publication still need a cohesive isolated run whose replay, rollback and interruption behavior is exercised through one runner.

### Preservation, cleanup and test record

- The active server returned HTTP 200 for both ACB and FPT APIs and websites and the archived ACB V4 website. Lifecycle replay exited 0 for both issuers. A closed loopback port failed with `HTTP_READBACK_UNAVAILABLE` and `api_verify` as the safe resume point. ACB retained 40/100, 23 Effective Scores and four provisional results. FPT retained 47/100 and all 25 frozen pins. Direct archived V4 readback returned `acb-official-limited-v4-20261030-60771d30b8aa`, 18 points and 14 rated rubrics.
- SQLite `PRAGMA integrity_check` returned `ok` with file SHA-256 `508ce3def4c161e2c6148d4639fb164620bfbaa883f786c99dd27276b0dae6a7`, matching the prior consolidation receipt. No new live assessment, publication or issuer record write was performed.
- The targeted `scoring_cleanup --ticker ACB --inventory …/SCORING_CLEANUP_INVENTORY.json` dry-run exited 2 on `UNSAFE_FILE`. The first retained draft still has two hard links. The previous 25 referenced candidates remain protected. There was no eligible additional plan. Additional removals, recovered bytes and archived bytes were each zero. The isolated cleanup rollback passed.
- `python3 -B -m tools.scoring.vn30_rubric_registry` exited 0, confirming 23 canonical rubrics, 100 points and the existing sector registry. The targeted `python3 -B -m unittest discover -s tests/unit -p <pattern>` runs passed 43 tests across `test_delegated_approval.py` (5), `test_vn30_delegation_operator.py` (4), `test_vn30_lifecycle_consolidation.py` (4), `test_single_ticker_rollout.py` (18), `test_vn30_research_worker.py` (6), `test_scoring_cleanup.py` (3) and `test_vn30_company_assessment_release.py` (3). All seven runs exited 0. `pnpm exec vitest run --environment node tests/integration/acb-bank-admission-v2.test.ts tests/integration/acb-r1-rubric-replay.test.ts` exited 0 with 9/9 tests. Unqualified integrated stages receive no passing test credit.

### Final acceptance recommendation

Keep the system at **BLOCKED_WITH_EXACT_DEPENDENCIES**.

| Dependency | Root cause and remediation attempted | Remaining operation, operator action and safe resume point |
|---|---|---|
| B02. Trusted production delegation | Existing write gates verify their original exact issuer approvals. Implemented signed issue, inspect, verify, list and revoke, with resolver integration at reversible cleanup. | Install owner-controlled trust and the authenticated executor boundary, then integrate and qualify each protected gate. Owner intervention is required for live trust provisioning and actual signing. Resume at `delegation`. |
| B03. Qualified production orchestration | Existing services have purpose- and issuer-specific entry points, and WP1–WP7 require genuine analyst judgment. Reused WR01 for staged research and added actual publication verification to the common CLI. | Supply a supported analyst host and compose evidence, admission, review and publication adapters with exact receipts and recovery contracts. Operator intervention is needed for analyst-host configuration and any authority the corresponding gate requires. Resume at `reconcile`, or at the existing WR01 dispatch with an authorized staged scope. |
| B04. Isolated lifecycle closure | Real isolated component tests cover different transaction boundaries. The full runner cannot yet cross those boundaries under a single authority and checkpoint chain. | Run the disposable initialization-through-closure campaign after B02 and B03, including stage interruptions and publication rollback. No new live issuer approval is needed for fixture validation. Resume with an isolated campaign at `initialize`. |
