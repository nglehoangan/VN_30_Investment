# ACB-to-TCB approved BANK solution reuse verification

## Owner summary

ACB reached 40/100 with 19 current and four authorized provisional scores. TCB was running an older, isolated WR01 contract. That contract omitted the later PA fallback and lacked the November dataset and Company Assessment consumer that ACB used. Several TCB gaps also reflect economic uncertainty that another bank’s evidence cannot resolve.

**Adjust C4 before seeking approval.** Preserve the three C3-ready packets. Resolve the prospective public-information and price-purpose bindings and confirm whether an eligible TCB historical assessment exists. A full run under the unchanged C4 pins would repeat the same integration gaps.

## Authoritative November readback

ACB retained-publication replay returned PASS. SQLite current_score_artifact ID **acb-company-2026-11-30-cd27478be33df642** has verified body SHA-256 **a817615b361b2e4143a013f8600383f0ad4243441015a8781f2ed36256e6b996**. The actual stored 23 rubric rows match the closure receipt and total 40: 34 across 86 current weight, and 6 across 14 provisional weight. SQLite Company Assessment dataset semantic ID **company-bank-dataset:be653c46bf9ca314ed5a37b58c35ce1fd218733b4ac6d7c40844535a22180308** and its separately hashed stored body verified. No exact TCB dataset appeared for November 30.

- Final production report and receipt: docs/fundamental-data-engine/acb-autonomous-production/2026-11-30/ACB_AUTONOMOUS_PRODUCTION_FINAL_CLOSURE_REPORT.md and ACB_AUTONOMOUS_PRODUCTION_FINAL_CLOSURE_RECEIPT.json at /formalScorecard, /rubrics and /coverage.
- BANK dataset/admission and exact Company Assessment consumer: docs/fundamental-data-engine/acb-autonomous-production/2026-11-30/ACB_CA01_LIVE_PREPARE_RECEIPT.json at /bindings/dataset; docs/fundamental-data-engine/acb-final-admission-infrastructure/2026-11-30/ACB_LIVE_BANK_ADMISSION_RECEIPT.json; docs/fundamental-data-engine/acb-final-admission-infrastructure/2026-11-30/ACB_BANK_REGISTERED_OWNER_DECISION.json.
- Exact issuer authority: docs/fundamental-data-engine/acb-public-information-resolution/2026-11-30/ACB_FINAL_RESEARCH_OWNER_APPROVAL.txt and ACB_FINAL_RESEARCH_APPROVED_BASELINE_v1.0.json. Formal scoring/publication use separate CA01–CA03 owner approvals in the production closure directory.
- Historical V4 research and publication: docs/fundamental-data-engine/acb-scoring-readiness/2026-11-22-v4/V4_RESEARCH_CLOSURE.json, V4_SCORE_READBACK.json and V4_PUBLICATION_RESULT.json. V4 has 18 points on 58 weight and remains distinct from November 40/100.

## All 23 rubrics

Direct N/R is a null current field. The research locator in the table points into docs/fundamental-data-engine/acb-public-information-resolution/2026-11-30/ACB_PUBLIC_INFORMATION_RESULT.json. Final values come from the verified SQLite card. PA applies directly to RG-RISK and CA-DIST only. Other rows retain their named predecessor route and issuer-specific approvals.

