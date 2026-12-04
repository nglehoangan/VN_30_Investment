# TCB unified BANK valuation research

**Economic cutoff 2026-11-30 · Research prepared 2026-12-04 · WP5 v2.0 Route A**

At the retained HOSE raw close of **VND 20,350**, the shared model supports **VAL-PRIMARY 4/8, VAL-RET 0/8 and VAL-MOS 0/4** as research proposals. The executable accepted all three on the ordinary residual-income route, with zero selected-route gaps. The final central case uses the 11.164538% research cost of equity. The return and margin-of-safety proposals reflect weak central return and substantial downside.

## Annual acceptance

The existing file-backed receipt was verified against both proposal file hashes, canonical payloads, verbatim owner statements, scope binding and referenced evidence. The previous valuation JSON replay read the proposal status fields, which record their original pre-approval state. The report was updated after approval, while the structured result retained that earlier status. The final replay now resolves both approvals from the receipt. The Project Owner accepted both exact proposals on 2026-12-04 for retrospective research. [Annual acceptance receipt](../../tcb-fh-stress/2026-12-04/TCB_FY2025_ANNUAL_RESEARCH_ACCEPTANCE_RECEIPT.json)

| FY2025 baseline | Retained result | Exact owner statement |
|---|---|---|
| BQ-EQ | **3/8**, Average economics, BANK sector-equivalent Route B. Central/conservative normalized ROE 15.1049% / 13.7135%. Research Ke 11.164538%. | Approve exact TCB FY2025 BQ-EQ research baseline 10c5a59a66341e0f474e2464869bb794aad1763e6f32c8ee4d0fec3a28de03ef for RETROSPECTIVE_RESEARCH only. |
| FH-STRESS | **2/5 proposed**, Material stress vulnerability, BANK Method A, zero validator gaps. Reported CAR 14.61%, severe modeled CAR 11.91%. Formal liquidity and stress survivability both NOT_ASSESSED. | Approve exact TCB FY2025 FH-STRESS research baseline 34fe1452a82ae2cdf65258fdb4f30b14244a73aa5f7fe20b4a655a3f08f27bb4 for RETROSPECTIVE_RESEARCH only. |

These scopes permit retention of the retrospective research baseline. The valuation uses the retained financial evidence and treats the FY research Ke as a sensitivity.

## Shared source and assumption register

| Input | Basis and use |
|---|---|
| FY2025 audited common-owner foundation | VND bn. Opening common book 145,419.155, ending common book 170,044.504, audited common earnings 25,254.851. Retained normalized earnings conservative/central/favorable 21,630.604 / 23,825.250 / 25,168.669 and ROE 13.7135% / 15.1049% / 15.9566% on the existing WP1 average-book basis. Regulatory capital 181,870 on RWA 1,244,531. Historical share basis 7,086,240,414. |
| Annual valuation reference | Retained TCB sandbox FY-based hypothetical RIM values of VND 10,284 / 26,723 / 67,190 per share on its historical denominator. These are mathematical scenario controls. Annual price-sensitive scoring was outside this retrospective foundation. |
| 2026 increment | VND bn, Q3 consolidated common book 187,086.971, gross loans 868,473.392, deposits 661,390.195 and RWA 1,327,186. Approximate regulatory capital 199,077.9 inferred from rounded 15.0% CAR. Q3 NIM of 3.5%, noninterest income proxy of 4,210/11,700 of NII, and CIR of 31.9% feed the operating bridge. Gross loans proxy earning assets, so forecast earnings and ROE are conservative model outputs relative to annual normalization. They are not reported or normalized FY results. |
| Capital and funding | The FY severe stress result informed the downside. Retained Q3 three-month funding illustration of VND +25,474.916bn before haircut and −13,763.569bn at 10% haircut supports a liquidity sensitivity. The model credits no contingent refinancing proceeds. Capital recognition of retained earnings and the 14% / 12% / 12% forecast buffers come from sandbox scenarios. These are modeling controls. 2026 capital figures and the FY 8% regulatory floor have distinct dates and scope. |
| Shares and close | 10,629,355,539 ordinary shares on the October effective bonus basis. The reviewed ESOP window starts 2026-12-01, after cutoff. A full issuance of the announced 29,977,234 shares would increase the count by 0.282% before proceeds, a dilution sensitivity. Post-bonus BVPS is VND 17,600.97 and price/book is 1.156×. The admitted 2026-11-30 close is CaféF `GiaDongCua`, with TCB security identity, market ID, source hash and share artifact verified against the BANK dataset binding. Later receipt/admission timing makes the analysis retrospective. |
| Payout | Target modeled cash payout 75% / 70% / 70%, reduced if modeled capital binds. The scored return credits zero distributions; modeled cash is shown separately. |

## Cost of equity reconciliation

The 13% input came from the base `ke` in the retained TCB sandbox `scenario-inputs.json`. The row explicitly labels it `HYPOTHETICAL_ASSUMPTION` and `ILLUSTRATIVE_NOT_EMPIRICALLY_QUALIFIED_FORECAST`, with approval limited to sandbox scope. The source supplies no selected risk-free yield, ERP or beta for 13%. WP5 v2.0 RR03, RR05, RR07, RR15 and RR19 support documented and reproducible estimates with factual anchors and limitations. The validator's original packet pass established that the input was documented and in range. No retained calibration links 13% to updated market inputs, an incremental economic effect, or a separately quantified premium.

