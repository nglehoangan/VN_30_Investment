# VN30 capability integration and validation

**Partial implementation · 2026-12-27 · System Maintenance**

The goal controller now runs source work independently of grant resolution. It can prepare candidate evidence while a native operation waits. It cannot certify comprehensive route exhaustion or initiate a new assessment from candidate evidence alone. No live collection, new score, database operation, approval, publication, or investment decision was part of this maintenance run.

## Verified causes and corrections

| Finding | Evidence and change |
|---|---|
| Existing but disconnected | In `tools/scoring/vn30_goal.py`, the old acquire, market and corporate_actions operations lacked callbacks. The scheduler only visited target ancestors. New prospective goals schedule retained reconciliation, financial normalization and separate market and event checks. Frozen and MBB resume paths retain their prior restrictions. |
| Incorrect execution | Reconcile previously returned only an inventory digest. It now joins disclosure URLs, observed PDF hashes, note pointers and supplements. Refresh receipts with the same result used to share one filename even across operations. Their names now bind both inputs and results. |
| Incorrect exhaustion check | Campaign V2 accepted a nonempty routes object containing only nulls with an empty reviewer route map. The validator now checks retained input and source bindings, native status, missing applicable proxies, unevaluated routes, route-specific gaps and reviewer references. Growth and industry null proxies are excluded only outside their defined rubrics. This guard does not prove that every external service was tried. |
| Unavailable implementation | The retired direct PDF reader, supplement builder and rebuild verifier have no qualified replacement identified. The maintenance downloader imports the absent `scripts/lib/vietstock_source_policy.py`. The TypeScript document collector is separate. |
| Invocation unknown | No receipt at a standard location cannot establish that a historical operator skipped a service. The observations below distinguish failed requests and unobserved calls. |
| Economics or authority | A failed event register cannot establish no issuance. A public document cannot substitute for the June consolidated capital admission, independently reviewed analyst input or an exact grant. |

## Capability inventory and qualification

Paths under `src/infrastructure/fundamentals/` below refer to the existing production tree. Acquisition and normalization outputs in this report remain research candidates.

| Source or stage | Existing path and operating scope | Goal integration |
|---|---|---|
| Financial API | `cafef-transport.ts`, `cafef.ts`, `cafef-refresh.ts`, `cafef-display.ts`. CDKT v2, Detail, Summary and LCTT v1. NAM and QUY active, LUYKE replay only. `api/tcbs.mjs` and `api/tcbs-api-catalog.json` provide account and securities references, without accounting admission. | `vn30_goal_financial.ts` validates retained `data/manual-extracted-api/requests.json` captures and hashes, calls `structured-normalization.ts`, retains diagnostics and candidate facts. Fresh financial endpoint paging and authenticated TCBS collection are outside this adapter. |
| PDF | `issuer-documents.ts`, `vietstock-collection-policy.ts`, `docs/fundamental-data-engine/issuer-{sources,document-routes}.json`, `tools/maintenance/documents.py`, `skills/read-pdf-json-first/SKILL.md`, rollout `capture_vietstock_publication_receipts.py` | Joins retained references. Verify publication separately. A matching note hash does not verify original availability, OCR, scope, units or revision. No automatic fresh OCR. |
| Canonical mapping | `canonical-registry.ts`, `derivation-crosswalk.ts`, `hybrid-input.ts`, `reviewed-statement.ts`, `src/application/fundamentals/{normalize,derive,document-qualification,accept-runtime-dataset}.ts`, `tools/scoring/vn30_issuer_preparation.py` | The goal reads statements, notes, provider and combined JSON and BANK mapping requirements. Reviewed cell bindings and formal consumption remain separate. |
| Market | `skills/fetch-cafef-price-history/scripts/fetch.py` | Checks the cutoff GiaDongCua pointer, request and response hash. An authorized window permits isolated collection for a missing cutoff. A cutoff match does not establish history coverage. |
| Events | `skills/fetch-vietstock-dividend-pdfs/scripts/fetch.py`, `skills/vn30-market-price-corporate-actions/scripts/{review.ts,share_count_carry_forward.py}` | Reuses matching calendar manifests, invokes dividend and treasury transfer type 5 collectors independently with a dated window. Neither route alone proves no effective action. S4 review and no-change evidence remain required. |
| Native and historical | `tools/scoring/vn30_{rubric_registry,research_worker,wr01_native,campaign_review,sg01_release}.py`, `vn30_wr01_native.mjs`, `annual_reassessment.py`, `skills/vn30-rollout-orchestrator/scripts/incremental.py`, `src/application/incremental-scoring-service.ts`, `src/domain/current-scoring/{research-effective-score,rg-risk-effective-score,bank-annual-risk-retention-v1-1}.ts` | Existing native dispatch and FR01–FR12 own precedence, independent review and carry. Require same issuer, methodology, comparable scope, prior accepted evidence, applicable expiry and no invalidating event. No automatic historical reuse based on a missing input. |
| Orchestration | Rollout `control.py`, `runtime.py`, `handoff.py`, `tools/scoring/vn30_{lifecycle,goal,goal_sources,standing_research,uto}.py` | Single-ticker goal under one lease. The planning queue does not launch workers. The skill, default prompt and Codex handoff now request evidence, results and unused-route reasons. |

