# WP5 HNV — final parameter policy and integration closure

**WS1 — Candidate implemented and tested; MBB remains OPEN.**  
**WS2 — Continuous isolated integration validated through publication and actual API readback.**  
The historical registry and production Company host were not activated. In the rehearsal the existing native, WR01, FR verification, Prepare, SQLite materialization and publication functions and application API ran continuously through an explicitly isolated host. The candidate FR qualification adapter and disposable registry are not installed in the live host.

## WS1 — Historical Relative Valuation and scope

The executable prototype is historical_parameter_policy.py. The [sole revised Owner amendment](OWNER_AMENDMENT_CANDIDATE.md) specifies the exact five-year window, first completed eligible quote within seven calendar days after disclosure, minimum three scoped annual observations or three comparable peer banks, P/B then normalized P/E within a pool, median selection, inadmissible-event handling and downside support. Existing eligible B and A precede this fallback. Do not use naked reported historical P/E as normalized P/E, mix share bases, or convert a relative P/B into justified P/B.

Before price/band selection the candidate picks the first scoped normalization, uses flat starting earnings, applies median of at least three matched annual payout observations (or a separately supported alternative), binds required retention against a funded/accounting and prudential bridge and stops zero dilution where a material shortfall remains. It uses current entry P/B for the no-rerating comparison, requires separately supported contraction for the conservative exit, counts recoveries/provisions within the same impairment cohort once and stops refinement for poor asymmetry only within a proved one-sided supported scope. No random forecast assumptions or conjunctive low-band selection.

| Requirement | Before | Revised candidate behavior |
|---|---|---|
| Historical valuation fallback | EPV/RI bounded workpapers; no reproducible relative reference | Source-aligned own history then screened peers; economic cross-check; historical P/B separately identified. |
| Normalized earnings | Retained central/adverse estimates | Select scope and priority before price; prevent reported-to-normalized and standalone-to-group substitution. |
| Growth and retention | Flat growth benchmark and standalone payout sensitivity | Flat initial assumption, qualified attributable payout median, capital maintenance floor and funded loan cap; missing critical scope remains a named gap. |
| Funding and dilution | Historical CAR stress, hypothetical losses and issuance | Scoped capital floor and RWA, configured net liquidity capacity, constrained growth, matched financing price and shares, no unsupported zero issuance. |
| Relative multiple | Selected contraction not substantiated | Qualified median reference with separate supported contraction. No rerating remains a comparison. |
| Impairment | No independently qualified residual impairment | Separate same-cohort booked, recurring, recovery and residual loss; supported adverse-only dominance can justify poor asymmetry without precise further loss. |
| Scenario selection and thresholds | Trial PRIMARY/MOS gates and RET lower-point default | Choose a reference first; keep alternate bands as sensitivity. Avoid cumulative penalization for the same fact. Permit intermediate RET 1/3/5 only with independently stronger support and selected plus qualified lower returns at 4%/10%/13.5%; retain native A ceiling, risk/no-rerating protections and current band labels. PRIMARY/MOS trial thresholds remain subject to precise approval and calibration. |

### Real MBB evidence and result

Historical price captures and issuer accounting figures already existed; no new market data was required to expose the actual matching gaps. TCBS 9 November report physical p8, using 6 November close, gives issuer P/B 1.2×, five-year issuer averages **1.4× P/B and 6.6× P/E**, and peer median **7.3× P/E** on broker trailing reported economics. The cover data describes ten peers and a peer median ROE of **18.9%**, but does not supply all issuer/peer-specific comparability operands for the proposed screens. This is reference-grade context. The 1.4× P/B implies **21,832 VND** on November common BVPS. The 6.6× and 7.3× P/E references imply **16,841** and **18,628 VND** on the retained conditional central EPS; these hybrid pairs are diagnostics and already disagree around entry VND 18,300.

| Disclosure-aligned snapshot | P/B | Reported P/E | Conditional normalized P/E | Treatment |
|---|---:|---:|---:|---|
| FY22, 17 March 2023 | 1.042× | 4.525× | — | Raw close retained. Scope/entitlement at the snapshot not fully qualified under the candidate route. |
| FY23, 22 March 2024 | 1.408× | 6.317× | — | Same entitlement limitation and absent normalized-series support. |
| FY24, 31 March 2025 | 1.311× | 6.498× | — | Uses conditional post-stock distribution share basis; verified economic interval bridge absent. |
| FY25, 10 March 2026 | 1.571× | 7.986× | 8.324× reference only | Retained eligible P/B snapshot. Conditional adjusted FY25 earnings do not establish a qualified normalized historical series. |

**One eligible P/B observation, zero qualified normalized P/E observations and no risk-matched peer set.** VAL-PRIMARY remains OPEN on HNV_NO_QUALIFIED_RELATIVE_VALUATION_REFERENCE in addition to the retained distributability dependency. VAL-RET stays OPEN because a supported historical exit/funding/retention/dilution combination is not established; 5.19% vs 8.61% remains a useful contrast, not a selected band. VAL-MOS stays OPEN because the no-opening-loss comparator has not established a supported one-sided economic bound and selected impairment/funding effects. No MBB scoring stage was rerun unchanged. No new MBB band was proposed.

The controlled normalized P/E route calculated 12× EPS and VND 120, and the native normalized-earnings Method A bridge accepted **6/8** with an explicitly supported synthetic basis. The distinct historical P/B label returned SECTOR_OR_MODEL_SCOPE_UNQUALIFIED, the expected protection for an unregistered method. Real issuer replays through their own historical contracts preserved FPT 4/0/1 (annual 2/0/0), TCB 4/0/0, ACB 2/2/0, VNM 2/0/1. MBB is the only real case used for the unapproved new comparison and had zero new ratings.

