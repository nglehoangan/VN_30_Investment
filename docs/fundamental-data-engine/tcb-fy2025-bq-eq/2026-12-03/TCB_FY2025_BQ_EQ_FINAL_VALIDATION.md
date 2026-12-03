# TCB FY2025 BQ-EQ research integration

**Candidate RETAIN_NR (N/R out of 8).** The approved WP1 validator returned route E with one remaining gate, RETURNS. All figures below are retrospective research. FY2025 is the financial foundation, 31 March 2026 is the economic reference and the receipts were acquired later. No historical WR01 run, official scoring, source admission or publication was performed. [Exact research disposition](TCB_FY2025_BQ_EQ_PROPOSAL.json)

## Beta reproduction

OLS with intercept uses month-end TCB and VN-Index closes. Linked gross TCB returns recognize VND 1,500 cash on 21 May 2024, the 1-for-1 bonus on 20 June 2024, and VND 1,000 cash on 30 September 2025. The event factor uses gross cash entitlement and assumes reinvestment at the ex-date close. The VN-Index is a price benchmark in points. The report also retains split-only TCB sensitivities so the stock total-return versus index price-return convention is visible. CaféF raw close and action adjustments are stored separately. No adjusted provider field was used. [VSDC cash 2024](https://vsdc.vn/vi/ad/170733) · [VSDC stock issuance](https://vsdc.vn/vi/ad/171880) · [HOSE cash 2025 notice](https://staticfile.hsx.vn/Uploads/UploadDocuments/2405971/20250923%20-%20TCB%20-%20TB%201727%20NDKCC%20chi%20tra%20co%20tuc%20bang%20tien%20nam%202024.pdf#page=1)

| Ending month | Months | Reconstructed gross | Split-only | HODL exploratory | Gross difference |
|---|---:|---:|---:|---:|---:|
| December 2025 | 12 | 1.040082 | 1.076228 | 1.037731 | +0.002351 |
| December 2025 | 24 | 1.149096 | 1.150841 | 1.146233 | +0.002863 |
| December 2025 | 36 | 1.182604 | 1.181708 | 1.181770 | +0.000834 |
| December 2025 | 60 | 1.320184 | 1.317202 | 1.320861 | −0.000677 |
| March 2026 | 36 | 1.198687 | 1.195695 | 1.197225 | +0.001462 |
| March 2026 | 60 | 1.299138 | 1.295456 | 1.299975 | −0.000837 |

The January 29–30 direct CaféF TCB retry returned zero observations. March figures are a secondary-close sensitivity using the separately retained StockBiz unadjusted 30 January close of VND 35,900. It was not inserted into CaféF raw storage. Close alignment and raw response hashes passed. The generic CaféF OHLC stock rule rejected the index batch, so the benchmark uses exact month-end index fields from narrow CaféF responses. **1.20** is a reasonable 36-month research estimate. The 60-month result near 1.30 establishes window sensitivity. The supplied rounded HODL comparisons are retained as exploratory reference; their original action methodology and original monthly vintage remain unverified. [StockBiz raw and adjusted columns](https://web.stockbiz.vn/Stocks/TCB/LookupQuote.aspx?Date=30%2F01%2F2026) · [HODL TCB](https://hodl.vn/symbol/tcb) · [HODL VN-Index](https://hodl.vn/symbol/vnindex)

## Equity hurdle

- The **11.306%** adjusted model uses a nominal VND 4.11% sovereign proxy less the January rating-based 2.56-point default proxy, plus 1.20 × the 8.13% total Vietnam ERP. The ERP already includes 3.90 points of country equity risk; no separate addition is applied. The VBMA figure is a March weighted winning auction yield, with 98.8% of successful value in the 10-year tenor. It is not an exact 31 March secondary curve quote. The March report was retained as retrospective corroboration. The direct SSC URL redirected repeatedly and supplied no usable response bytes. The rating proxy does not measure the default portion embedded in this specific local VND yield. [VBMA March report](https://vbma.org.vn/storage/reports/April2026/VBMA_MONTHLY%20BOND%20MARKET%20REPORT%20MARCH%202026.pdf#page=5) · [Damodaran January table](https://pages.stern.nyu.edu/~adamodar/New_Home_Page/datafile/ctryprem.html)
- Use **11.306–13.866%** as the two-model research sensitivity with beta 1.20, with 13.866% from the gross sovereign proxy plus total ERP. The upper calculation can embed overlapping sovereign compensation and serves as an adverse sensitivity, not a clean CAPM point or proof of an issuer-wide upper bound. MBS **10.80%** uses 4.0%, beta 0.80 and ERP 8.5%. HSC **14.677%** is inferred from the ninth-year cumulative factor of 3.43. Its implied hurdle is an external check with incomplete decomposition. The two external models stay intact and are not averaged. [MBS Table 2](https://www.mbs.com.vn/files/uploads/2026/03/TCB_UPDATE-REPORT_20260306.pdf#page=3) · [HSC Figures 212–213, retained mirror](https://ckgvietnam.com/data/upload/bankshsc20260320en.pdf#page=109)

## Normalized common earnings

Amounts in VND billion. Audited FY2025 EPS-basis owner earnings are 25,254.851 after the 35.379 welfare deduction. Parent book averages 157,731.8295. Group tax of 6,583.594 divided by pretax profit of 32,538.066 produces the 20.23351357% proxy rather than item-specific marginal tax. The credit charge is incremental to the existing core charge. Recovery normalization is applied once. The FY2025/24 FX gain difference is 1,049.645 and the investment securities gain difference is 487.264. Central reductions use the supplied partial reversals of 524.822 and 243.632. Both are analyst sensitivities rather than proven nonrecurring items.

| Case | Pre-tax reduction | Owner earnings | ROE | ROE with zero relief | ROE with separate TCBS stress |
|---|---:|---:|---:|---:|---:|
| Conservative | 4,543.571 | 21,630.604 | 13.713531% | 13.130692% | 12.682750% |
| Central | 1,792.233 | 23,825.250 | 15.104909% | 14.875005% | 14.589518% |
| Favorable | 108.043 | 25,168.669 | 15.956620% | 15.942761% | 15.956620% |

TCBS disclosed FY2025 and FY2024 NPAT of 5,683 and 3,850 on the rounded summary and 79.82% closing ownership. HSC’s pre-IPO report references 88.7%. The supplied conservative sensitivity is the rounded profit increment × 88.7%, or 1,625.871. Central uses half, or 812.9355. Applying closing ownership instead gives 1,463.1006 and illustrates why point-in-time ownership cannot substitute for the flow allocation. The consolidated base already excludes actual NCI and includes group eliminations. The subsidiary sensitivity is an alternative stress only. The data do not determine which TCBS amounts overlap FX and securities deductions, the time-weighted common-owner allocation or the eliminated intra-group share. No second NCI deduction or additive TCBS adjustment is selected. [TCBS report financial summary](https://www.tcbs.com.vn/wp-content/uploads/2026/03/ENG_TCBS-BAO-CAO-THUONG-NIEN-2025-2603-compress.pdf#page=24) · [TCBS closing ownership](https://www.tcbs.com.vn/wp-content/uploads/2026/03/ENG_TCBS-BAO-CAO-THUONG-NIEN-2025-2603-compress.pdf#page=16) · [HSC pre-IPO report](https://www.tcbs.com.vn/documents/10181/757092/TCBS-Report-19-Aug-25-VN_byHSC.pdf#page=3)

## WP1 decision and exact approval

Direct and BANK-equivalent routes both lack a selected normalized owner-return and hurdle comparison. The conservative annual ROE is **0.152 pp below** the gross CAPM sensitivity before subsidiary stress. Central ROE is **0.428 pp above** HSC, but its separate TCBS stress is **0.088 pp below** HSC. The combined evidence identifies material counterevidence and does not affirmatively anchor a numeric Average or Weak band. These crossings are an uncertainty test rather than a scoring rule.

The precise remaining dependency is a recurring consolidated TCBS-to-TCB common-owner bridge covering IPO timing, NCI, group eliminations, and overlap with FX/securities, paired with a defensible VND hurdle or range sufficient to support a band. No numeric approval is ready. The [exact research-only N/R acceptance statement](TCB_FY2025_BQ_EQ_PROPOSAL.json) is available for the CIO if this result is adopted. March SEGM/WR01 execution still requires purpose- and date-matched authority and is outside this package.

## Execution receipts

The isolated calculations replayed byte-for-byte. All 33 existing WP1 unit tests passed and the actual BANK input returned N/R with RETURNS as the only validator gap. SQLite integrity returned ok. The November workflow files, data admissions and production releases were left untouched. The source manifest retains hashes and actual receipts, including the SSC failure, and links the existing FY2025 admitted/evidence foundation. [Source manifest](TCB_FY2025_SOURCE_MANIFEST.json) · [Calculated results and monthly observations](TCB_FY2025_EXECUTED_RESULT.json) · [WP1 validator receipt](TCB_FY2025_WP1_VALIDATION.json)