| Rubric | ACB direct | ACB effective | Validity | Ledger route | TCB WR01 | Research locator |
|---|---:|---:|---|---|---:|---|
| BQ-EQ | 3 | 3/8 | CONFIRMED_CURRENT | B | N/R | /ledger/0 |
| BQ-MOAT | N/R | 3/6 | PROVISIONAL | Approved historical carry | 4 | /ledger/1 |
| BQ-CASH | 3 | 3/6 | CONFIRMED_CURRENT | BANK_RECOGNITION | N/R | /ledger/2 |
| BQ-RES | 3 | 3/5 | CONFIRMED_CURRENT | OPERATING_RESILIENCE | 3 | /ledger/3 |
| FH-BS | 3 | 3/6 | CONFIRMED_CURRENT | BANK | 3 | /ledger/4 |
| FH-LIQ | 2 | 2/4 | CONFIRMED_CURRENT | A_ANALYST_RISK | 2 | /ledger/5 |
| FH-STRESS | 2 | 2/5 | CONFIRMED_CURRENT | A_ANALYST_RISK | N/R | /ledger/6 |
| GQ-HIST | 2 | 2/5 | CONFIRMED_CURRENT | A_PROFILE | 3 | /ledger/7 |
| GQ-FWD | 2 | 2/5 | CONFIRMED_CURRENT | A_PROFILE | N/R | /ledger/8 |
| GQ-INC | N/R | 2/5 | PROVISIONAL | A_PROFILE | 2 | /ledger/9 |
| IC-IND | 2 | 2/4 | CONFIRMED_CURRENT | A_PROFILE | 2 | /ledger/10 |
| IC-POS | 2 | 2/4 | CONFIRMED_CURRENT | A_PROFILE | 2 | /ledger/11 |
| IC-CYCLE | 1 | 1/2 | CONFIRMED_CURRENT | A_PROFILE | N/R | /ledger/12 |
| VAL-PRIMARY | 2 | 2/8 | CONFIRMED_CURRENT | A | N/R | /ledger/13 |
| VAL-RET | 2 | 2/8 | CONFIRMED_CURRENT | A | N/R | /ledger/14 |
| VAL-MOS | 0 | 0/4 | CONFIRMED_CURRENT | A | N/R | /ledger/15 |
| RG-GOV | 2 | 2/4 | CONFIRMED_CURRENT | A | 2 | /ledger/16 |
| RG-RISK | 2 | 2/4 | CONFIRMED_CURRENT | PUBLIC_INFORMATION_FALLBACK | N/R | /ledger/17 |
| RG-UNC | 0 | 0/2 | CONFIRMED_CURRENT | A | N/R | /ledger/18 |
| CA-REINV | N/R | 1/2 | PROVISIONAL | REJ v1 | N/R | /ledger/19 |
| CA-DIST | N/R | 0/1 | PROVISIONAL | Historical Method A via PA05 | N/R | /ledger/20 |
| CA-DIL | 1 | 1/1 | CONFIRMED_CURRENT | REJ v1 | N/R | /ledger/21 |
| CA-PSV | 0 | 0/1 | CONFIRMED_CURRENT | A | N/R | /ledger/22 |

### Provisional authority

- **BQ-MOAT 3/6** from FY2025 Evidence Sufficiency; approved carry with current digital activity comparability unresolved. See docs/fundamental-data-engine/acb-bq-moat/2026-11-30/ACB_BQ_MOAT_APPROVED_RESEARCH_BASELINE_v1.0.json and final ledger /ledger/1/score.
- **GQ-INC 2/5** from FY2025 A_PROFILE, with current attribution gap. See docs/fundamental-data-engine/acb-wp3-growth-quality/2026-11-30/ACB_WP3_GROWTH_QUALITY_RESOLUTION_REPORT.md and /ledger/9/score.
- **CA-REINV 1/2** from FY2025 historical Method A allocation relationship, retained with REJ lineage and dated applicability through the cutoff. See /ledger/19/score/inheritance.
- **CA-DIST 0/1** from FY2025 Method A, expressly accepted through PA05; direct current remains N/R and treasury coverage incomplete. See /ledger/20/score/inheritance and owner approval section 3.

Each was accepted in the exact ACB baseline and preserved by the production receipts. None transfers to TCB.

### Method, evidence and transfer check

“Reusable now” means existing C3 evidence can support a later reassessment under the ordinary execution gate. The methods below can be reused within their approved BANK scope; scenarios, facts and authority stay issuer-specific. Where the assessment is qualitative, the table identifies the qualification rather than inventing a point formula.