## WS2 — Continuous isolated lineage

| Stage | Actual fixture operation |
|---|---|
| Native WP5 | Existing native command on a fresh TST-labelled, controlled fixture returned PRIMARY 4, RET 0, MOS 0. Twenty other numeric rows were seeded from retained proposals solely to complete the synthetic 23-row fixture; original proposals and their evidence were preserved. |
| Review and acceptance | Canonical signed WR01 review via actual verifier and disposable OpenSSL key. Actual research consolidation accepted 23/23, 38 points, 100 rated weight. Names and authority are test-only. |
| FR issuance and verification | Existing coordinator produced the complete FR trace using real FinancialNativeAdapter predecessor verification against the disposable host registry. There was no general existing FR receipt issuer in the repository. The fixture host issued the expected existing native-execution-v1 envelope around the verified trace and disclosure index. Existing receipt verifier consumed that exact envelope, and Prepare re-verified each signed native acceptance. |
| Company Assessment Prepare | Authenticated FR profile passed the current prepare_financial_profile function at 23/23 and 100/100. No scores were fabricated as production authority. |
| Formal review and scope | Fixture signed formal payload bound the same research review and FR receipt to the Company candidate. Fixture Owner receipt bound its executable subject, review and exact cloned SQLite destination. |
| Materialization, aggregation and publication | Isolated prospective qualifier fed the existing release transporter. The named clone stored one 38/100 Company card and one publication row. No authority or result was persisted on the live DB. |
| Application readback | Real application GET executed the actual server loader. A temporary fixture CLI selected the isolated profile via the private scoped registry; Python verified and replayed the result from cloned SQLite. HTTP 200, no-store, entire JSON body equal to the storage readback, including valid zero and 100/100 coverage. |

The fixture blocked expired history, invalid signature (INVALID_OWNER_PROVENANCE), missing receipt (FR_EXECUTION_RECEIPT_REQUIRED), wrong identity (FR_EXECUTION_RECEIPT_SCOPE), wrong lineage (FR_EXECUTION_RECEIPT_LINEAGE) and unauthorized publication (COMPANY_EXACT_PUBLICATION_APPROVAL_REQUIRED). Duplicate materialization and publication returned the original result and each left one row. [Native receipts](WS2_NATIVE_RECEIPTS.json) · [Continuous receipt and readback](WS2_CONTINUOUS_RECEIPT.json). Disposable authority and clone were removed after the recorded rehearsal; references into the temporary directory are run identifiers, not reusable authority pins.

The live MBB FR_COMPANY_TRUSTED_EXECUTION_RECEIPT_REQUIRED is a missing exact server-registered FR profile with eligible accepted rows and a trusted receipt. The production release qualifier is still FPT-specific. The isolated adapter demonstrated the missing composition without installing it in the production dispatcher or bypassing receipt scope. An eventual live successor needs exact Owner authorization for prospective registered profile and eligible issuer lineage.

## Test and fixture correction record

- Run python3 -B run_relative.py and ws1_native_relative.py in the candidate directory from the repository root. Control coverage includes confidence-independent positive route eligibility, missing benchmarks, retained cases and non-monotonic impairment, supported one-sided dominance and RET intermediate boundaries.
- Run python3 -B ws2_native.py then run_ws2.py using the same folder. The latter invokes the actual app GET through ws2_application_readback.mjs. The fixture host is limited to the disposable TST identity, trusted scoped input and private SQLite target. Test authority is never enrolled in active registries.
- Run Node vitest with --environment node and NODE_OPTIONS enabling experimental-sqlite and experimental-strip-types, for the four WP5 suites and the current-publication, scoring-artifacts and registry integrations. **88 WP5 tests passed** including existing nine-sector controlled coverage. **19 SQLite/scoring/publication tests passed**. The inventory assertion was stale by 19 exact migrated names. Updated the fixture expectation to the actual approved migration inventory without weakening exact checks.
- Run python3 -B -m unittest discover -s tests/unit -p test_vn30_company_assessment_release.py. **9/9 passed**. Separated a disposable positive release from the historical FPT live-entry mismatch. Registered hash b4582df3… versus recomputed 21dca8bf…; changed fields are code and codeHash, with only tools/scoring/vn30_research_readiness.py differing among individual code pins. Historical FPT read continues to fail closed when byte binding differs; the old authorization and publication were preserved. [Exact diagnostic](FPT_EXECUTABLE_PIN_COMPARISON.json).
- Replayed FPT validator, TCB retained WP5 replay, and ACB/VNM unified exact replay entry points. Each retained issuer's economic result was preserved. No genuine issuer outside the retained sectors was validated by the controlled fixtures.

## Preservation and approval subject

Verified original MBB 20/23, 34 points across 80 rated weight, original scorecard and grant, prior CIO ZIP, active WP5 registry and production SQLite using [retained SHA-256 pins](PROTECTED_SHA256.txt). No real release receipt, new methodology registry or production write was made.

The sole revised [Owner subject](OWNER_AMENDMENT_CANDIDATE.md) supersedes the earlier rejected draft. It can be reviewed for precise parameter rules and integration registration. No approved live activation is inferred. WS1 remains economically open for MBB and staged for methodology review. WS2 is validated in the isolated host through continuous publication and application readback.

Revised Owner subject SHA-256: 23d75d3e61300a221f61faa80e3a4e30a2175342c3e0efa14a0d15685f831fba
