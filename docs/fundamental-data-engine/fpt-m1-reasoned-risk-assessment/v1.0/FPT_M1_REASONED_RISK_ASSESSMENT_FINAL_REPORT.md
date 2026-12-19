# FPT M1 reasoned risk pilot

**M1_PILOT_COMPLETED_WITH_MATERIAL_UNCERTAINTY.** The owner authorized implementation and actual FPT assessment on retained evidence at the **13 November 2026** cutoff. The analyst concluded that the record supports meaningful financial capacity, but the survivability conclusion changes across plausible timing and deposit-access cases. The executable validated the actual packet and produced unadopted candidates. There is no trusted independent Reviewer receipt in this run. **FSA02 cannot advance** on the unadopted packet.

## Actual gate decisions

| Component | Before | Actual analyst pilot | Reason |
|---|---|---|---|
| Eligibility and mandate veto | V8 scope only | Membership PASS, issuer mandate CLEAR | Pinned VN30 membership at cutoff. Margin, concentration, settlement and order impact outside issuer scope. |
| Business viability | Pending overall M1 | PASS | Understandable IT business, positive operating earnings. Cash conversion and comparable FTEL scope remain weaker. |
| Governance reliability and integrity veto | No established active trigger | CONDITIONAL reliability, scoped integrity CLEAR candidate | Unmodified annual opinion, FTEL emphasis that did not modify the opinion, H1 limited review and related-party disclosures support use. Remaining terms and recusals, tax and ESOP limitations disclosed. |
| Financial health and survivability veto | PENDING | PENDING | Accessible funding could cover short debt, but available evidence supports materially different timing/buffer outcomes. No affirmative evidence of mandatory emergency refinancing or distressed actions. |
| Evidence sufficiency and thesis veto | Conditional | PENDING overall evidence, thesis veto CLEAR candidate | Fundamentals and bounded valuation are analyzable. Liquidity sufficiency remains indeterminate. |
| Composite Stage 0 | UNKNOWN | PENDING — RISK POLICY REVIEW, external enum UNKNOWN | Decision Framework §4.7 precedence. |
| Aggregate Hard Veto | PENDING | PENDING | Financial survivability §11.3 is decisive. |
| Residual risk | Formal NOT_RATED | ELEVATED_WEAK pilot candidate, formal NOT_RATED | Historical hedging and disclosed oversight mitigate part of FX and execution exposure. Current JPY hedge coverage and contract protection are unverified. No double count of liquidity, valuation or capital allocation. Consistent with retained RG-RISK 1/4, confidence 6/10. |
| Formal eligibility | BLOCKED | BLOCKED | Unresolved §11.3, independent formal review and gate adoption. |

The scope includes each issuer criterion in Decision Framework §4 and Risk Policy §11. The exact sources, evidence classifications, reasoning, counterevidence, triggers and materiality fields are in the pilot packet. [Crosswalk](FPT_M1_REQUIREMENT_EVIDENCE_CROSSWALK.json) · [Analyst record](FPT_M1_ANALYST_ASSESSMENT.json) · [Pinned data freeze](FPT_M1_RETAINED_DATA_FREEZE.json)

## Evidence and economic bounds

The post-FTEL Q3 group record shows book cash **7.377tn VND**, deposits **20.879tn**, short/long debt and finance leases **14.316tn/2.280tn** (total **16.596tn**), and operating leases within a year **0.869tn**. Selected obligations total **15.186tn**. Direct interest cover is **9.63×**, book cash/short debt **0.515×** and short debt share **86.26%**. Nine-month CFO/CAPEX/FCF are approximately **0.952tn / 2.029tn / −1.077tn**. FY2025 consolidated FTEL on a different perimeter, so historical cash and refinancing observations indicate capacity without supplying current funding. Equity-accounted FTEL and FOX outcomes do not provide cash available to FPT’s obligors.

| Assumed access to book deposits | Static surplus on selected uses, VND tn |
|---:|---:|
| 0% | −7.809 |
| 25% | −2.589 |
| 50% | +2.631 |
| 75% | +7.850 |
| 100% | +13.070 |