| Rubric | ACB working method and actual inputs | TCB application and smallest correction | Primary N/R conclusion |
|---|---|---|---|
| BQ-EQ | **WP1 BANK sector-equivalent B.** FY2022–25; normalized common profit at 65 bp credit cost ÷ end book, compared with Ke 14–17%; FY2025 14.84% gives −2.16 to +0.84 pp. Q3 provision deterioration and terminal ROE 14% informed current grade. Different denominator from reported ROE. [WP1] | FY2025 16.01% reported proxy and core credit bridge; C2/C3 tested normalization and HNX tenor evidence. No issuer Ke or sustainable owner-return range. Reuse ACB’s matched normalized spread calculation with TCB inputs. | TCB_SPECIFIC_ECONOMIC_INSUFFICIENCY |
| BQ-MOAT | **Evidence Sufficiency v1.0 historical applicability.** FY2025 ACB ONE use and distribution differentiation; Q3 funding evidence is counterevidence. Continued historical use requires applicability and expiry/reassessment trigger; no arithmetic point formula. [MOAT] | TCB had current customer/digital and funding evidence in WR01; it received a current proposal, so ACB carry is unnecessary. | Already numeric in WR01 |
| BQ-CASH | **WP1 BANK_RECOGNITION.** Matched gross interest cash ÷ gross accrual interest (96.83% FY2025, 95.98% 9M2026); service cash vs accrual 49.65%/54.90%; recoveries, provision, recognition/deferral and collectability qualify band. [WP1] | WR01 had reserve stocks. C3 verified core flows, recoveries, uncollected interest and aggregate migration. WP1 equivalent is reusable now. Test matched cash/accrual populations in C4; do not confuse evidence readiness with scoring. | ACB_METHOD_REUSABLE_NOW |
| BQ-RES | **WP1 BANK operating resilience.** FY2025 individuals ÷ gross loans 61.89%; separate trade concentration 17.49%; repeat profitable operation and 9M loan/deposit growth 11.48% / 1.90%. Scope checks precede qualitative band. [WP1] | WR01 used segment concentrations, retail/CIBG channels and static credit-cost/PBT sensitivity. No need to import ACB proportions. | Already numeric in WR01 |
| FH-BS | **WP2 BANK direct.** Reported capital and Tier 1/RWA, credit quality, funding and contractual ladder. Distinguish consolidated and standalone and reserve definitions. [WP2] | WR01 applied same BANK route with reported 15% CAR, improving or adverse credit/funding quantities. | Already numeric in WR01 |
| FH-LIQ | **WP2 v1.2 Method A after B failure.** Contractual first-month liability gap, then retained-deposit/wholesale sensitivities. ACB contractual Q3 deficit 183,105bn VND; use eligible resources and exclude double counting. [WP2] | TCB WR01 actually used Method A with Q3 maturity ladder and haircut-driven 3M sign reversal. Separate FH-LIQ assessment remains intact. | Already numeric in WR01 |
| FH-STRESS | **WP2 v1.2 Method A after detailed B.** First-month rollover gap + annual premium × 30/365 on deficit only; credit exposure × 0.6% severe case, income haircut 10%, RWA +6%, then static/proxy capital headroom. ACB used scoped parent downside overlay without certifying management response. [WP2] | C2/C3 quantified observed provisions, NPL migration, segment loss and maturity sensitivities, but did not reproduce an economically matched joint downside and headroom surface. Reuse the structure; no ACB shock/rollover coefficients. No complete ICAAP prerequisite. | TCB_SPECIFIC_ECONOMIC_INSUFFICIENCY |
| GQ-HIST | **WP3 Method A public growth.** Matched reported EPS 2,276 ÷ 2,195 − 1 = 3.69% for 9M; compare income, dividends, per-share bridge and provisioning. [WP3] | TCB used same route with approximately 18% reported parent profit growth and normalization limitations. Reported earnings are not identical to common EPS. | Already numeric in WR01 |
| GQ-FWD | **WP3 Method A public outlook.** Three-year common earnings, EPS/BVPS, marginal funding gap and CAR scenarios from recurring loan/deposit growth, spreads, provisions, retention. Constrain growth by funding/capital; no exact management forecast prerequisite. [WP3] | TCB’s early freeze omitted corroborating cross-rubric sources. C3 bound own 9M fee mix, digital activity and credit, with CASA and asset-quality counterevidence. Method A candidate can now be assessed without a mechanically copied forecast. | ACB_METHOD_REUSABLE_NOW |
| GQ-INC | **WP3 A capital-productivity profile, historical carry.** Incremental common income ÷ change in comparable average common book; review deployment scope and downside; retain FY2025 validated band provisionally if current refresh unavailable and still eligible. [WP3] | TCB WR01 used FY2022–25 versus FY2023–25 incremental windows for a current bounded judgment. Separate authority required for historical carry. | Already numeric in WR01 |
| IC-IND | **WP4 Public Industry Structure Method A.** Joint qualitative test of entry/credit demand versus funding/NPL/competition, IMF and World Bank evidence; no single ratio maps to points. [WP4] | TCB used dated industry samples with definition separation. Broader industry evidence is reusable only after eligibility checks. | Already numeric in WR01 |
| IC-POS | **WP4 Competitive Capability Method A after Direct/PX03 failures.** Late targeted dataset supports access, operating scale, verified competitive activity and bounds on unmatched comparisons. Early WP4 N/R is historical, not the final production row. [ICNEW] | TCB already used NAPAS/usage evidence under Method A; relative ranking was excluded. ACB third-party comparator design can be reused, never its rank. | Already numeric in WR01 |
| IC-CYCLE | **WP4 Cycle Exposure Method A.** Compare issuer credit volumes and operating activity with loan/deposit divergence, repricing and credit quality; require both directions and avoid WP2 overlap. [WP4] | Initial mixed rationale was withdrawn because capital alone is no positive signal. C3 added like-for-like issuer fee/NIM/credit data with NPL and CASA downsides. Apply the same two-sided test. | ACB_METHOD_REUSABLE_NOW |
| VAL-PRIMARY | **WP5 v2.0 ordinary Method A BANK.** RIM = book + discounted excess earnings (NI − Ke×opening book), with terminal residual income; justified P/B uses (ROE−g)/(Ke−g). Representative RIM 16,102 and P/B value 16,213 versus 19,600. Capital path uses qualified opening common book, provisional capital assumptions and stated Ke/g. [WP5] | TCB December 2 raw quote excluded by WR01 freeze guard; own book/share bridge available, normalized ROE, Ke and independent same-basis check remain missing. Align research timing and exact purpose binding, then calibrate TCB range; the valuation path still needs economic evidence. | REUSABLE_AFTER_INTEGRATION_CORRECTION |
| VAL-RET | **WP5 ordinary Method A, separate bounded v1.2 rejected.** Five-year cash-flow IRR from −entry price, credited distributions and terminal proceeds. Zero-credit representative 8.29%. No-rerating constant P/E 6.45%, P/B 12.48%; bounded −8% to 20.25% stayed sensitivity-only. [WP5] | C2/C3 did test scale-free independently. Qualified sustainable per-share growth, contraction, retention and dilution still insufficient. No need to resolve quote before analyzing eligible price-free route. | TCB_SPECIFIC_ECONOMIC_INSUFFICIENCY |
| VAL-MOS | **WP5 Method A conservative impairment value.** 1 − price/conservative intrinsic value, ACB about −197% at 19,600 against bear RIM 6,596. Credit/funding loss and limited growth treated coherently. [WP5] | TCB historic bear capital-infeasible; current conservative valuation and matched price absent. Reuse method with TCB feasible downside and price-purpose binding. | TCB_SPECIFIC_ECONOMIC_INSUFFICIENCY |
| RG-GOV | **WP6 Method A public governance.** Bound governance, audit, sanctions and related-party oversight; reviewer distinguishes actual controls and unresolved transaction terms from formal veto. [WP6] | TCB rated on audit, disclosure, equal votes and unresolved transaction controls; same public governance approach, separate M1. | Already numeric in WR01 |
| RG-RISK | **PA01–PA05 Enterprise Residual Risk Profile after preceding routes unavailable.** Eight channel packet, qualitative materiality and eligible affirmative adverse/mitigation support. ACBS actual disclosure enforcement plus public operational controls; ACBI monitored as emerging risk, not treated as verified loss. Exact six-check review. [PA] | TCB screened TCBS bond-depository approval under WP6; did not invoke approved PA runner or map full eight channels. No observed distinct loss/control conclusion in current packet. Bind eligible prospective PA route first; evidence may still warrant N/R. | REUSABLE_AFTER_INTEGRATION_CORRECTION |
| RG-UNC | **WP6 Method A thesis uncertainty.** Compare qualified joint downside/base/bull WP5 and risk scenarios for sensitivity to retention, NIM, cost and capital. Zero was adverse-supported, not assigned from missing values. [WP6] | TCB reused sensitivity mechanics but retained calibration remained hypothetical. Provision/funding and normalized values still do not establish a supported joint range. | TCB_SPECIFIC_ECONOMIC_INSUFFICIENCY |
| CA-REINV | **WP7 historical A with REJ lineage, effective provisional.** Bound distinct decision and observed outcomes; FY2025 ACBA operating relationship with dated bridge. Current deployment attribution unresolved; same-issuer historical outcome subject to applicability review. [WP7] | TCB C3 applied PX04/REJ discussion and distinct groups but no qualified current linkage. No accepted same-route TCB historical research row can be carried automatically. Revalidate prior TCB predecessor or keep N/R. | EFFECTIVE_SCORE_LAYER_RESOLUTION |
| CA-DIST | **Historical WP7 Method A via PA05; direct current N/R.** Historical paid cash 4,466,658m and parent 11.05% CAR; 2026 paid 3,595,660m with stock distribution separate. Standalone CAR sensitivities apply 0/50/100% Q3 earnings recognition and 6/3/0% RWA growth. PA05 confirmed no identified band-reversing change despite incomplete treasury coverage. [PA] | TCB issuer payout reconciled and pro-rata stock actions separated. No independently accepted FY2025 TCB distribution band and dated continued-applicability packet. Retain current N/R; qualify predecessor and PA05 rather than require new direct points. | EFFECTIVE_SCORE_LAYER_RESOLUTION |
| CA-DIL | **WP7 REJ after Direct/PX05.** Event-aligned share/rights and net economic transfer; pro-rata actions mechanically reconcile. Compare affirmative harm/discipline and counterevidence; no assumption that missing costs imply neutrality. [WP7] | TCB C1–C3 separated the factual share bridge from ESOP economics. Cumulative transfer and defensible offsets could reverse either binary outcome. ACB’s event inventory does not fix TCB. | TCB_SPECIFIC_ECONOMIC_INSUFFICIENCY |
| CA-PSV | **WP7 Method A common per-share compounding.** Comparable adjusted parent earnings ÷ weighted EPS shares, common book ÷ ending shares; isolate scrip and cycle effects. ACB evidence supported an actual zero conclusion. [WP7] | TCB restated FY2024–25 and Q3 pro forma, but through-cycle owner return still unqualified. Reported EPS growth is not an affirmative zero or proof of sustained compounding. | TCB_SPECIFIC_ECONOMIC_INSUFFICIENCY |