The final central model carries the accepted BQ-EQ nominal VND estimate `4.11% − 2.56% + 1.1826 × 8.13% = 11.164538%`. The components are the retained sovereign auction yield proxy, rating-derived default spread, reconstructed 36-month beta and total Vietnam ERP. The rating adjustment avoids counting sovereign risk in both the base rate and the ERP. This is a retrospective carry-forward of a calibrated research estimate. The retained evidence provides no replacement November CAPM or comparable quantified shift in priced risk. Q3 changes already enter operating margins, credit costs, growth, distributions and capital stress. The central discount rate includes no additional premium for those changes. Investor target return is a separate decision hurdle, and the canonical VAL-RET bands assess the model's projected return at the cutoff price. The bear and bull sandbox discount rates remain scenario sensitivities.


## Five-year forecast and valuation

The existing BANK residual-income forecast starts with Q3 common book on the November share basis. The model forecasts common earnings from loans, margin, costs and modeled credit losses. It limits loan/RWA growth and distributions to the modeled capital buffer, rolls book forward by retained earnings, and discounts annual residual earnings plus terminal residual value. Terminal proceeds use justified P/B = (terminal ROE − terminal growth) / (Ke − terminal growth). The opening-book justified P/B cross-check shares those terminal drivers. Annual shareholder return uses fifth-year shareholder proceeds at the November entry price.

| Metric | Conservative | Central | Favorable |
|---|---:|---:|---:|
| Year 1 modeled common earnings, VND bn | 15,381 | 15,619 | 16,539 |
| Year 1 ROE on opening common book | 8.22% | 8.35% | 8.84% |
| Year 5 ROE / terminal sustainable ROE | 7.52% / 8.00% | 8.89% / 14.00% | 10.00% / 20.00% |
| Credit cost | 92.2 bp | 79.5 bp | 67.3 bp |
| Year 1 effective loan/RWA growth | 12.11% | 4.20% | 6.00% |
| Year 5 effective loan/RWA growth | 4.80% | 4.20% | 6.00% |
| Year 1 modeled retention / terminal retention | 100% / 25% | 30% / 30% | 30% / 30% |
| Year 5 common book, VND bn | 274,011 | 212,568 | 215,057 |
| Common book five-year CAGR | 7.93% | 2.59% | 2.83% |
| Year 5 modeled CAR with recognized retention | 14.00% | 13.62% | 12.70% |
| Terminal growth | 2.0% | 4.2% | 6.0% |
| Intrinsic value per share, VND | **5,260** | **20,658** | **38,103** |
| Opening-book justified P/B check, VND/share | 7,543 | 24,767 | 49,283 |
| Annualized return, zero distribution credit | **−11.50%** | **6.70%** | **22.72%** |
| Annualized return including modeled cash, sensitivity | −11.50% | 11.53% | 26.84% |
| Margin of safety (value − price) / value | **−286.87%** | **+1.49%** | **46.59%** |

Conservative value is **74.15% below entry price** on the price denominator. The central no-rerating return remains **3.35%**. Holding operating inputs fixed, the original 13% sandbox discount produces **VND 15,983**, **1.82%** zero-credit return and **−27.32%** central MOS. The retained 13.724538% gross-yield CAPM alternative yields **VND 14,642** centrally. At the selected 11.164538% Ke, holding terminal ROE at modeled year-five central ROE of 8.89% instead of 14% gives **VND 12,020**. The favorable sensitivity assumes 20% terminal ROE, above the FY normalization range.

WP5 v1.2 VA20, whose bands WP5 v2.0 RR17 preserves, ties VAL-MOS to conservative intrinsic value and downside and permanent impairment review. The **+1.49%** central MOS therefore leaves **VAL-MOS at 0/4**. The validator still consumes VND 5,260 as conservative value and returns **−286.87%** on the intrinsic-value denominator.


## Rubrics, execution and approval scope

| Rubric | Research proposal | Existing validator | Basis |
|---|---:|---|---|
| VAL-PRIMARY | **4/8 · Fair** | WP5 v2.0 ordinary Route A, pass, no gaps | VND 20,658 central value is 101.52% of entry price. The conservative case and uncertain terminal recovery preclude an attractive band. |
| VAL-RET | **0/8 · Below 8%** | WP5 v2.0 ordinary Route A, pass, no gaps | Central 6.70% zero-credit IRR and 3.35% no-rerating. The 11.53% modeled cash sensitivity relies on qualifying future distributions. |
| VAL-MOS | **0/4 · Poor asymmetry** | WP5 v2.0 ordinary Route A, pass, no gaps | Conservative residual value and credit/capital impairment sensitivity show poor downside protection. |

Detailed Route B was reviewed for selection and had no independently qualified model in the retained package. The scope-qualified Route A therefore supplied each result. The same-agent research reasonableness challenge is bound to the exact packet. There are zero outstanding evidence conditions on the selected research routes. The structured result holds file hashes, source register, scenario ledger, estimates, exact proposal, challenges and validator output. The replay invokes the existing WP5 evaluator and reuses the existing ACB calculation with TCB inputs and capital parameters.

Annual research acceptance is complete under the two exact statements above. The existing WP5 reasonableness review is bound to the exact valuation proposal in the structured result. The bounded research workflow requires no additional owner approval for this closure. Formal integration still requires the exact TCB Company Assessment binding, scoped review and scoring authority. Publication has its own exact authority. The read-only calculation created no historical run or scoring admission and changed neither WR01 nor the official score. All 42 tests across the four existing WP5 suites passed. The replay reproduced all three retained TCB operating paths and the final JSON matched byte-for-byte on rerun. SQLite integrity returned `ok`.

- [Structured result and exact WP5 evidence bindings](TCB_UNIFIED_BANK_VALUATION_RESULT.json)
- [Deterministic replay](replay.mjs)