Static break-even is about **37.4%** if all book cash is available and only the selected short debt and lease obligations are included. It is an economic sensitivity, with no constitutional threshold or assumed lower bound. Adding the prior annualized interest and parent dividend sensitivity raises break-even to about 50.05%, with scope and timing limitations. The Q3 notes and WP2 freeze do not establish actual accessible deposits, unrestricted cash, pledged/restricted resources, or available committed funding at the maturities. The distinction is outcome-changing because even a reasonable variation in access can move the result across zero.

| Assumed access | Starting buffer | Moderate | Severe |
|---:|---:|---:|---:|
| 25% | +0.346 | −3.219 | −5.145 |
| 50% | +5.566 | +2.001 | +0.075 |

WP2 stress buffers are VND tn and use scenario cash and financing assumptions distinct from the static table. The severe replay applies revenue −25%, margin 10%, working capital outflow 5% of stressed revenue and funding cost +3 percentage points. It reproduces EBIT **4.002tn**, interest **1.314tn**, cover **3.045×**, operating cash proxy **0.149tn**, CAPEX proxy **2.705tn** and FCF proxy **−2.556tn**. Interest and CAPEX are counted once through cash flow. Principal and leases are then deducted separately. The positive stressed interest service supports capacity, while the tiny 50% buffer leaves material exposure to timing and omitted obligations. The evidence neither establishes actual distress nor substantiates timely ordinary funding.

CAPEX deferral, reduction of uncommitted investments, working-capital recovery, ordinary refinancing, deposit use and changes to discretionary distributions were evaluated as possible responses. All remain conditional on feasibility and timing. The packet gives no certain credit to a discretionary response. The minimum unresolved dependency is **a defensible lower bound for timely usable liquidity or ordinary drawable funding on the relevant obligor perimeter through material maturities**, sufficient to distinguish the adverse and favorable survival cases. A credible bound can suffice without a full contract-level maturity inventory.

The retained tax event totals **243,977,316 VND** and the ESOP management formula discrepancy is **5,331.7 shares**. These warrant monitoring alongside related-party limits and FTEL accounting comparability. The retained evidence supports a scoped reasoned integrity assessment without demonstrating comprehensive absence of misconduct. The valuation package supports quantifiability with conservative/base/high anchors **33,661 / 50,515.5 / 64,500 VND/share** and downside/base/upside IRRs **−5.19% / 7.53% / 19.16%**. Wide uncertainty and a weak return case affect attractiveness. The models still supply a defensible valuation range.

## Implementation and verification

The reusable Python validator implements E1–E4, materiality, the MR01–MR08 review contract and existing-shape unadopted external gate candidates. It checks observed values against exact retained JSON paths, dates and source hashes, recalculates static and severe scenarios, and enforces coherent gate status. It does not authenticate a supplied role label or establish formal evidence admission. Analyst and actual reviewer remain responsible for the substantive eligibility and economic quality of source claims. No independent review was accepted and no correction was invoked. [Method and exact command](M1_REASONED_RISK_ASSESSMENT_v1.0.md) · [Reviewer status](FPT_M1_INDEPENDENT_REVIEW.json) · [Executable receipt](FPT_M1_EXECUTABLE_VALIDATION.json) · [Unadopted gate candidates](FPT_M1_GATE_CANDIDATES.json)

The seven existing VN30 skills now route to this method. Five new Python tests (including negative subcases) cover the actual packet, arithmetic, time and identity, unsupported assumptions and missing counterevidence, PENDING/ACTIVE/CLEAR controls, structural review and denial of adoption. Fourteen existing Python readiness and REJ tests passed. Thirty-three formal Node tests, including V8 exact-scope replay, passed. CURRENT_PARITY_PASS. Typecheck has the same five pre-existing diagnostics, two ACB Instant types and three retired-script imports. No new diagnostics. Current score and publication hashes in read-only SQLite matched the saved FSA inventory. FPT REJ remains **47/100, 23 Effective Scores**, with 16 confirmed-current and seven provisional. The previous research and protected artifact pins matched, and other issuers remain unchanged.

Scope was one actual M1 pilot, zero WP1–WP7 rescoring, external acquisition, changes to formal runtime or authority, Risk Policy, weights, PX04/PX05, production, publication, transaction or other issuer. Implementation commit `19dcce6dd89c4576a0089f865cc3f8af514b8b6e`. Changes comprise the pilot validator, tests, seven skill notes and this scoped packet. [Artifact hashes](ARTIFACT_SHA256.txt)