**ACB working locators**

- WP1 · docs/fundamental-data-engine/acb-final-23-rubric-research/2026-11-30/ACB_WP1_BUSINESS_QUALITY_RESOLUTION_REPORT.md, named rubric section or baseline object.
- MOAT · docs/fundamental-data-engine/acb-bq-moat/2026-11-30/ACB_BQ_MOAT_APPROVED_RESEARCH_BASELINE_v1.0.json, named rubric section or baseline object.
- WP2 · docs/fundamental-data-engine/acb-wp2-financial-health/2026-11-30/ACB_WP2_FINANCIAL_HEALTH_RESOLUTION_REPORT.md, named rubric section or baseline object.
- WP3 · docs/fundamental-data-engine/acb-wp3-growth-quality/2026-11-30/ACB_WP3_GROWTH_QUALITY_RESOLUTION_REPORT.md, named rubric section or baseline object.
- WP4 · docs/fundamental-data-engine/acb-final-23-rubric-research/2026-11-30/ACB_WP4_INDUSTRY_COMPETITIVE_POSITION_RESOLUTION_REPORT.md, named rubric section or baseline object.
- ICNEW · docs/fundamental-data-engine/acb-three-rubric-evidence/2026-11-30/ACB_IC_POS_EVIDENCE_RESOLUTION_REPORT.md, named rubric section or baseline object.
- WP5 · docs/fundamental-data-engine/acb-wp5-wp6-wp7/2026-11-30/ACB_WP5_VALUATION_RESOLUTION_REPORT.md, named rubric section or baseline object.
- WP6 · docs/fundamental-data-engine/acb-wp5-wp6-wp7/2026-11-30/ACB_WP6_RISK_GOVERNANCE_RESOLUTION_REPORT.md, named rubric section or baseline object.
- WP7 · docs/fundamental-data-engine/acb-wp5-wp6-wp7/2026-11-30/ACB_WP7_CAPITAL_ALLOCATION_RESOLUTION_REPORT.md, named rubric section or baseline object.
- PA · docs/fundamental-data-engine/acb-public-information-resolution/2026-11-30/ACB_PUBLIC_INFORMATION_FINAL_RESOLUTION_REPORT.md, named rubric section or baseline object.