## All 23 rubric routes

This table is a readout of the existing assessment matrix and SG01 catalog. The runtime projection in `vn30_goal_sources.requirements` includes implementation references, compatible sectors, authority restrictions, effective dates, fallback and historical rules for each row. It grants no method transition. Use the scoped release and matching methodology pins at execution. The isolated unified plan catalog cannot activate prospective execution.

For all rows, BANK, INDUSTRIAL and RETAIL have WR01 worker registration with incomplete validation. REAL_ESTATE, TECHNOLOGY, MATERIALS, UTILITIES, ENERGY, SECURITIES, INSURANCE and CONGLOMERATE have documented routes without that generic registration. Separate issuer adapters retain their exact scope. Goal statement preparation is BANK-specific. The sector-adjusted contracts in `docs/03 SCORING/SECTOR_NORMALIZATION.md` and `PUBLIC_DATA_PROXY_SPECIFICATION_23_RUBRICS.md` govern over generic field labels, particularly financial-sector returns and liquidity.

| Rubric | Matrix inputs | Catalog order | Bounded alternative |
|---|---|---|---|
| BQ-EQ | Comparable EBIT, operating capital and period | WP1 A direct → B sector-equivalent → C conservative range → D combined | Eligible sector equivalent / conservative equivalent |
| BQ-MOAT | Segment, customer and competition disclosure | WP1 moat evidence sufficiency | Qualified bounded public moat evidence |
| BQ-CASH | CFO, earnings, CAPEX and scope | WP1 cash sufficiency | Approved comparable cash assessment |
| BQ-RES | Segments, customers and historic shocks | WP1 resilience sufficiency | Approved public resilience assessment |
| FH-BS | Sector balance sheet, capital and obligations | WP2 v1.0 balance sheet | Sector-adjusted balance sheet |
| FH-LIQ | Debt timing, cash and resources | WP2 v1.2 B → WP2 v1.2 A | v1.2 public-data liquidity risk, max 3 |
| FH-STRESS | Earnings, obligations, capital and sector | WP2 v1.2 B → WP2 v1.2 A | v1.2 public-data stress risk, max 4 |
| GQ-HIST | Comparable earnings/share pairs | WP3 B → WP3 A | Historical growth profile max 4 |
| GQ-FWD | Current financial basis and horizon | WP3 B → WP3 A | Forward growth profile max 4 |
| GQ-INC | Aligned deployed capital and earnings | WP3 B → PX02 → WP3 A | Capital productivity profile max 3 |
| IC-IND | Market perimeter and industry structure | WP4 B → WP4 A | Public Industry Structure max 3 |
| IC-POS | Issuer capability and actual operations | WP4 B → PX03 → WP4 A | Competitive Capability max 3 |
| IC-CYCLE | Operating exposure and cycle history | WP4 B → WP4 A | Cycle Exposure max 1 |
| VAL-PRIMARY | Eligible price, shares and financials | WP5 v2.0 B → WP5 v2.0 A | WP5 v2.0 analyst valuation subject to its direct/bounded prerequisites |
| VAL-RET | Raw price, entitlement and economics | WP5 v2.0 B → WP5 v2.0 A → authorized bounded v1.2 consumer within v2.0 | WP5 v2.0 qualified shareholder IRR incl. v1.2 bound lineage |
| VAL-MOS | Eligible price and qualified value | WP5 v2.0 B → WP5 v2.0 A | WP5 v2.0 conservative intrinsic value interval |
| RG-GOV | Governance, audit and material rights | WP6 v1.0 B → WP6 v1.0 A | WP6 approved public research governance assessment |
| RG-UNC | Material thesis dependencies | WP6 v1.0 B → WP6 v1.0 A | WP6 distinct uncertainty review |
| RG-RISK | Actual risk exposures and sector | WP6 v1.0 B → WP6 v1.0 A → Reasoned Residual Risk v1.0 → Public Information v1.0 | WP6 approved research residual risk assessment |
| CA-REINV | Decisions, deployment and observed execution/outcomes | applicable WP7 B → PX04 → applicable WP7 A → scoped REJ v1.0 | REJ portfolio-level band 1; preserve distinct maximum prerequisite |
| CA-DIL | Actual issue scope, terms, shares and entitlements | applicable WP7 B → PX05 → applicable WP7 A → scoped REJ v1.0 | REJ economic compensation proportionality |
| CA-PSV | Comparable equity, earnings, cash and shares | applicable WP7 B → applicable WP7 A | WP7 matched shareholder economics |
| CA-DIST | Parent cash and paid distributions | applicable WP7 B → applicable WP7 A → Reasoned Distribution v1.0 → Public Information v1.0 | WP7 bounded parent funding and distribution |