TCB evidence and stage lineage: outputs/vn30-rollout/acceptance/tcb-2026-11-30/TCB_WR01_ACCEPTED_SCORECARD_PAYLOAD.json at /rubrics by ID, TCB_WR01_EVIDENCE_FREEZE.json at /dependencies by rubric, and outputs/vn30-rollout/acceptance/tcb-2026-11-30/c3-final-bounded-remediation/TCB_C3_FINAL_EVIDENCE_AND_DISPOSITION_MATRIX.json at /rubrics, /calculations and /sourceReceipts. ACB predecessor bounded return/risk/distribution tests: docs/fundamental-data-engine/acb-wp5-wp6-wp7/2026-11-30/ACB_WP5_WP6_WP7_TARGETED_FINAL_CLOSURE_REPORT.md sections B01–B03. Late IC-POS: docs/fundamental-data-engine/acb-three-rubric-evidence/2026-11-30/BANK_COMPETITIVE_EVIDENCE_DATASET.json and IC-POS_PROPOSAL_AND_REVIEW.json.

## CaféF policy and clock

- **Approval applies to the source principle.** docs/fundamental-data-engine/cafef-standing-source/2026-11-12/SOURCE_POLICY_AUTHORIZATION.json at /scope covers VN30-effective CaféF GiaDongCua for VND valuation. /doesNotApprove excludes arbitrary observations, unaccepted code, PIT and production activation. The v4 registry and owner decision in docs/fundamental-data-engine/standing-authority-version/2026-11-12/ preserve standing authority and require automated validation of each observation under trusted catalog and version pins. Passing scope does not require another principle approval. Raw-close-only policy and exact unit rules are in docs/fundamental-data-engine/CAFEF_RAW_CLOSE_ONLY_POLICY.md.

- **ACB used actual later knowledge.** ACB session November 30 at VND 19,600 was retrieved **2026-12-02T07:12:28.713034+00:00**. tools/scoring/acb-november-market.mjs and src/infrastructure/market-boundary/cafef-standing-v2.ts use the actual receipt as known-at and require that the observation was available by that operational time. The registered catalog, unit-evidence and capability validation were applied, then the Market Boundary link was written. The matching live link and docs/fundamental-data-engine/acb-final-admission-infrastructure/2026-11-30/ACB_LIVE_MARKET_ADMISSION_RECEIPT.json verified; the receipt has historicalPIT false. WP5 research had consumed the same retained raw close before formal admission under its specific reviewed research scope.

- **TCB collector and research status.** November 30, VND 20,350, raw 20.35 thousand VND, actual receipt **2026-12-02T15:01:49.867618+00:00**. The exact row, ticker/date and raw response digest verified at data/market-history/cafef/TCB.json, raw pointer /Data/Data/0/GiaDongCua. It is within the approved source family and suitable as a retrospective candidate. No TCB exact-session governed automated validation success, market link or dataset admission was located. Collector validation is evidence of bytes, not an admission receipt.

- **What blocks TCB.** tools/scoring/vn30_research_worker.py::load_freeze explicitly requires periodEnd ≤ availableBy ≤ cutoff. The recorded December receipt is too late for that exact frozen route; it is not a blanket public-research, market-admission or backtesting prohibition. ACB’s current-knowledge path demonstrates the distinct contract. TCB should use a qualified current/retrospective purpose with actual timestamps through the appropriate approved consumer, or supply independently proved cutoff availability to an as-known route. Do not backdate or change the existing validator. No alternative prices were sought.