For BQ, FH and GQ start with statements, notes and sector normalization. GQ per-share comparisons add action history. IC and RG require external market, governance and risk evidence in addition to retained financials. VAL requires S4 raw close, entitlement, financial anchors and any applicable WP5 host and issuer authorization. CA requires parent and consolidated disclosure, corporate actions and actual deployment or distribution evidence. Proxies and REJ require the specific registered route and attributable analysis. Exact alternate bands and points come from the native receipt. The WR01 grant must match ticker, cutoff, universe, sector, methodology, mode, freeze and named roles. Campaign V2 also binds the executable and independent signed review. Formal admission, consumer registration, scoring and publication have separate gates.

## Regression evidence

Read-only observations used the 2026-11-30 cutoff and `vn30-20260803-lifecycle-20261130`. Counts include repeated disclosure variants. They are neither unique admitted data points nor evidence of historical knowledge.

| Case | Normalized candidate facts | Discovery entries linked to notes | Trace and disposition |
|---|---:|---:|---|
| ACB | 380 | 12/12 | `outputs/vn30-rollout/acceptance/full-integration-acb-v1/INTEGRATION_REPLAY_CHECKPOINT.json` records 23 isolated invocations. The 2026-10-01 calendar manifest failed to parse. No cutoff quote in the standard file. The separate treasury receipt has limited category coverage. |
| TCB | 370 | 11/11 | `outputs/vn30-rollout/acceptance/tcb-2026-11-30/c1-nr-root-cause-audit/TCB_C1_BANK_CAPABILITY_GAP_MATRIX.md` records reusable accounting bridges and unresolved comparability. Four catalog documents and a cutoff quote were found. No standard calendar manifest was observed. |
| MBB | 380 | 16/18 | [Blocker audit](MBB_BLOCKER_PREVENTION_AUDIT.md) and retained S4 workpapers distinguish reviewed retrospective results from formal June 30 consolidated CAR or qualifying CET1. Reused the Aug 1–Nov 30 calendar and raw close without network. Replaying MBB_S4_SHARE_REVIEW_INPUTS.json returned UNRESOLVED_SHARE_COUNT_EVENT_OR_EFFECTIVE_DATE. |
| VCB | 240 | 22/22 | Two Sep 30–Nov 30 calendar requests failed at DNS and empty response. A separately retained approval PDF does not establish execution. The isolated five-final selection used reasoned distribution. CA-DIL still needs event effectiveness and terms, CA-PSV a comparable revision and action bridge, CA-REINV cohort-linked deployment economics. Four annual API captures failed the existing schema, including null provider type. Preserve those errors. |

49 Python tests passed across goal sources, scheduler, campaign review, native WR01, annual reassessment, WR01 campaign, lifecycle consolidation, treasury, benchmark and SG01 release. Tests included 23 × 11 registry projections, retained packet normalization, tamper rejection, checkpoint reuse, independent callback continuation, historical expiry, fallback precedence and authorization failure. Collector failure and retry tests used isolated doubles. They make no economic claim. No live endpoint success was tested.

An isolated VCB acquire run and resume each reported 23 rows, PROVIDER_NORMALIZATION_INCOMPLETE and SOURCE_COLLECTION_INCOMPLETE. Resume reused three receipts. The financial bridge and its imports returned zero diagnostics in a focused TypeScript check.

The separate Node Vitest run passed 118 tests in seven files covering CafeF parsing and raw close, issuer discovery, capital allocation, reasoned risk and distribution, and retained risk replay. The default jsdom setup failed during dependency reads. A temporary Node configuration limited discovery to tests/unit and used the repository's 20-second timeout. These results do not certify the browser environment or full-project typecheck.

## Using the results

The goal response includes `capabilityReview.sources` with operation result digests and `capabilityReview.rubrics` with available native input and output hashes, routes, evidence references and the immediate dependency. A missing local receipt is explicitly unknown. Inspect the bound research result for completed assessments. The default skill prompt and generated handoff require unused-route explanations. Enforcement in every worker is still open.

## Open dependencies and decisions

[System Maintenance](SYSTEM_MAINTENANCE_BACKLOG.json) tracks VN30-GOAL-SOURCE-COVERAGE. The host continuity deferral remains separate. The next integration work is to bind field-specific missing periods to existing collectors, validate fresh receipts and mappings, support the remaining sector adapters and enforce per-route proof across each authorized worker. The four annual VCB schema errors cannot be fixed by assigning a provider type. Fresh PDF extraction needs a qualified reader. Independent identities, native pins, full historical applicability review and approved freeze successors remain scope-specific. No complete new Owner decision subject emerged from this maintenance run.