## PA01–PA05 lifecycle applicability

The standard JSON has a frozen proposal-era status; the exact owner decision and /Users/nglehoangan/Documents/Working/VN_30_Investment/docs/fundamental-data-engine/vn30-research-consolidation/fa01-fa05-v1.0/VN30_RESEARCH_METHODOLOGY_REGISTRY_v1.3.json method entry establish approved prospective isolated BANK research, effective December 2. The scope is RG-RISK and CA-DIST after eligible Detailed, Method A and prior Reasoned routes. TCB WR01 pins the unversioned registry and has no RG-RISK/CA-DIST alternate. The existing C4 candidate carries these old pins. Merely adding a reference to a skill or invoking the existing WR01 CLI would not run assessPublicInformation.

| Rule | Research and Effective Score | Dataset, Company Assessment and publication |
|---|---|---|
| PA01 | Public evidence and supported estimates within exact authorized fallback; internal audit assurance is not required. | No fact admission or scoring authority; Company Assessment consumes separately accepted outputs only. |
| PA02 | Latest eligible statements plus dated events, actual and modeled capital distinct. | Existing data-window and purpose checks still apply. No cutoff waiver. |
| PA03 | Reconciled qualified no-event evidence only. ACB treasury returned a valid empty array but retained coverage incomplete. | Does not certify formal negative coverage, share admission or publication. |
| PA04 | Test exposure mechanism, economic materiality and adverse evidence; missing information alone does not settle a band. | Does not supply veto, formal gate credit or default zero. |
| PA05 | Monitor emerging risk; revalidate an accepted same-issuer historical result before provisional carry. ACB CA-DIST used this. | Preserve historical origin, applicability and provisional flag on authorized Company Assessment; independent production and publication gates remain. |

## Implementations and actual TCB execution

| Capability | Implementation and confirmed scope | TCB invocation or gap |
|---|---|---|
| Evidence coverage closure | skills/vn30-evidence-coverage-closure/SKILL.md pairs procedural assessment with governed scorer and structural N/R. Exact formal route needs matching dataset. | C1–C3 evidence artifacts exist; no separate governed coverage-closure invocation receipt was found for November TCB. |
| Market and actions | Version authority + shared CaféF validator and standing Market Boundary ingestion; ACB live receipt verified. | TCB collector and factual share review ran. No TCB cutoff governed market link. |
| Orchestrator | Pinned ticker/universe and isolated WR01 runner, plus read-only historical replay. | Exact TCB analyst, independent reviewer, one revision, execution and owner research acceptance exist. |
| BANK dataset and Company Assessment | company-bank-incremental.ts, app/server/acb-bank-admission-v2.ts, vn30_bank_company_readiness.py and exact ACB registration. | Read-only TCB Prepare found missing cutoff dataset and COMPANY_BANK_PURPOSE_BINDING_REQUIRED. The installed live Prepare branch for BANK has an exact ACB predicate and no corresponding TCB route. |
| Enterprise residual risk | public-information-assessment.ts and versioned ACB replay check eight separate channels, six review checks and adverse/mitigation evidence. | TCB C3 screened one related-party channel. No analogous exact PA invocation was found; it could still return N/R with TCB data. |
| Valuation and WP2 risk | Existing ACB ordinary BANK valuation, bounded IRR adapter, and qualified WP2 v1.2 risk routes. | TCB sandbox and scale-free diagnostics ran; no approved November current valuation. FH-LIQ Method A actually succeeded; stress used narrower nonintegrated diagnostics with less overlap-adjusted evidence. |
| Effective Score | research-effective-score.ts, WR01 resolve_rows and Company Assessment check_lifecycle. WR01 expects historical pair, eligible bound alternate, dated applicability and expiry. | Original TCB has zero provisional rows. Earlier formal October result is not an automatically eligible same-method research predecessor. |
| Treasury collector | skills/fetch-vietstock-dividend-pdfs/scripts/fetch.py supports eventstransferdata transferTypeID=5, with same-session authentication and scoped response validation. | ACB receipt records exact request and incomplete coverage. No TCB corrected collector receipt located. TCB factual share review does not establish exhaustive treasury coverage. |

## Lifecycle findings and next action

1. **ACB carried an eligible historical zero.** Direct CA-DIST stays N/R despite complete Effective coverage. RG-RISK was a current PA fallback, not carry. Direct numeric coverage across 23 rubrics is not a universal prerequisite. ACB’s exact formal assembler expects a complete numeric Effective ledger, while general research permits partial N/R and null totals. No registered TCB November Company Assessment consumer for its partial WR01 result exists in the inspected paths.

2. **Repetition came from mismatched route, time and purpose bindings plus real gaps.** TCB preparation revisited direct evidence without binding the PA fallback or a reviewed historical applicability packet. The missing dataset/consumer prevented formal access and publication, but did not create the isolated research N/R or prevent eligible research methods. ACB’s distinct stress, risk and working valuation inputs are not interchangeable with TCB’s.

3. **C4 is neither universally necessary nor sufficient.** Same-cutoff incremental WR01 is currently disallowed by the strictly-earlier predecessor guard. If a fresh result must be produced through WR01, full reassessment is the installed option and requires its own exact grant; it needs the compatible route bindings first. Historical continuity or isolated PA testing can be processed where its own exact validated route exists. A full repeat under the old C4 pins would not resolve the identified integration issues.

4. **Next action before state changes.** Review the exact TCB November BANK purpose and evaluation bindings against the existing ACB adapter pattern. Bring the C3-ready rows, eligible PA v1.3 rubric bindings, actual-clock market validation, and any genuinely eligible TCB historical row to that check. Then pin the proposed dataset/consumer and research grant only where the existing services can consume them. No exact CA01 or general grant should be requested before its artifact is ready. Stop here before any integration or authority write.

## Integrity

SQLite integrity and retained ACB replay passed. All 33 protected file hashes matched before and after, as did the C3 candidate hash. No evidence acquisition, reassessment, new points, grant registration or production write was performed.
