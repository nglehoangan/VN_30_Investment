# MBB_WP5_ECONOMIC_INPUT_EXTRACT

**CIO handoff · MBB / HOSE / BANK · primary information cutoff 2026-11-30.** Amounts are VND billion unless noted. Monetary tables retain three decimals where possible. Percentages are percentages, not fractions. Shares are actual shares unless a row says million. Forecast Y1–Y5 are model years from the relevant valuation cutoff. `MISSING` is not zero. FACT identifies the nature of a reported observation, while qualification indicates whether the retained evidence was scoped, audited/reviewed, a displayed extraction candidate, or only a research input. A model output retains its FORECAST or SENSITIVITY_ONLY status even when its arithmetic reconciles.

Path aliases are repository-relative. **N** = `data/manual-extracted-pdf/notes/MBB.json` (zero-based `documents[i]/pages[j]`, physical PDF page = j+1); **H** = `data/manual-extracted-pdf/MBB.json`; **Q** = `data/manual-download/MBB/MBB__BCTC__2026-Q3__CONSOLIDATED__bd5b2bad6c4c.pdf`; **MAP** = `outputs/vn30-rollout/acceptance/mbb-2026-11-30/MBB_2026-11-30_BANK_MAPPING_REMEDIATION.json`; **E** = `outputs/vn30-rollout/acceptance/mbb-2026-11-30/MBB_WP5_ESTIMATION_PILOT/MBB_E01_E07_VALUATION_WORKPAPERS.json`; **T** = `outputs/vn30-rollout/acceptance/mbb-2026-11-30/MBB_WP5_TARGETED_RESOLUTION/MBB_WP5_TARGETED_ECONOMICS.json`; **J** = `outputs/vn30-rollout/acceptance/mbb-2026-11-30/MBB_WP5_JOINT_QUALIFICATION/MBB_WP5_JOINT_ECONOMICS.json`; **M03** = `outputs/vn30-rollout/acceptance/mbb-2026-11-30/MBB_FR_INPUT_ACCEPTANCE_CLOSURE/MBB_FY2025_WP5_CALCULATIONS.json`; **M04** = `outputs/vn30-rollout/acceptance/mbb-2026-04-30/MBB_WP5_APRIL_CALCULATIONS.json`. A statement’s availability date below comes from the retained issuer cover or cited index. A retrieval date and the dates of independently accepted review or admission are separate. No scoring, methodology change, evidence acquisition or writes to the original research artifacts were performed.

## A. Historical financial foundation

| Period | Public date | Document and locator | Existing source status |
| --- | --- | --- | --- |
| FY22 | 2023-03-17 | `data/manual-download/MBB/MBB_Baocaotaichinh_2022_Kiemtoan_Hopnhat.pdf` · N document 14, pp10–13 · H balance 2022/variant 1, P&L 2022/variant 1 | Issuer audited consolidated · retained table extraction candidate |
| FY23 | 2024-03-22 | `data/manual-download/MBB/MBB_Baocaotaichinh_2023_Kiemtoan_Hopnhat.pdf` · N document 8, pp10–13 · H balance 2023/variant 0, P&L 2023/variant 1 | Issuer audited consolidated · retained table extraction candidate |
| FY24 | 2025-03-30 | `data/manual-download/MBB/MBB_Baocaotaichinh_2024_Kiemtoan_Hopnhat.pdf` · N document 9, pp10–13 · H balance 2024/variant 0, P&L 2024/variant 2 | Issuer audited consolidated · retained table extraction candidate |
| FY25 | 2026-03-10 | `data/manual-download/MBB/MBB_Baocaotaichinh_2025_Kiemtoan_Hopnhat.pdf` · N document 11, pp10–13 · H balance 2025/variant 0, P&L 2025/variant 2 | Issuer audited consolidated · retained table extraction candidate |
| H1 2026 | 2026-08-06 | `data/manual-download/MBB/MBB_Baocaotaichinh_6T_2026_Soatxet_Hopnhat.pdf` · N document 7, pp10–13 · H balance 2026-06-30/variant 1, P&L 2026-YTD2/variant 0 | Issuer reviewed consolidated · retained table extraction candidate |
| Q1 2026 | 2026-04-28 | M04 `as_of_facts`, issuer Q1 pp/notes 6/22 per retained freeze | Exact retained workpaper operands only; underlying capture not in M04 |
| Q3 / 9M 2026 | 2026-10-30 | Q pp3–6,31,33–34,45,60; MAP `financialMapping` | Scoped transcription / retained public research; no blanket admission |
| TTM to Q3 | 2026-10-30 (latest operand) | FY25 as originally reported + 9M26 − 9M25 comparable columns Q p6 | DERIVED; verify reclassifications before cross-period use |

A1. Income statement. **FACT**, group totals except NCI and parent profit, with signs as presented. Q3 quarter denotes the July–September consolidated flow. The word “quarter” here does not indicate standalone legal-entity accounting. Net non-interest income, effective tax rate and CIR are **DERIVED** as operating income − NII, −tax/PBT, and −Opex/operating income respectively. Q1 lacks a retained issuer-qualified group P&L in the workpaper used here; provider values with undeclared unit and scope are omitted.
| Period | NII | Op. income | Net non-i.† | Opex | PPOP | Credit prov. | PBT | Tax | PAT | NCI | Parent PAT | Tax %† | CIR %† |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| FY22 | 36,023.122 | 45,592.625 | 9,569.503 | -14,815.628 | 30,776.997 | -8,047.677 | 22,729.320 | -4,574.135 | 18,155.185 | 672.450 | 17,482.735 | 20.124 | 32.496 |
| FY23 | 38,683.848 | 47,306.062 | 8,622.214 | -14,912.941 | 32,393.121 | -6,087.032 | 26,306.089 | -5,252.297 | 21,053.792 | 377.004 | 20,676.788 | 19.966 | 31.524 |
| FY24 | 41,152.219 | 55,413.222 | 14,261.003 | -17,007.250 | 38,405.972 | -9,576.644 | 28,829.328 | -5,878.064 | 22,951.264 | 317.507 | 22,633.757 | 20.389 | 30.692 |
| FY25 | 51,610.117 | 67,693.015 | 16,082.898 | -19,681.153 | 48,011.862 | -13,743.504 | 34,268.358 | -6,885.380 | 27,382.978 | 604.039 | 26,778.939 | 20.093 | 29.074 |
| H1 2026 | 31,806.771 | 37,864.520 | 6,057.749 | -9,974.361 | 27,890.159 | -7,701.901 | 20,188.258 | -4,040.065 | 16,148.193 | 403.618 | 15,744.575 | 20.012 | 26.342 |
| Q1 2026 | MISSING | MISSING | MISSING | MISSING | MISSING | MISSING | MISSING | MISSING | MISSING | MISSING | 7,515.513 | MISSING | MISSING |
| Q3 quarter | 17,835.974 | 21,091.443 | 3,255.469 | -5,520.053 | 15,571.390 | -5,241.290 | 10,330.100 | -2,078.227 | 8,251.873 | 212.376 | 8,039.497 | 20.118 | 26.172 |
| 9M26 | 49,642.745 | 58,955.963 | 9,313.218 | -15,494.414 | 43,461.549 | -12,943.191 | 30,518.358 | -6,118.292 | 24,400.066 | 615.994 | 23,784.072 | 20.048 | 26.281 |
| 9M25 comparable | 37,054.825 | 48,165.069 | 11,110.244 | -13,451.694 | 34,713.375 | -11,574.139 | 23,139.236 | -4,659.210 | 18,480.026 | 463.657 | 18,016.369 | 20.136 | 27.928 |
| TTM Sep26 | 64,198.037 | 78,483.909 | 14,285.872 | -21,723.873 | 56,760.036 | -15,112.556 | 41,647.480 | -8,344.462 | 33,303.018 | 756.376 | 32,546.642 | 20.036 | 27.679 |

A2. Period-end balance sheet, group **FACT** unless marked. Net loan = gross loan less customer-loan allowance (Q3 derived). Common equity belongs to parent shareholders and equals group equity less NCI. “SBV deposits” is a disclosed balance, not a regulatory liquid asset measure. Government/SBV and entrusted liabilities are shown as accounting captions. A complete interest-bearing residual is MISSING because their pricing and other liability components were not qualified.
| As of | Total assets | Gross loans | Net loans | SBV deposits | Interbank funding | Deposits | Debt paper | Gov/SBV debt | Entrusted | Group equity | NCI equity | Common equity† | Undist. profit |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| FY22 | 728,532.373 | 460,574.482 | 448,598.622 | 39,654.541 | 65,116.779 | 443,605.638 | 96,578.125 | 31.788 | 2,002.722 | 79,613.219 | 3,664.125 | 75,949.094 | 19,063.767 |
| FY23 | 944,953.640 | 611,048.830 | 599,579.267 | 66,321.652 | 99,810.466 | 567,532.577 | 126,463.110 | 8.738 | 2,799.863 | 96,711.159 | 3,973.110 | 92,738.049 | 25,559.753 |
| FY24 | 1,128,801.062 | 776,657.846 | 765,047.985 | 29,825.253 | 110,169.585 | 714,154.479 | 128,964.033 | 8,156.285 | 2,793.453 | 117,059.581 | 4,910.880 | 112,148.701 | 40,718.224 |
| FY25 | 1,615,763.927 | 1,084,019.370 | 1,070,868.777 | 68,494.426 | 248,017.489 | 921,368.132 | 187,236.104 | 47,474.800 | 3,912.833 | 142,022.525 | 5,886.495 | 136,136.030 | 32,577.391 |
| H1 2026 | 1,733,012.662 | 1,227,554.477 | 1,210,891.596 | 27,417.370 | 285,608.719 | 963,815.357 | 233,503.962 | 22,574.102 | 2,287.529 | 156,762.644 | 7,425.661 | 149,336.983 | 40,020.849 |
| Q1 2026 | MISSING | 1,120,562.481 | MISSING | MISSING | MISSING | 905,918.332 | 208,816.453 | MISSING | MISSING | 149,745.325 | 6,161.107 | 143,584.218 | MISSING |
| Q3 2026 | 1,837,857.452 | 1,288,128.443 | 1,269,946.556 | 15,822.936 | 265,848.000 | 993,988.042 | 302,399.200 | MISSING | MISSING | 164,141.608 | 7,124.845 | 157,016.763 | MISSING |

A3. **DERIVED** average equity = (opening + closing parent common equity)/2. ROE below is the observed-period parent profit / that average, with no annualization. Annual FY23–FY25 rates are the retained calculated ROE series (E01 calls it historical reported ROE; the exact WP04 formula uses audited common book and parent earnings). Exact separate bank publication ROE series is not substituted. Ending share counts are case/accounting basis as cited; BVPS = common equity × 10⁹ / ending shares. FY22–FY24 exact circulating shares come from N doc14 p62, doc8 p65 and doc11 p71. H1 exact circulating count is N doc7 p73. These are ending shares, not weighted-average EPS inputs.
| Period | Opening common | Closing common | Average common | Parent flow | Period ROE % | Ending shares | BVPS VND |
| --- | --- | --- | --- | --- | --- | --- | --- |
| FY22 | MISSING | 75,949.094 | MISSING | 17,482.735 | MISSING | 4533986133 | 16,751.064 |
| FY23 | 75,949.094 | 92,738.049 | 84,343.572 | 20,676.788 | 24.515 | 5214084052 | 17,786.067 |
| FY24 | 92,738.049 | 112,148.701 | 102,443.375 | 22,633.757 | 22.094 | 5306324052 | 21,134.914 |
| FY25 | 112,148.701 | 136,136.030 | 124,142.366 | 26,778.939 | 21.571 | 8054999909 | 16,900.811 |
| Q1 2026 | 136,136.030 | 143,584.218 | 139,860.124 | 7,515.513 | 5.374 | 8054999909 | 17,825.477 |
| H1 2026 | 136,136.030 | 149,336.983 | 142,736.506 | 15,744.575 | 11.031 | 8054999909 | 18,539.663 |
| 9M26 | 136,136.030 | 157,016.763 | 146,576.396 | 23,784.072 | 16.226 | 10068749885 | 15,594.465 |
| TTM Sep26 | MISSING | 157,016.763 | MISSING | 32,546.642 | MISSING | 10068749885 | 15,594.465 |

FY2025 **DERIVED normalization alternatives**: E01 25,692.554 central and 22,762.391 adverse; WP04 normalized ROE 20.6960% / 18.3357% on average common equity 124,142.3655. Original adjustment reconstruction: audited parent earnings 26,778.939 less net adjustments 1,086.385 / 4,016.548 respectively (differences, not a fresh attribution). March M03 separately models 24,912.720–26,778.939, i.e. 26,778.939 less 1,866.219 prior-year welfare appropriation sensitivity versus no subtraction. These definitions are not interchangeable. E01 divides normalized earnings by September book 157,016.763 to obtain 16.363% / 14.497%. Retained normalized FY22–FY24 / interim series MISSING. TCBS p6/p10 Q3 NIM 4.20%, asset yield 8.80% and annualized reported credit cost 1.70% are dated broker observations (2026-11-09); E01 uses **ASSUMPTION** 4.00% NIM for scale inference (rounded 9M NII 49,643 × 4/3 ÷ 4% = 1,654,766.667). Other comparable NIM periods MISSING from the selected anchors. Sources `outputs/vn30-rollout/acceptance/mbb-2026-11-30/MBB_CAMPAIGN_V2_ECONOMIC_WORKPAPERS_04.json` `workpapers.BQ-EQ.calculations`; M03, E §E01 and `sourceIndex.TCBS`.

Q1 provider cross-check, deliberately separate from issuer-qualified inputs. Source data/manual-extracted-api/MBB.json, reports/<report>/periods/2026-Q1/variants/0/groups. Retained CafeF GetReportDetail capture 2026-10-19; underlying issuer Q1 public date 2026-04-28, CafeF first publication date MISSING. Provider scope and unit metadata are undeclared. VND scale below is inferred only for these rows because matching parent earnings/deposits/debt paper corroborate the same normalization as M04. Attribution corresponds to the row label and is a reference candidate, not independent issuer verification. Expense sign below is the provider display magnitude.
| Provider caption | VND bn at inferred scale | Relative JSON locator | Period |
| --- | --- | --- | --- |
| I. Thu nhập lãi thuần | 14,913.117 | ket-qua-kinh-doanh/groups/0/rows/2 | FY-independent Q1 flow |
| Tổng thu nhập hoạt động | 17,430.206 | ket-qua-kinh-doanh/groups/0/rows/13 | FY-independent Q1 flow |
| VIII. Chi phí hoạt động | 4,347.002 | ket-qua-kinh-doanh/groups/0/rows/14 | FY-independent Q1 flow |
| IX. Lợi nhuận thuần từ hoạt động kinh doanh trước chi phí dự phòng rủi ro tín dụng | 13,083.204 | ket-qua-kinh-doanh/groups/0/rows/16 | FY-independent Q1 flow |
| X. Chi phí dự phòng rủi ro tín dụng | 3,454.818 | ket-qua-kinh-doanh/groups/0/rows/17 | FY-independent Q1 flow |
| XI. Tổng lợi nhuận trước thuế | 9,628.386 | ket-qua-kinh-doanh/groups/0/rows/18 | FY-independent Q1 flow |
| XII. Chi phí thuế TNDN | 1,925.666 | ket-qua-kinh-doanh/groups/0/rows/21 | FY-independent Q1 flow |
| XIII. Lợi nhuận sau thuế | 7,702.720 | ket-qua-kinh-doanh/groups/0/rows/22 | FY-independent Q1 flow |
| XIV. Lợi ích của cổ đông thiểu số | 187.207 | ket-qua-kinh-doanh/groups/0/rows/23 | FY-independent Q1 flow |
| XV. Lợi nhuận sau thuế của cổ đông của Ngân hàng mẹ | 7,515.513 | ket-qua-kinh-doanh/groups/0/rows/24 | FY-independent Q1 flow |
| II. Tiền gửi tại NHNN | 15,156.039 | can-doi-ke-toan/groups/0/rows/1 | 31 Mar balance |
| 1. Cho vay và cho thuê tài chính khách hàng | 1,120,562.481 | can-doi-ke-toan/groups/0/rows/11 | 31 Mar balance |
| 2. Dự phòng rủi ro cho vay và cho thuê tài chính khách hàng | -14,710.330 | can-doi-ke-toan/groups/0/rows/12 | 31 Mar balance |
| TỔNG TÀI SẢN | 1,611,222.764 | can-doi-ke-toan/groups/0/rows/46 | 31 Mar balance |
| III. Tiền gửi của khách hàng | 905,918.332 | can-doi-ke-toan/groups/1/rows/7 | 31 Mar balance |
| VI. Phát hành giấy tờ có giá | 208,816.453 | can-doi-ke-toan/groups/1/rows/10 | 31 Mar balance |
| IX.Lợi ích của cổ đông thiểu số | 6,161.107 | can-doi-ke-toan/groups/1/rows/28 | 31 Mar balance |

These candidates indicate a provider provision total distinct from the issuer-backed loan-only charge in C2, and an allowance display that is not adopted as the missing issuer movement close. In particular code-table zeros should not be converted into proof that wholesale loans, recoveries or other items were zero. No admission changes.

Exact FY25 normalization bridge from `docs/fundamental-data-engine/scoring-dataset-acceptance/2026-11-04/earnings-normalization-v4/issuers/MBB.json` (dated decision 2026-11-04; issuer historical operands public earlier). Classification CONDITIONAL_ADJUSTED_FY2025_NOT_ACCEPTED_SUSTAINABLE_EARNINGS. Full adverse common incidence and zero immediate tax benefit are assumptions. For BASE, 2025 recovery 4,141.692 replaced by mean (2,451.560 + 4,141.692)/2 = 3,296.626; minus 845.066. Disposal gain 115.008 and unrelated operating provision reversal 126.311 together contribute −241.319. The stable customer-loan provision contributes zero adjustment. BEAR applies its own retained higher loan charge and lower recovery proxy; figures below are exact retained deltas.
| Case | Loan charge delta | Recovery delta | Other delta | Reported parent | Conditional adjusted | Scope |
| --- | --- | --- | --- | --- | --- | --- |
| BEAR | -2,106.006 | -1,669.222 | -241.319 | 26,778.939 | 22,762.391 | Conditional common economic incidence |
| BASE | 0.000 | -845.066 | -241.319 | 26,778.939 | 25,692.554 | Conditional common economic incidence |
| BULL | 0.000 | -515.403 | -241.319 | 26,778.939 | 26,022.217 | Conditional common economic incidence |

TTM repeated-FY adjustment sensitivity is 32,546.642 − 1,086.385 = 31,460.257. This repeats the FY adjustment only as a sensitivity, with no recurrence proof. Source `outputs/vn30-rollout/acceptance/mbb-2026-11-30/MBB_CAMPAIGN_V2_EARNINGS_FUNDING_SENSITIVITY.json`.

| Historical liquid accounting proxy | Cash and equivalents | Source · FACT |
| --- | --- | --- |
| FY22 | 68,223.912 | N doc14 p15 |
| FY23 | 109,095.118 | N doc8 p15 |
| FY24 | 97,040.273 | N doc9 p15 |
| FY25 | 239,259.989 | N doc11 p15 |
| H1 2026 | 187,350.187 | N doc7 p15 |
| Q3 2026 | 179,545.079 | Q p8 |

Cash equivalents follow the issuer cash-flow definition, not regulatory HQLA or unrestricted buffer. FY22 opening common equity = 62,486.023 − 2,911.188 = 59,574.835 (N doc14 p11 comparative), average 67,761.965, reported parent profit 17,482.735, calculated ROE 25.80%.

## B. Regulatory capital and funded growth

### B1. Basel Pillar 3 regulatory perimeter
Issuer Pillar 3 **FACT** table. First row in each year is regulatory consolidated and the second is standalone. Insurers can be excluded from regulatory consolidation. Group financial-statement equity is a different population. Dates are retained disclosure-cover or signature day. Operational and market columns are capital requirements, not RWA. Multiply by 12.5 only for a DERIVED RWA equivalent. Exact CET1 and CET1 ratio are MISSING in these summary tables. All 2022–2025 figures precede cutoff; no historical ratio represents September or November capital.
| 31 Dec | Disclosure | N doc/pages | Scope | Reg. capital | Tier 1 | Tier 2 | Deductions | Credit RWA | Counterparty RWA | Op cap req. | Mkt cap req. | Total RWA | Tier 1 % | CAR % |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 2022 | 2023-02-17 | 1 pp2–3 | Consol. | 84,617.748 | 73,578.039 | 14,110.949 | 3,071.240 | 647,672.875 | 1,993.721 | 6,138.291 | 594.951 | 733,832.117 | 10.030 | 11.530 |
| 2022 | 2023-02-17 | 1 pp2–3 | Standalone | 78,672.404 | 71,930.958 | 11,573.939 | 4,832.493 | 623,659.254 | 2,031.067 | 4,939.947 | 365.012 | 692,002.308 | 10.390 | 11.370 |
| 2023 | 2024-03-06 | 6 pp4–5 | Consol. | 99,130.305 | 89,534.456 | 14,364.406 | 4,768.557 | 781,547.558 | 3,781.869 | 7,368.096 | 3,550.314 | 921,809.552 | 9.710 | 10.750 |
| 2023 | 2024-03-06 | 6 pp4–5 | Standalone | 93,322.786 | 88,428.385 | 11,583.284 | 6,688.883 | 745,695.552 | 3,794.506 | 6,032.880 | 3,467.389 | 868,243.428 | 10.180 | 10.750 |
| 2024 | 2025-06-02 | 2 pp13–14 | Consol. | 126,802.913 | 108,711.728 | 23,590.979 | 5,499.794 | 956,434.796 | 2,742.511 | 8,539.171 | 968.679 | 1,078,025.440 | 10.080 | 11.760 |
| 2024 | 2025-06-02 | 2 pp13–14 | Standalone | 118,817.208 | 106,589.538 | 19,754.572 | 7,526.902 | 909,273.126 | 2,742.765 | 7,169.833 | 857.772 | 1,012,360.947 | 10.530 | 11.740 |
| 2025 | 2026-05-26 | 16 pp13–14 | Consol. | 157,901.461 | 132,483.064 | 32,399.732 | 6,981.335 | 1,300,653.222 | 2,803.367 | 9,766.372 | 574.117 | 1,432,712.699 | 9.250 | 11.020 |
| 2025 | 2026-05-26 | 16 pp13–14 | Standalone | 149,487.072 | 129,750.109 | 27,507.173 | 7,770.210 | 1,232,906.010 | 2,801.090 | 8,310.544 | 469.647 | 1,345,459.482 | 9.640 | 11.110 |

Pillar 3 document filenames (repository-relative): 1 `data/manual-download/MBB/MBB_BaocaoTyleAnToanVon_2022.pdf`; 6 `data/manual-download/MBB/MBB_BaocaoTyleAnToanVon_2023.pdf`; 2 `data/manual-download/MBB/MBB_BaocaoTyleAnToanVon_2024.pdf`; 16 `data/manual-download/MBB/2026-10-29-owner-retry/MBB_BaocaoTyleAnToanVon_2025.PDF`. Existing research selected FY25 11.02% and RWA 1,432,712.699 for dated stress only. **FACT** actual reported regulatory capital 157,901.461 differs from **DERIVED** 157,884.939 = rounded 11.02% × RWA; stress uses the latter, difference 16.522. The retained Basel screen is 8%; 10% is an **ASSUMPTION** planning screen, no verified numerical management target.

June 2026 consolidated CAR/CET1 formal admission remains deferred. The August prospectus 10.73% observation is as of **31 March**, while the newer standalone disclosure is a different population. A document explicitly binding June consolidated CAR or a qualifying June CET1 measure to a matching regulatory numerator, denominator, consolidation perimeter and date remains missing. Current regulatory capital, CET1 and RWA are likewise MISSING. Sources `outputs/vn30-rollout/acceptance/mbb-2026-11-30/executions/MBB/exec-5beaa13bb778eacff9c33ee5/MBB_RESEARCH_CORPORATE_ACTIONS_03.json` `formalJuneCAR`; `docs/fundamental-data-engine/evidence/2026-10-19-mbb-car-publication-followup/MBB_CAR_FOLLOWUP.json`.

Reference-only interim CAR observations, deliberately outside the verified annual table. Issuer August 2026 prospectus physical p98 Table 42 with footnote, publicly available 2026-08-06, observes **10.73% as at 2026-03-31**; it must not be read as June. Regulatory component amounts and a matched numerator/denominator are not provided in that retained extract. SSI p3 and TPS pp3/18 each cite **10.7% at June 2026** but consolidation scope and issuer original are unconfirmed; first public dates are MISSING in the follow-up trace. None is used as consolidated June CAR. Source `outputs/vn30-rollout/acceptance/mbb-2026-11-30/executions/MBB/exec-5beaa13bb778eacff9c33ee5/MBB_RESEARCH_EVIDENCE_CONSOLIDATED_02.json` selectedEvidence.Prospectus; `docs/fundamental-data-engine/evidence/2026-10-19-mbb-car-publication-followup/MBB_CAR_FOLLOWUP.json` referenceOnly.

### B2. Capital generation and B3. Funding capacity

Standalone distributability and group common-equity retention are distinct. FY25 parent-bank standalone PAT 27,329.888, July 2026 cash distribution 8,054.999909, implied payout 29.4732% and residual 19,274.888091 **before** other appropriations. FY25 cash paid 1,830.682 is a payment-period observation (group cash evidence), not the July 2026 entitlement. FY25 economic normalization uses the E01/WP04/M03 treatments above. Regulatory capital increased 14,512.557 in FY23, 27,672.608 in FY24 and 31,098.548 in FY25 (reported regulatory capital closing − opening); parent common book increased 16,788.955 / 19,410.652 / 23,987.329. A line-by-line bridge from booked/retained profits to eligible regulatory capital is MISSING. Statutory reserves are accounting fund balances in the retained balance sheets. No unverified reserve release or distribution capacity is assumed. Source `outputs/vn30-rollout/acceptance/mbb-2026-11-30/MBB_CAMPAIGN_V2_ECONOMIC_WORKPAPERS_05.json` `workpapers.CA-DIST` and `sourceLocatorAndPrecisionSupplement`, N doc0 p13 and doc13 p57, Basel tables above.

Funding changes below are DERIVED from A2. FY changes are YoY, interim changes compare start of year. Accounting L/D = gross customer loans / customer deposits. Rate labels do not imply current regulatory LDR, HQLA or statutory liquidity compliance.
| As of | Loan growth % | Deposit growth % | Interbank growth % | Debt paper growth % | Accounting L/D % |
| --- | --- | --- | --- | --- | --- |
| FY23 | 32.671 | 27.936 | 53.279 | 30.944 | 107.668 |
| FY24 | 27.102 | 25.835 | 10.379 | 1.978 | 108.752 |
| FY25 | 39.575 | 29.015 | 125.123 | 45.185 | 117.653 |
| Q1 2026 | 3.371 | -1.677 | MISSING | 11.526 | 123.694 |
| H1 2026 | 13.241 | 4.607 | 15.157 | 24.711 | 127.364 |
| Q3 2026 | 18.829 | 7.882 | 7.189 | 61.507 | 129.592 |

Q3 wholesale funding proxy = E03 **568,226.529**; MAP accounting sum is **568,247.200** = 265,848.000 interbank + 302,399.200 debt paper. The proxy is lower by 20.671; no reconciling source for the difference is identified in E03. Deposit balance 993,988.042. Broker blended Q3 cost 5.10%, cited 2026-11-09 TCBS. Bank funding concentrations and longer tenor-specific marginal curves are MISSING. Shinhan 2026-02-04 p2 CASA 37.8% is a dated broker observation with the underlying measurement date unverified in the retained anchor. No current November CASA observation is inferred. TCBS headline 9M/annual cash balances do not supply a separately observed deposit or wholesale rate. Scenario estimates below distinguish those two rates.
| Scenario | Deposit rate % (assumed) | Wholesale rate % (assumed) | Implied historic wholesale %† | Year-1 modeled total rate %‡ |
| --- | --- | --- | --- | --- |
| central | 4.350 | 6.200 | 6.412 | 5.007 |
| conservative | 4.450 | 6.400 | 6.237 | 5.146 |
| downside | 4.600 | 6.900 | 5.975 | 5.426 |
| upside | 4.300 | 6.000 | 6.499 | 4.907 |

† Inverts 5.10% × (deposit + wholesale proxy) − deposit cost × deposits, divided by wholesale proxy. ‡ Interest expense divided by average deposits plus average modeled wholesale; J `jointScenarios.<case>.yearChecks[0]`. These are ESTIMATE/FORECAST diagnostics. The unmodeled liability perimeter is neither free funding nor a known zero. Maturity table Q p60 (availability 2026-10-30) gives 0–1m assets/liabilities 371,626.954 / 428,739.478 and gap −57,112.524; 1–3m 241,824.072 / 279,670.192 and gap −37,846.120; 3–12m 516,407.486 / 553,576.715 and gap −37,169.229. **DERIVED** 3m gap −94,958.644; 12m −132,127.873; 5% withdrawal scenario 49,699.402 worsens 3m gap to −144,658.046. Table excludes overdue and does not prove drawable funding or statutory LDR. Sources MAP `financialMapping.maturity.*`, WP04 FH-LIQ/FH-STRESS, E03, J G01/G03.

Issuer FY2025 equity movement detail, N doc11 pp69–71 (FACT, consolidated report, attributable components where stated). Common opening closing 112,148.701 → 136,136.030. FY25 earnings 26,778.939 parent and 604.039 NCI; transfers to capital reserves/funds 2,222.109 + 2,238.175 + 556.625 = 5,016.909 move within equity; welfare/bonus appropriation 1,866.219 parent and 21.316 NCI; cash dividends 1,830.682 parent plus 241.910 NCI; issuance for stock dividends 27,486.758 transferred within equity, not cash proceeds. FY24 report compares cash distributions 2,643.542 parent and 162.709 NCI; audited FY2025 notes show FY24 welfare 1,663.858 parent and 20.960 NCI. FY26 interim cash flow Q p8 lists gross funding receipts 14,600.000 and long-term instruments/payments 8,199.563 in its combined financing captions, not an audited capital eligibility bridge by instrument; 9M consolidated cash dividends 8,557.134 (includes externally held subsidiary equity amounts, no all-parent attribution inferred). July parent payout record date 10 July and payment from 17 July, completed by H1 reviewed publication (N doc7 p73).

### B4. Capital actions and dilution

| Event and date | Shares / price / proceeds | Basis and existing status | Source |
| --- | --- | --- | --- |
| FY22 distribution; FY22 audited cover Mar 17 2023 | 20% share dividend; capitalized 7,556.643 | Issuer FY22 note 27.3, historical stock distribution; the 35% comparison belongs to FY21 | N doc14 p62 |
| FY25 stock dividend first / second result | 795,948,607 at 15%; 1,952,727,250 at 32%; ending issued counts 6,102,272,659 then 8,054,999,909 | Jan 13 report/Jan 17 SSC and Aug 20 report/Aug 26 SSC. Retained FY25 audit public Mar 10 2026. Noncash capital increase | N doc11 p71 |
| FY25 ordinary basis, 31 Dec (10 Mar disclosure) | 8,054,999,909; charter VND 80,549.999bn as rounded in FS | Issuer FY25/Q3 comparative; exact ordinary share basis distinct from EPS weighted-average | Q p45; N doc11 p11 |
| 2026 AGM capital plan, 18 Apr / published 20 Apr | 805,499,990 modeled rights at VND 10,000; 1,208,249,986 stock dividend in retained model; 200,000,000 private placement plan | Known terms, not completion as of April; model cases distinguish subscribing vs lapsing rights | M04; April freeze rights ref, VSDC notice 198851, Aug 4 |
| Rights issue completed in September, 23 Sep transaction benchmark | 805,499,990 issued; 793,260,206 originally exercised; 12,239,784 reallocated; gross 8,054.999900; fee 0.591500; net 8,054.408400 | Issuer completion 1373 and retained CA-DIL bounded research. At allocation, reallocated shares cannot be treated as a separate new issue. ~8% non-participating voting dilution; market-price transfer proxy 122.398 to 183.597 | MBB_RIGHTS_OFFER_COMPLETION_1373.pdf; WP05 CA-DIL; event cross-check Sept 23 |
| Stock dividend / September ending basis, Oct VSDC corroboration | 1,208,249,986 stock dividend; 10,068,749,885 ending issued/circulating; FY25 + rights + stock dividend = ending shares | Q3 note 22 and October 21 publication, October 20 registration reference. Stock dividend is noncash, pro rata. Separate trading start and individual entitlement date not verified here | Q p45; VSDC 201585; `outputs/vn30-rollout/acceptance/mbb-2026-11-30/executions/MBB/exec-b36004593f4111436477fa3b/MBB_NOV30_RETROSPECTIVE_SHARE_BASIS.json` |
| November private placement resolution and SCIC signing | 200,000,000 planned at VND 15,090 → 3,018.000 gross conditional; SCIC signed for 32,000,000 → 482.880 conditional gross | 10 Nov board, available 12 Nov; SCIC signed Nov 25. Neither amount booked as cutoff proceeds; this evidence alone does not establish completed entitlement | 98/NQ-MB-HĐQT; `outputs/vn30-rollout/acceptance/mbb-2026-11-30/executions/MBB/exec-5beaa13bb778eacff9c33ee5/MBB_RESEARCH_CORPORATE_ACTIONS_03.json` |
| December result — POST-CUTOFF | 199,880,715 paid; 119,285 cancelled; VND 15,090; gross 3,016.199989350, fees 0.550, net 3,015.649989350; expected 10,268,630,600 post shares | Completed/effective Dec 7, disclosed Dec 8. Five-year restriction from Dec 7. Used to corroborate Nov share basis in hindsight. Registration, individual payment and trading eligibility dates remain null | 1626/MB-HĐQT and 1620/QĐ-MB-HĐQT; `outputs/vn30-rollout/acceptance/mbb-2026-11-30/executions/MBB/exec-b36004593f4111436477fa3b/MBB_PRIVATE_PLACEMENT_COMPLETION.json` |
| ESOP / other uncovered events | MISSING exact separately issued ESOP shares at this cutoff | Reallocated rights shares include an employee-allocation channel in retained analysis, which does not demonstrate a standalone ESOP issuance. Treasury/negative event coverage is bounded. | WP05 CA-DIL counterevidence; retained S4 review |

| Post-cutoff investor | Planned shares | Paid shares | Paid VND bn |
| --- | --- | --- | --- |
| Tập đoàn Công nghiệp – Viễn thông Quân đội (Viettel) | 27000000 | 27000000 | 407.430 |
| Tổng công ty Đầu tư và Kinh doanh vốn Nhà nước (SCIC) | 32000000 | 32000000 | 482.880 |
| Tổng công ty Xây dựng Trường Sơn | 50000000 | 50000000 | 754.500 |
| Tổng công ty Đông Bắc | 20000000 | 19880715 | 300.000 |
| Công ty Đầu tư Tài chính Nhà nước Thành phố Hồ Chí Minh (HFIC) | 25000000 | 25000000 | 377.250 |
| Ngân hàng TMCP Ngoại thương Việt Nam (Vietcombank) | 46000000 | 46000000 | 694.140 |

November raw close VND 18,300 and 10,068,749,885 shares are qualified for isolated retrospective research. Observation history, original cutoff-public availability and formal production admission remain distinct. The scenario financing in E06/E07 and the actual December issuance are separate. Do not apply December proceeds or the expected denominator to November valuation. Market share status source `outputs/vn30-rollout/acceptance/mbb-2026-11-30/executions/MBB/exec-b36004593f4111436477fa3b/MBB_NOV30_RETROSPECTIVE_SHARE_BASIS.json`.

## C. Credit loss and impairment

### C1. Asset quality

Group regulatory loan classification notes and financial-report gross balances are used within the stated financial-statement perimeter. G1 below excludes securities margin/advances displayed separately where the note provides that split; G3+G4+G5 = NPL. Coverage = exact general + specific reserve / NPL. The rounded broker Group 2 and allowance coverage are shown separately from issuer balances. All dated disclosures use A source dates. Amounts in this table are FACT except NPL sum and percentages (DERIVED), and Q3 estimated G2 as marked.
| Period | Gross | G1 ex MBS | G2 | G3 | G4 | G5 | MBS G1 | NPL† | NPL %† | General | Specific | Allowance† | Coverage %† | Source |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| FY22 | 460,574.482 | 443,974.756 | 7,808.932 | 1,517.212 | 1,220.770 | 2,293.312 | 3,759.500 | 5,031.294 | 1.092 | 3,400.915 | 8,574.945 | 11,975.860 | 238.027 | N doc14 pp45,47; doc8 pp47,49 comparable |
| FY23 | 611,048.830 | 578,107.822 | 13,917.867 | 3,210.741 | 3,704.226 | 2,889.691 | 9,218.483 | 9,804.658 | 1.605 | 4,551.746 | 6,917.817 | 11,469.563 | 116.981 | N doc8 pp47,49 |
| FY24 | 776,657.846 | 741,581.903 | 12,196.782 | 3,379.646 | 4,599.274 | 4,606.512 | 10,293.729 | 12,585.432 | 1.620 | 5,795.573 | 5,814.288 | 11,609.861 | 92.248 | N doc9 pp50,52 |
| FY25 | 1,084,019.370 | 1,044,741.249 | 10,210.040 | 3,276.216 | 4,330.016 | 6,421.264 | 15,040.585 | 14,027.496 | 1.294 | 8,098.145 | 5,052.448 | 13,150.593 | 93.749 | N doc11 pp51,53 |
| H1 2026 | 1,227,554.477 | 1,180,939.478 | 11,989.743 | 4,622.128 | 4,428.065 | 8,747.009 | 16,828.054 | 17,797.202 | 1.450 | 9,156.802 | 7,506.079 | 16,662.881 | 93.626 | N doc7 pp53,55 |
| Q3 2026 | 1,288,128.443 | MISSING | MISSING | 7,230.947 | 4,778.315 | 9,465.064 | 16,695.619 | 21,474.326 | 1.667 | 9,605.732 | 8,576.155 | 18,181.887 | 84.668 | MAP Q pp31,34; E06 rounded G2 sensitivity 17,003.295 (1.32% × gross); T04 rounded stock 17,014 |

September real estate business exposure **179,755.906** (13.955% of 1,288,128.443 group gross; DERIVED). Bank loans excluding MBS **1,271,432.824**, MBS **16,695.619**. T04 reported NPL 21,474, allowance 18,182 and watchlist 17,014 are rounded; issuer-scoped NPL cohorts sum **21,474.326**, reserve **18,181.887**. E06 broker proxy NPL **21,511.745** uses 1.67% × loan denominator and proxy allowance **18,213.994** uses 84.67% × proxy NPL. Keep these populations apart. Q3 sequential broker diagnostics NPL +22bp and Group 2 +34bp. Construction, restructuring vintage, VAMC, exact Q3 G1/G2 and contingent credit-exposure EAD cannot be verified from the selected normalized bindings; no zero substituted. Year-end FY25 off-book written-off principal 31,781.257 vs FY24 25,563.790 is a **stock** in the FY25 annual report, physically p176 as retained by T04, not current NPL or write-off flow. Sources MAP, Q pp12/31/33/34 as applicable; T04 and E06.

Q p5 commitments, FACT group nominal notional, 30 Sep 2026 vs 31 Dec 2025 (public 30 Oct). Loan guarantees 2,232.092 / 1,684.717; FX notional 741,843.792 / 618,888.427 (includes swaps); letters of credit 80,667.381 / 59,728.018; other guarantees 238,231.032 / 190,317.517; other commitments 114,669.741 / 127,878.633. These are off-balance-sheet reported nominal categories, not funded credit balance or regulatory EAD and not summed into gross customer loans.

### C2. Allowance and recovery bridge

Use loan allowance charge rather than total group P&L credit provision in this bridge. Positive “used” is subtracted. Cash recoveries relate to older, not matched, vintages and are outside these allowance movements. Other combines explicitly identified audit adjustment, FX or other as indicated. Residual = closing − opening − charge + use − other. Net write-off proxy = use − recoveries, not a matched-vintage economic loss. Average gross = (opening + ending gross)/2. Row rates are percent of average gross loan stock. Annualization factors 1, 4 (Q1), 2 (H1), 4/3 (9M).
| Period | Open | Loan charge | Used | Other | Close | Residual | Recoveries | Use − recov.† | Avg gross† | Gross ann %† | Net ann %† | Charge ann %† | Source |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| FY22 | 8,757.684 | 7,873.697 | 4,412.070 | -243.451 | 11,975.860 | 0.000 | 1,648.266 | 2,763.804 | 412,064.630 | 1.071 | 0.671 | 1.911 | N doc8 p49; doc14 pp14,45,47; audit −241.610 and FX −1.841 |
| FY23 | 11,975.860 | 6,114.903 | 6,622.439 | 1.239 | 11,469.563 | 0.000 | 1,711.016 | 4,911.423 | 535,811.656 | 1.236 | 0.917 | 1.141 | N doc8 pp14,47,49; other +0.458, FX +0.781 |
| FY24 | 11,469.563 | 9,534.768 | 9,396.915 | 2.445 | 11,609.861 | 0.000 | 2,451.560 | 6,945.355 | 693,853.338 | 1.354 | 1.001 | 1.374 | N doc9 pp14,50,52; FX +2.445 |
| FY25 | 11,609.861 | 13,690.356 | 12,185.137 | 35.513 | 13,150.593 | 0.000 | 4,141.692 | 8,043.445 | 930,338.608 | 1.310 | 0.865 | 1.472 | N doc11 pp14,51,53; audit +32.498 and FX +3.015 |
| Q1 2026 | 13,150.593 | 3,451.261 | 1,892.559 | MISSING | MISSING | MISSING | MISSING | MISSING | 1,102,290.926 | 0.687 | MISSING | 1.252 | M04 as_of_facts; closing/FX/cash collections not extracted from a bound issuer reconciliation |
| H1 2026 | 13,150.593 | 7,695.570 | 4,184.760 | 1.478 | 16,662.881 | 0.000 | 1,565.193 | 2,619.567 | 1,155,786.924 | 0.724 | 0.453 | 1.332 | N doc7 pp14,53,55; FX +1.478 |
| 9M 2026 | 13,150.593 | MISSING | 7,863.000 | MISSING | 18,181.887 | MISSING | 2,100.000 | 5,763.000 | 1,186,073.906 | 0.884 | 0.648 | MISSING | MAP Q pp3/34 closing. E06 VISC public 7,863 rounded. T04 Vietcap approx 2,100 recognized old-debt income, not audited cash. No matched issuer provision/FX bridge |

FY22–FY25 and H1 residuals reconcile at the precision shown. Q1, 9M residual is MISSING, not an assigned movement. Q3 quarter group provision **5,241.290** and 9M **12,943.191** are P&L expense categories and must not be substituted for the missing customer-loan allowance charge. For 9M close–open + reported use = **12,894.294**, an unallocated combined charge/other proxy from mixed precision, not issuer charge. The FY2023 group P&L credit provision **6,087.032** differs from customer-loan charge **6,114.903**, illustrating perimeter. Sources Q p6 and note blocks above.

### C3. Loss severity and recovery support

T04 `stockFlowNplFormationProxyTn` treats NPL stock changes plus reserve utilization as migration pressure indicators, not cohort transitions. The collateral policy (FY25 audited notes physical p26 per T04) describes collateral eligibility and recovery process, not secured cash realization timing or actual net LGD per loan vintage. Historical cash recoveries track previously written-off pools. Annual receipts and current NPL populations have not been matched. No verified series links G2 cures/defaults, restructuring, disposal proceeds and collateral vintages to the forecast loan book. A reserves-to-NPL gap is neither an incremental net impairment nor a fair value mark.

## D. Existing WP5 model operands

### D1. November integrated forecast · E `integratedScenarios.<case>`
All values below are **FORECAST** model outputs or **ASSUMPTION** inputs at the 2026-11-30 valuation cutoff; scenario adjudication remains sensitivity-grade, not native qualification. Actual opening gross loans 1,288,128.443, deposits 993,988.042, parent common book 157,016.763, November price 18,300 and retrospective shares 10,068,749,885. Starting wholesale 568,226.529 and earning assets 1,654,766.667 are modeled proxies. Tax rate 20% on positive pretax and minority share 2.5% of post-tax modeled profits. Dividend cash is conditional, distinct from the zero-credit return.
| Case | Deposit growth Y1–5 % | Wholesale growth % | Loan growth target % | Asset yield % | Credit cost % | Deposit/whls rates % | CIR % | Initial non-NII | Beta | Opening loss % |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| central | 10.64 / 9.00 / 7.50 / 6.00 / 5.00 | 3.00 / 3.00 / 3.00 / 2.50 / 2.00 | 10.00 / 8.50 / 7.00 / 5.80 / 5.00 | 8.50 / 8.35 / 8.20 / 8.00 / 7.85 | 1.50 / 1.50 / 1.45 / 1.45 / 1.40 | 4.35 / 6.20 | 27.500 | 10,000.000 | 0.900 | 0 |
| conservative | 7.88 / 7.00 / 6.00 / 5.00 / 4.50 | 2.00 / 2.00 / 2.00 / 2.00 / 2.00 | 6.50 / 6.00 / 5.50 / 5.00 / 4.50 | 8.10 / 8.00 / 7.90 / 7.80 / 7.70 | 1.80 / 1.70 / 1.60 / 1.60 / 1.60 | 4.45 / 6.40 | 29.000 | 9,600.000 | 1.150 | 1.000 |
| downside | 4.00 / 4.00 / 4.00 / 4.00 / 4.00 | 0.00 / 0.00 / 0.00 / 0.00 / 0.00 | 2.50 / 3.00 / 4.00 / 4.00 / 4.00 | 7.90 / 7.80 / 7.70 / 7.60 / 7.50 | 2.10 / 2.00 / 1.90 / 1.80 / 1.80 | 4.60 / 6.90 | 31.000 | 9,000.000 | 1.150 | 3.000 |
| upside | 13.00 / 11.50 / 9.50 / 7.50 / 6.00 | 7.00 / 6.00 / 5.00 / 4.00 / 3.00 | 13.00 / 11.50 / 9.50 / 7.50 / 6.00 | 8.80 / 8.70 / 8.50 / 8.30 / 8.10 | 1.30 / 1.30 / 1.30 / 1.30 / 1.30 | 4.30 / 6.00 | 27.000 | 11,100.000 | 0.900 | 0 |

Funding mechanics: closing deposits/wholesale = prior balance × (1 + respective growth). Funding capacity = changes in these two funded pools. Ending loans = min(target loans, opening loans + funding capacity). Earning assets increase by total funding capacity. Gross interest = average earning assets × asset yield; interest expense = average deposits × deposit rate + average wholesale × wholesale rate. NII = gross interest − interest expense. Non-NII = stipulated base × average earning assets / initial earning assets. PPOP = NII + non-NII − Opex; Opex = CIR × income. Provision = average loans × scenario credit cost. Common profit = (PBT − tax) × 97.5%. Book retention screen = opening common book × earnings-asset growth; conditional payout = max(0, min(29.47% × positive profit, profit − screen)). Retained profit = common profit − dividends. Book closes through clean surplus. This model uses an accounting leverage screen, not fully forecast regulatory RWA/CAR. NIM and BVPS shown with † are extra arithmetic reproductions from listed operands. JQ checks and issue caveats are in J G01–G10 and `jointScenarios`. No alternative approximate duration statistics have been inserted into the forecast.
#### Central

| Y | Loans | Loan gr % | Deposits | Dep gr % | Wholesale | Funding incr. | Earning assets | Gross interest | Interest exp. | NII | NIM† % | Non-NII | Opex | PPOP† | Prov. | CC % | PBT | Tax | NCI | Parent PAT |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 1 | 1,410,935.567 | 9.534 | 1,099,748.370 | 10.640 | 585,273.325 | 122,807.124 | 1,777,573.790 | 145,874.469 | 81,297.262 | 64,577.207 | 3.763 | 10,371.071 | 20,610.776 | 54,337.501 | 20,242.980 | 1.500 | 34,094.521 | 6,818.904 | 681.890 | 26,593.727 |
| 2 | 1,527,471.120 | 8.259 | 1,198,725.723 | 9.000 | 602,831.525 | 116,535.553 | 1,894,109.343 | 153,292.771 | 86,823.062 | 66,469.709 | 3.621 | 11,094.262 | 21,330.092 | 56,233.879 | 22,038.050 | 1.500 | 34,195.829 | 6,839.166 | 683.917 | 26,672.747 |
| 3 | 1,634,394.098 | 7.000 | 1,288,630.152 | 7.500 | 620,916.470 | 107,989.375 | 2,002,098.718 | 159,744.531 | 92,036.178 | 67,708.352 | 3.476 | 11,772.681 | 21,857.284 | 57,623.749 | 22,923.523 | 1.450 | 34,700.226 | 6,940.045 | 694.005 | 27,066.177 |
| 4 | 1,727,234.819 | 5.680 | 1,365,947.961 | 6.000 | 636,439.382 | 92,840.721 | 2,094,939.439 | 163,881.526 | 96,715.105 | 67,166.421 | 3.279 | 12,379.504 | 21,875.129 | 57,670.796 | 24,371.810 | 1.450 | 33,298.986 | 6,659.797 | 665.980 | 25,973.209 |
| 5 | 1,808,261.005 | 4.691 | 1,434,245.359 | 5.000 | 649,168.170 | 81,026.186 | 2,175,965.625 | 167,633.024 | 100,758.039 | 66,874.985 | 3.132 | 12,904.856 | 21,939.456 | 57,840.385 | 24,748.471 | 1.400 | 33,091.914 | 6,618.383 | 661.838 | 25,811.693 |

| Y | Opening common | Avg common | ROE avg % | ROE open % | Div. cash | Payout† % | Retained | Closing common | Book growth % | Shares | DPS | BVPS† VND | RI† |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 1 | 157,016.763 | 166,395.041 | 15.982 | 16.937 | 7,837.171 | 29.470 | 18,756.555 | 175,773.318 | 11.946 | 10,068,749,885.000 | 778.366 | 17,457.313 | 11,488.714 |
| 2 | 175,773.318 | 185,179.463 | 14.404 | 15.175 | 7,860.458 | 29.470 | 18,812.288 | 194,585.607 | 10.703 | 10,068,749,885.000 | 780.679 | 19,325.697 | 9,763.353 |
| 3 | 194,585.607 | 204,130.494 | 13.259 | 13.910 | 7,976.402 | 29.470 | 19,089.774 | 213,675.381 | 9.810 | 10,068,749,885.000 | 792.194 | 21,221.640 | 8,347.041 |
| 4 | 213,675.381 | 222,834.833 | 11.656 | 12.155 | 7,654.305 | 29.470 | 18,318.904 | 231,994.285 | 8.573 | 10,068,749,885.000 | 760.204 | 23,041.022 | 5,417.637 |
| 5 | 231,994.285 | 241,096.779 | 10.706 | 11.126 | 7,606.706 | 29.470 | 18,204.987 | 250,199.272 | 7.847 | 10,068,749,885.000 | 755.477 | 24,849.090 | 3,493.843 |

#### Conservative

| Y | Loans | Loan gr % | Deposits | Dep gr % | Wholesale | Funding incr. | Earning assets | Gross interest | Interest exp. | NII | NIM† % | Non-NII | Opex | PPOP† | Prov. | CC % | PBT | Tax | NCI | Parent PAT |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 1 | 1,371,856.792 | 6.500 | 1,072,314.300 | 7.880 | 579,591.060 | 89,690.788 | 1,744,457.455 | 137,668.577 | 82,705.390 | 54,963.187 | 3.234 | 9,860.167 | 18,798.773 | 46,024.581 | 23,939.867 | 1.800 | 22,084.714 | 4,416.943 | 441.694 | 17,226.077 |
| 2 | 1,454,168.199 | 6.000 | 1,147,376.301 | 7.000 | 591,182.881 | 86,653.822 | 1,831,111.277 | 143,022.749 | 86,852.882 | 56,169.867 | 3.142 | 10,371.692 | 19,297.052 | 47,244.507 | 24,021.212 | 1.700 | 23,223.295 | 4,644.659 | 464.466 | 18,114.170 |
| 3 | 1,534,147.450 | 5.500 | 1,216,218.879 | 6.000 | 603,006.538 | 80,666.236 | 1,911,777.513 | 147,844.107 | 90,804.054 | 57,040.053 | 3.048 | 10,857.039 | 19,690.157 | 48,206.935 | 23,906.525 | 1.600 | 24,300.410 | 4,860.082 | 486.008 | 18,954.320 |
| 4 | 1,607,018.525 | 4.750 | 1,277,029.823 | 5.000 | 615,066.669 | 72,871.075 | 1,984,648.587 | 151,960.618 | 94,453.126 | 57,507.492 | 2.952 | 11,302.406 | 19,954.870 | 48,855.028 | 25,129.328 | 1.600 | 23,725.700 | 4,745.140 | 474.514 | 18,506.046 |
| 5 | 1,676,786.200 | 4.341 | 1,334,496.165 | 4.500 | 627,368.003 | 69,767.675 | 2,054,416.263 | 155,503.997 | 97,864.363 | 57,639.634 | 2.854 | 11,716.160 | 20,113.180 | 49,242.614 | 26,270.438 | 1.600 | 22,972.176 | 4,594.435 | 459.444 | 17,918.297 |

| Y | Opening common | Avg common | ROE avg % | ROE open % | Div. cash | Payout† % | Retained | Closing common | Book growth % | Shares | DPS | BVPS† VND | RI† |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 1 | 144,135.479 | 150,210.255 | 11.468 | 11.951 | 5,076.525 | 29.470 | 12,149.552 | 156,285.031 | 8.429 | 10,068,749,885.000 | 504.186 | 15,521.791 | 1,836.011 |
| 2 | 156,285.031 | 162,672.993 | 11.135 | 11.590 | 5,338.246 | 29.470 | 12,775.924 | 169,060.955 | 8.175 | 10,068,749,885.000 | 530.180 | 16,790.660 | 1,426.836 |
| 3 | 169,060.955 | 175,745.196 | 10.785 | 11.212 | 5,585.838 | 29.470 | 13,368.482 | 182,429.437 | 7.907 | 10,068,749,885.000 | 554.770 | 18,118.380 | 902.836 |
| 4 | 182,429.437 | 188,955.594 | 9.794 | 10.144 | 5,453.732 | 29.470 | 13,052.314 | 195,481.751 | 7.155 | 10,068,749,885.000 | 541.649 | 19,414.699 | -972.857 |
| 5 | 195,481.751 | 201,800.638 | 8.879 | 9.166 | 5,280.522 | 29.470 | 12,637.775 | 208,119.526 | 6.465 | 10,068,749,885.000 | 524.447 | 20,669.848 | -2,954.267 |

#### Downside

| Y | Loans | Loan gr % | Deposits | Dep gr % | Wholesale | Funding incr. | Earning assets | Gross interest | Interest exp. | NII | NIM† % | Non-NII | Opex | PPOP† | Prov. | CC % | PBT | Tax | NCI | Parent PAT |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 1 | 1,320,331.654 | 2.500 | 1,033,747.564 | 4.000 | 568,226.529 | 39,759.522 | 1,694,526.188 | 132,297.068 | 85,845.549 | 46,451.518 | 2.774 | 9,108.123 | 17,223.489 | 38,336.152 | 27,388.831 | 2.100 | 10,947.321 | 2,189.464 | 218.946 | 8,538.911 |
| 2 | 1,359,941.604 | 3.000 | 1,075,097.466 | 4.000 | 568,226.529 | 41,349.903 | 1,735,876.091 | 133,785.689 | 87,711.066 | 46,074.623 | 2.686 | 9,328.693 | 17,175.028 | 38,228.288 | 26,802.733 | 2.000 | 11,425.555 | 2,285.111 | 228.511 | 8,911.933 |
| 3 | 1,402,945.502 | 3.162 | 1,118,101.365 | 4.000 | 568,226.529 | 43,003.899 | 1,778,879.990 | 135,318.109 | 89,651.204 | 45,666.905 | 2.599 | 9,558.086 | 17,119.747 | 38,105.244 | 26,247.428 | 1.900 | 11,857.817 | 2,371.563 | 237.156 | 9,249.097 |
| 4 | 1,447,669.557 | 3.188 | 1,162,825.419 | 4.000 | 568,226.529 | 44,724.055 | 1,823,604.044 | 136,894.393 | 91,668.947 | 45,225.447 | 2.511 | 9,796.655 | 17,056.852 | 37,965.250 | 25,655.536 | 1.800 | 12,309.715 | 2,461.943 | 246.194 | 9,601.577 |
| 5 | 1,494,182.574 | 3.213 | 1,209,338.436 | 4.000 | 568,226.529 | 46,513.017 | 1,870,117.061 | 138,514.541 | 93,767.399 | 44,747.142 | 2.423 | 10,044.767 | 16,985.492 | 37,806.417 | 26,476.669 | 1.800 | 11,329.748 | 2,265.950 | 226.595 | 8,837.203 |

| Y | Opening common | Avg common | ROE avg % | ROE open % | Div. cash | Payout† % | Retained | Closing common | Book growth % | Shares | DPS | BVPS† VND | RI† |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 1 | 156,730.220 | 159,741.467 | 5.345 | 5.448 | 2,516.417 | 29.470 | 6,022.494 | 162,752.714 | 3.843 | 12,688,784,772.309 | 198.318 | 12,826.501 | -9,112.830 |
| 2 | 162,752.714 | 165,895.507 | 5.372 | 5.476 | 2,626.347 | 29.470 | 6,285.586 | 169,038.301 | 3.862 | 12,688,784,772.309 | 206.982 | 13,321.867 | -9,418.091 |
| 3 | 169,038.301 | 172,299.995 | 5.368 | 5.472 | 2,725.709 | 29.470 | 6,523.388 | 175,561.689 | 3.859 | 12,688,784,772.309 | 214.812 | 13,835.973 | -9,788.842 |
| 4 | 175,561.689 | 178,947.685 | 5.366 | 5.469 | 2,829.585 | 29.470 | 6,771.993 | 182,333.681 | 3.857 | 12,688,784,772.309 | 222.999 | 14,369.672 | -10,171.058 |
| 5 | 182,333.681 | 185,450.121 | 4.765 | 4.847 | 2,604.324 | 29.470 | 6,232.880 | 188,566.561 | 3.418 | 12,688,784,772.309 | 205.246 | 14,860.884 | -11,698.127 |

#### Upside

| Y | Loans | Loan gr % | Deposits | Dep gr % | Wholesale | Funding incr. | Earning assets | Gross interest | Interest exp. | NII | NIM† % | Non-NII | Opex | PPOP† | Prov. | CC % | PBT | Tax | NCI | Parent PAT |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 1 | 1,455,585.141 | 13.000 | 1,123,206.487 | 13.000 | 608,002.386 | 168,994.302 | 1,823,760.969 | 153,055.216 | 80,806.550 | 72,248.666 | 4.154 | 11,666.798 | 22,657.175 | 61,258.289 | 17,834.138 | 1.300 | 43,424.151 | 8,684.830 | 868.483 | 33,870.837 |
| 2 | 1,621,234.030 | 11.380 | 1,252,375.234 | 11.500 | 644,482.529 | 165,648.889 | 1,989,409.858 | 165,872.931 | 88,649.554 | 77,223.377 | 4.050 | 12,789.174 | 24,303.389 | 65,709.162 | 19,999.325 | 1.300 | 45,709.837 | 9,141.967 | 914.197 | 35,653.673 |
| 3 | 1,772,433.803 | 9.326 | 1,371,350.881 | 9.500 | 676,706.656 | 151,199.774 | 2,140,609.632 | 175,525.828 | 96,045.787 | 79,480.041 | 3.849 | 13,851.867 | 25,199.615 | 68,132.293 | 22,058.841 | 1.300 | 46,073.452 | 9,214.690 | 921.469 | 35,937.293 |
| 4 | 1,902,353.386 | 7.330 | 1,474,202.197 | 7.500 | 703,774.922 | 129,919.582 | 2,270,529.214 | 183,062.262 | 102,593.838 | 80,468.424 | 3.648 | 14,794.727 | 25,721.051 | 69,542.100 | 23,886.117 | 1.300 | 45,655.983 | 9,131.197 | 913.120 | 35,611.667 |
| 5 | 2,011,918.765 | 5.759 | 1,562,654.329 | 6.000 | 724,888.170 | 109,565.379 | 2,380,094.594 | 188,350.264 | 108,152.308 | 80,197.956 | 3.449 | 15,597.947 | 25,864.894 | 69,931.009 | 25,442.769 | 1.300 | 44,488.240 | 8,897.648 | 889.765 | 34,700.827 |

| Y | Opening common | Avg common | ROE avg % | ROE open % | Div. cash | Payout† % | Retained | Closing common | Book growth % | Shares | DPS | BVPS† VND | RI† |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 1 | 157,016.763 | 168,961.314 | 20.047 | 21.571 | 9,981.736 | 29.470 | 23,889.102 | 180,905.865 | 15.214 | 10,068,749,885.000 | 991.358 | 17,967.063 | 18,765.825 |
| 2 | 180,905.865 | 193,479.132 | 18.428 | 19.708 | 10,507.137 | 29.470 | 25,146.535 | 206,052.400 | 13.900 | 10,068,749,885.000 | 1,043.539 | 20,464.546 | 18,250.529 |
| 3 | 206,052.400 | 218,725.686 | 16.430 | 17.441 | 10,590.720 | 29.470 | 25,346.573 | 231,398.973 | 12.301 | 10,068,749,885.000 | 1,051.841 | 22,981.897 | 16,115.052 |
| 4 | 231,398.973 | 243,957.427 | 14.597 | 15.390 | 10,494.758 | 29.470 | 25,116.909 | 256,515.881 | 10.854 | 10,068,749,885.000 | 1,042.310 | 25,476.438 | 13,351.086 |
| 5 | 256,515.881 | 268,753.128 | 12.912 | 13.528 | 10,226.334 | 29.470 | 24,474.493 | 280,990.375 | 9.541 | 10,068,749,885.000 | 1,015.651 | 27,907.176 | 10,023.999 |

### D2–D3. November financing, valuation and reverse checks

Valuation formulas: opening book after modeled loss and issue proceeds = 157,016.763 − loss + proceeds. Shares = starting shares + gross proceeds × 10⁹ / issue price. Terminal ROE = min(assumed return or parity Ke, Y5 opening-book ROE). Terminal retention = g/ROE and payout = 1 − retention. Terminal P/B = (ROE − g)/(Ke − g). Terminal exit = Y5 BVPS × terminal P/B. Five-year residual income value = starting BVPS + discounted annual (profit − Ke × opening common book)/shares + discounted terminal residual income [Y5 BVPS × (terminal ROE − Ke)/(Ke − g)]. Dividend plus terminal-exit DCF reproduces the model value; common drivers mean it is an arithmetic cross-check. Market P/B = 18,300 / original BVPS. Relative multiple uses terminal P/B ÷ entry P/B. Zero-credit return = (exit/price)^(1/5) − 1. No-rerating uses original market P/B instead of terminal P/B against end BVPS. Full IRR uses dated conditional five-year DPS and terminal exit. MOS = 1 − price/intrinsic. Per-case future Tier 1/CET1, annual RWA growth, annual regulatory capital and legally eligible retained earnings are MISSING; E07 is dated stress only.
| Case | Ke % | Terminal ROE % | g % | Terminal payout % | Retention % | Terminal P/B | Fair P/B open | Relative multiple† | Exit VND | RI intrinsic VND | DCF check VND | Full IRR % | Zero-credit % | No-rerating zero % | MOS % |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| central | 9.620 | 11.126 | 4.200 | 62.251 | 37.749 | 1.278 | 1.477 | 1.089 | 31,753.670 | 23,025.519 | 23,025.519 | 15.115 | 11.653 | 9.766 | 20.523 |
| conservative | 10.677 | 9.166 | 3.800 | 58.543 | 41.457 | 0.780 | 0.749 | 0.665 | 16,127.816 | 11,685.668 | 11,685.668 | 0.554 | -2.495 | 5.797 | -56.602 |
| downside | 11.262 | 4.847 | 3.000 | 38.102 | 61.898 | 0.224 | 0.174 | 0.190 | 3,321.500 | 2,715.297 | 2,715.297 | -26.417 | -28.915 | -0.959 | -573.959 |
| upside | 9.620 | 13.528 | 4.800 | 64.517 | 35.483 | 1.811 | 2.299 | 1.543 | 50,532.543 | 35,859.126 | 35,859.126 | 26.464 | 22.525 | 12.344 | 48.967 |

| Case | Opening incremental loss | Gross new capital | Issue price VND | Shares after scenario | Voting dilution % | Opening BVPS scenario |
| --- | --- | --- | --- | --- | --- | --- |
| central | 0.000 | 0 | MISSING | 10,068,749,885.000 | 0.000 | 15,594.465 |
| conservative | 12,881.284 | 0 | MISSING | 10,068,749,885.000 | 0.000 | 14,315.131 |
| downside | 38,643.853 | 38,357.311 | 14,640.000 | 12,688,784,772.309 | 20.648 | 12,351.870 |
| upside | 0.000 | 0 | MISSING | 10,068,749,885.000 | 0.000 | 15,594.465 |

Cost of equity anchors E02: 10Y par 4.473% on Oct 13 (TCBS Bond report 2026-10-28 p16), sovereign default spread 2.56%, mature ERP 4.23%, country risk 3.90%, total ERP 8.13% (Jan 5 Vietnam row p47), MAS Nov 23 beta 0.90, downside beta 1.15 sensitivity, older bond 4.11%. Ke central = (4.473% − 2.56%) + 0.90 × 4.23% + 3.90% = 9.620%; separate country term counted once. Beta 1.15 gives 10.677%. Alternative 0.90 × total ERP + net yield = 9.230%, gross yield + full ERP check = 11.790%; severe total-ERP 11.262%. Beta frequency and action-adjustment not reconstructed. Market P/B 1.173493×. Sourced from E `sourceIndex` entries and Q issue basis; forecast expiry and update triggers retained in `outputs/vn30-rollout/acceptance/mbb-2026-11-30/MBB_WP5_UNIVERSAL_POLICY_VALIDATION/MBB_WP5_FORECAST_LIFECYCLE.json`.

| Reverse valuation source field (T02; original units) | Retained value |
| --- | --- |
| central.ke | 0.096 |
| central.multiStageImpliedTerminalRoe | 0.095 |
| central.pilotTerminalRoe | 0.111 |
| central.pvFiveYearResidualIncomeVnd | 3,069.028 |
| central.reconstructedPriceVnd | 18,300.000 |
| central.steadyMarketImpliedRoe | 0.106 |
| central.terminalGrowth | 0.042 |
| central.year1AverageRoe | 0.160 |
| central.year5BookPerLegacyShareVnd | 24,849.090 |
| central.year5OpeningRoe | 0.111 |
| conservative.ke | 0.107 |
| conservative.multiStageImpliedTerminalRoe | 0.128 |
| conservative.pilotTerminalRoe | 0.092 |
| conservative.pvFiveYearResidualIncomeVnd | 105.512 |
| conservative.reconstructedPriceVnd | 18,300.000 |
| conservative.steadyMarketImpliedRoe | 0.119 |
| conservative.terminalGrowth | 0.038 |
| conservative.year1AverageRoe | 0.115 |
| conservative.year5BookPerLegacyShareVnd | 20,669.848 |
| conservative.year5OpeningRoe | 0.092 |
| downside.ke | 0.113 |
| downside.multiStageImpliedTerminalRoe | 0.196 |
| downside.pilotTerminalRoe | 0.048 |
| downside.pvFiveYearResidualIncomeVnd | -2,868.913 |
| downside.reconstructedPriceVnd | 18,300.000 |
| downside.steadyMarketImpliedRoe | 0.127 |
| downside.terminalGrowth | 0.030 |
| downside.year1AverageRoe | 0.053 |
| downside.year5BookPerLegacyShareVnd | 14,860.884 |
| downside.year5OpeningRoe | 0.048 |
| upside.ke | 0.096 |
| upside.multiStageImpliedTerminalRoe | 0.087 |
| upside.pilotTerminalRoe | 0.135 |
| upside.pvFiveYearResidualIncomeVnd | 5,970.896 |
| upside.reconstructedPriceVnd | 18,300.000 |
| upside.steadyMarketImpliedRoe | 0.105 |
| upside.terminalGrowth | 0.048 |
| upside.year1AverageRoe | 0.200 |
| upside.year5BookPerLegacyShareVnd | 27,907.176 |
| upside.year5OpeningRoe | 0.135 |

Justified reverse P/B identity: implied terminal ROE = g + market P/B × (Ke − g). Multi-stage reverse checks solve terminal return conditional on the modeled explicit operating path. The central and conservative paths share funding, terminal-growth and book assumptions, so reverse arithmetic does not settle a band. T03 no-rerating central 9.766%, at 1.10× 8.355%, at 1.00× 6.309%; conservative unchanged multiple without opening loss 7.624%. T03 cutoff-public 200 million placement sensitivity adds conditional 3,018.000 proceeds and projected shares together, central no-rerating 9.752% and parity 6.296%; exercise and actual December recognition remain separate. T03 p/B for exact 8% is 1.08208× central vs 1.30087× conservative with opening stress. T04 details the credit/capital cases in §F.

### D4. March FY25 valuation and April updated workpapers

March M03 cutoff 2026-03-10, audited financial release same day, price 26,550, shares 8,054,999,909, common equity 136,136.030, Ke 13.2% and P/B approximately 1.571×. April M04 cutoff 2026-04-30 uses Apr 29 raw close VND 26,050, same opening shares, March common book 143,584.218 and P/B reported below. Revenue, funding, loan/deposit balances, P&L components and annual regulatory capital/RWA are MISSING in these simplified ROE/retention models. Each year’s ROE operates on opening book (after capital contributions where modeled). Profit = applicable common opening book × ROE; dividends = profit × (1 − retention); closing book = opening + contributions + retained profit. RI = profit − Ke × opening common book. Base contract uses original event-cash timing and separates conditional proposed actions from realized timing.
| M03 scenario | Opening shock | Terminal ROE % | g % | Terminal P/B | Exit P/B | Intrinsic VND | Conditional IRR % | Zero-credit % | MOS % |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| representative | 0 | 14.700 | 4.500 | 1.172 | 1.200 | 22,564.896 | 9.889 | 7.140 | -17.661 |
| conservative_funded | 0 | 13.000 | 4.000 | 0.978 | 1.000 | 17,987.500 | 4.718 | 1.831 | -47.603 |
| impairment_challenge | 5,420.000 | 12.000 | 4.000 | 0.870 | 0.880 | 15,303.968 | 1.015 | -1.781 | -73.484 |
| supportive | 0 | 16.400 | 5.000 | 1.390 | 1.400 | 27,832.887 | 14.465 | 11.764 | 4.609 |

| M03 scenario | Year | Opening book† | ROE % | Retention % | Common profit | Ending book | DPS | Closing BVPS† | RI† |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| representative | 1 | 136,136.030 | 19.200 | 86.000 | 26,138.118 | 158,614.811 | 454.294 | 19,691.473 | 8,168.162 |
| representative | 2 | 158,614.811 | 18.000 | 82.000 | 28,550.666 | 182,026.357 | 638.004 | 22,597.934 | 7,613.511 |
| representative | 3 | 182,026.357 | 16.900 | 78.000 | 30,762.454 | 206,021.072 | 840.191 | 25,576.794 | 6,734.975 |
| representative | 4 | 206,021.072 | 15.500 | 72.000 | 31,933.266 | 229,013.023 | 1,110.033 | 28,431.164 | 4,738.485 |
| representative | 5 | 229,013.023 | 14.500 | 68.000 | 33,206.888 | 251,593.708 | 1,319.206 | 31,234.477 | 2,977.169 |
| conservative_funded | 1 | 136,136.030 | 17.500 | 84.000 | 23,823.805 | 156,148.026 | 473.223 | 19,385.230 | 5,853.849 |
| conservative_funded | 2 | 156,148.026 | 16.000 | 80.000 | 24,983.684 | 176,134.974 | 620.327 | 21,866.540 | 4,372.145 |
| conservative_funded | 3 | 176,134.974 | 15.000 | 75.000 | 26,420.246 | 195,950.158 | 819.995 | 24,326.525 | 3,170.430 |
| conservative_funded | 4 | 195,950.158 | 14.000 | 70.000 | 27,433.022 | 215,153.274 | 1,021.714 | 26,710.525 | 1,567.601 |
| conservative_funded | 5 | 215,153.274 | 13.000 | 68.000 | 27,969.926 | 234,172.823 | 1,111.158 | 29,071.735 | -430.307 |
| impairment_challenge | 1 | 130,716.030 | 17.000 | 84.000 | 22,221.725 | 149,382.279 | 441.400 | 18,545.286 | 4,967.209 |
| impairment_challenge | 2 | 149,382.279 | 15.500 | 80.000 | 23,154.253 | 167,905.682 | 574.904 | 20,844.902 | 3,435.792 |
| impairment_challenge | 3 | 167,905.682 | 14.500 | 75.000 | 24,346.324 | 186,165.425 | 755.628 | 23,111.785 | 2,182.774 |
| impairment_challenge | 4 | 186,165.425 | 13.500 | 72.000 | 25,132.332 | 204,260.704 | 873.625 | 25,358.250 | 558.496 |
| impairment_challenge | 5 | 204,260.704 | 12.500 | 70.000 | 25,532.588 | 222,133.515 | 950.934 | 27,577.097 | -1,429.825 |
| supportive | 1 | 136,136.030 | 20.800 | 86.000 | 28,316.294 | 160,488.043 | 492.152 | 19,924.028 | 10,346.338 |
| supportive | 2 | 160,488.043 | 19.700 | 82.000 | 31,616.144 | 186,413.282 | 706.506 | 23,142.555 | 10,431.723 |
| supportive | 3 | 186,413.282 | 18.400 | 79.000 | 34,300.044 | 213,510.316 | 894.228 | 26,506.557 | 9,693.491 |
| supportive | 4 | 213,510.316 | 17.000 | 73.000 | 36,296.754 | 240,006.946 | 1,216.651 | 29,796.021 | 8,113.392 |
| supportive | 5 | 240,006.946 | 15.700 | 70.000 | 37,681.091 | 266,383.710 | 1,403.393 | 33,070.604 | 6,000.174 |

April retained entry P/B 1.461391×. All 24 retained April cases summarized below. Underlying operands for all annual paths follow. `rights` variants assume 805,499,990 shares × VND 10,000 and 1,208,249,986 stock-dividend shares, with subscribed-holder cash outflow and lapsed rights modeled separately. `placement` is April-known conditional 200,000,000 shares with the variant price, never a realized April issue.
| M04 scenario | Ke % | Opening loss | Terminal ROE % | g % | Terminal payout % | Fair P/B | Exit P/B | Intrinsic VND | IRR % | Zero-credit % | MOS % |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| central | 13.050 | 0 | 14.500 | 4.500 | 68.966 | 1.366 | 1.150 | 24,349.737 | 11.121 | 8.097 | -6.983 |
| conservative_funded | 13.050 | 0 | 13.000 | 4.000 | 69.231 | 1.064 | 1.000 | 18,961.910 | 5.828 | 2.865 | -37.381 |
| impairment_challenge | 14.000 | 5000 | 12.000 | 4.000 | 66.667 | 0.823 | 0.800 | 14,669.406 | 0.889 | -2.320 | -77.580 |
| severe_stress | 14.500 | 12,185.137 | 11.000 | 3.500 | 68.182 | 0.598 | 0.700 | 10,658.753 | -4.454 | -6.616 | -144.400 |
| supportive | 12.200 | 0 | 15.500 | 5.000 | 67.742 | 1.814 | 1.461 | 32,340.582 | 17.407 | 14.655 | 19.451 |
| central_flat_multiple | 13.050 | 0 | 14.500 | 4.500 | 68.966 | 1.366 | 1.461 | 24,349.737 | 16.122 | 13.404 | -6.983 |
| central_zero_credit_adverse | 13.050 | 0 | 14.500 | 4.500 | 68.966 | 1.366 | 0.900 | 24,349.737 | 6.311 | 2.925 | -6.983 |
| central_zero_cash_full_retention | 13.050 | 0 | 14.500 | 4.500 | 68.966 | 1.406 | 0.900 | 25,058.987 | 6.449 | 6.449 | -3.955 |
| central_rights_subscribed | 13.050 | 0 | 14.500 | 4.500 | 68.966 | MISSING | 1.150 | MISSING | 11.488 | MISSING | MISSING |
| central_rights_lapsed | 13.050 | 0 | 14.500 | 4.500 | 68.966 | MISSING | 1.150 | MISSING | 10.326 | MISSING | MISSING |
| central_rights_and_placement_at_par | 13.050 | 0 | 14.500 | 4.500 | 68.966 | MISSING | 1.150 | MISSING | 11.336 | MISSING | MISSING |
| central_rights_and_placement_at_observed_quote | 13.050 | 0 | 14.500 | 4.500 | 68.966 | MISSING | 1.150 | MISSING | 11.833 | MISSING | MISSING |
| conservative_funded_flat_multiple | 13.050 | 0 | 13.000 | 4.000 | 69.231 | 1.064 | 1.461 | 18,961.910 | 13.497 | 10.973 | -37.381 |
| conservative_funded_zero_credit_adverse | 13.050 | 0 | 13.000 | 4.000 | 69.231 | 1.064 | 0.900 | 18,961.910 | 3.824 | 0.720 | -37.381 |
| conservative_funded_zero_cash_full_retention | 13.050 | 0 | 13.000 | 4.000 | 69.231 | 1.064 | 0.900 | 18,967.233 | 4.001 | 4.001 | -37.342 |
| conservative_funded_rights_subscribed | 13.050 | 0 | 13.000 | 4.000 | 69.231 | MISSING | 1.000 | MISSING | 6.165 | MISSING | MISSING |
| conservative_funded_rights_lapsed | 13.050 | 0 | 13.000 | 4.000 | 69.231 | MISSING | 1.000 | MISSING | 5.093 | MISSING | MISSING |
| conservative_funded_rights_and_placement_at_par | 13.050 | 0 | 13.000 | 4.000 | 69.231 | MISSING | 1.000 | MISSING | 6.019 | MISSING | MISSING |
| conservative_funded_rights_and_placement_at_observed_quote | 13.050 | 0 | 13.000 | 4.000 | 69.231 | MISSING | 1.000 | MISSING | 6.494 | MISSING | MISSING |
| impairment_challenge_flat_multiple | 14.000 | 5000 | 12.000 | 4.000 | 66.667 | 0.823 | 1.461 | 14,669.406 | 12.662 | 10.190 | -77.580 |
| impairment_challenge_zero_credit_adverse | 14.000 | 5000 | 12.000 | 4.000 | 66.667 | 0.823 | 0.900 | 14,669.406 | 3.053 | 0.008 | -77.580 |
| impairment_challenge_zero_cash_full_retention | 14.000 | 5000 | 12.000 | 4.000 | 66.667 | 0.792 | 0.900 | 14,123.284 | 3.267 | 3.267 | -84.447 |
| impairment_challenge_rights_subscribed | 14.000 | 5000 | 12.000 | 4.000 | 66.667 | MISSING | 0.800 | MISSING | 1.211 | MISSING | MISSING |
| impairment_challenge_rights_lapsed | 14.000 | 5000 | 12.000 | 4.000 | 66.667 | MISSING | 0.800 | MISSING | 0.221 | MISSING | MISSING |
| impairment_challenge_rights_and_placement_at_par | 14.000 | 5000 | 12.000 | 4.000 | 66.667 | MISSING | 0.800 | MISSING | 1.081 | MISSING | MISSING |
| impairment_challenge_rights_and_placement_at_observed_quote | 14.000 | 5000 | 12.000 | 4.000 | 66.667 | MISSING | 0.800 | MISSING | 1.551 | MISSING | MISSING |

Each vector is Y1 / Y2 / Y3 / Y4 / Y5, preserving the year-by-year operands without repeating model names. Numbers are forecast, and funding and credit P&L detail is MISSING for every row in these April scenarios.
| M04 scenario | Opening book vector | Parent earnings vector | Dividends vector | Closing book vector | EPS vector VND | BVPS vector VND | RI vector |
| --- | --- | --- | --- | --- | --- | --- | --- |
| central | 143,584.218 / 167,993.535 / 193,478.154 / 219,133.358 / 244,377.520 | 28,716.844 / 31,078.804 / 32,891.286 / 35,061.337 / 36,656.628 | 4,307.527 / 5,594.185 / 7,236.083 / 9,817.174 / 11,730.121 | 167,993.535 / 193,478.154 / 219,133.358 / 244,377.520 / 269,304.027 | 3,565.095 / 3,858.325 / 4,083.338 / 4,352.742 / 4,550.792 | 20,855.808 / 24,019.635 / 27,204.638 / 30,338.612 / 33,433.151 | 9,979.103 / 9,155.648 / 7,642.387 / 6,464.434 / 4,765.362 |
| conservative_funded | 143,584.218 / 163,111.672 / 183,084.696 / 202,995.157 / 222,726.286 | 24,409.317 / 25,282.309 / 26,547.281 / 27,404.346 / 27,840.786 | 4,881.863 / 5,309.285 / 6,636.820 / 7,673.217 / 8,909.051 | 163,111.672 / 183,084.696 / 202,995.157 / 222,726.286 / 241,658.020 | 3,030.331 / 3,138.710 / 3,295.752 / 3,402.153 / 3,456.336 | 20,249.742 / 22,729.323 / 25,201.137 / 27,650.688 / 30,000.996 | 5,671.577 / 3,996.236 / 2,654.728 / 913.478 / -1,224.995 |
| impairment_challenge | 138,584.218 / 157,431.672 / 176,709.180 / 195,926.303 / 214,970.340 | 23,559.317 / 24,401.909 / 25,622.831 / 26,450.051 / 26,871.292 | 4,711.863 / 5,124.401 / 6,405.708 / 7,406.014 / 8,598.814 | 157,431.672 / 176,709.180 / 195,926.303 / 214,970.340 / 233,242.819 | 2,924.807 / 3,029.411 / 3,180.985 / 3,283.681 / 3,335.977 | 19,544.590 / 21,937.825 / 24,323.564 / 26,687.814 / 28,956.278 | 4,157.527 / 2,361.475 / 883.546 / -979.632 / -3,224.555 |
| severe_stress | 131,399.081 / 148,546.661 / 165,154.178 / 181,405.349 / 197,260.176 | 19,052.867 / 19,311.066 / 19,818.501 / 20,861.615 / 21,698.619 | 1,905.287 / 2,703.549 / 3,567.330 / 5,006.788 / 6,075.613 | 148,546.661 / 165,154.178 / 181,405.349 / 197,260.176 / 212,883.182 | 2,365.347 / 2,397.401 / 2,460.397 / 2,589.896 / 2,693.808 | 18,441.547 / 20,503.312 / 22,520.838 / 24,489.159 / 26,428.701 | 0.000 / -2,228.200 / -4,128.854 / -5,442.160 / -6,904.106 |
| supportive | 143,584.218 / 169,214.001 / 197,303.525 / 226,504.447 / 255,836.773 | 30,152.686 / 33,842.800 / 36,501.152 / 39,638.278 / 40,933.884 | 4,522.903 / 5,753.276 / 7,300.230 / 10,305.952 / 12,280.165 | 169,214.001 / 197,303.525 / 226,504.447 / 255,836.773 / 284,490.491 | 3,743.350 / 4,201.465 / 4,531.490 / 4,920.953 / 5,081.798 | 21,007.325 / 24,494.541 / 28,119.733 / 31,761.238 / 35,318.497 | 12,635.411 / 13,198.692 / 12,430.122 / 12,004.736 / 9,721.797 |
| central_flat_multiple | 143,584.218 / 167,993.535 / 193,478.154 / 219,133.358 / 244,377.520 | 28,716.844 / 31,078.804 / 32,891.286 / 35,061.337 / 36,656.628 | 4,307.527 / 5,594.185 / 7,236.083 / 9,817.174 / 11,730.121 | 167,993.535 / 193,478.154 / 219,133.358 / 244,377.520 / 269,304.027 | 3,565.095 / 3,858.325 / 4,083.338 / 4,352.742 / 4,550.792 | 20,855.808 / 24,019.635 / 27,204.638 / 30,338.612 / 33,433.151 | 9,979.103 / 9,155.648 / 7,642.387 / 6,464.434 / 4,765.362 |
| central_zero_credit_adverse | 143,584.218 / 167,993.535 / 193,478.154 / 219,133.358 / 244,377.520 | 28,716.844 / 31,078.804 / 32,891.286 / 35,061.337 / 36,656.628 | 4,307.527 / 5,594.185 / 7,236.083 / 9,817.174 / 11,730.121 | 167,993.535 / 193,478.154 / 219,133.358 / 244,377.520 / 269,304.027 | 3,565.095 / 3,858.325 / 4,083.338 / 4,352.742 / 4,550.792 | 20,855.808 / 24,019.635 / 27,204.638 / 30,338.612 / 33,433.151 | 9,979.103 / 9,155.648 / 7,642.387 / 6,464.434 / 4,765.362 |
| central_zero_cash_full_retention | 143,584.218 / 172,301.062 / 204,176.758 / 238,886.807 / 277,108.696 | 28,716.844 / 31,875.696 / 34,710.049 / 38,221.889 / 41,566.304 | 0 / 0 / 0 / 0 / 0 | 172,301.062 / 204,176.758 / 238,886.807 / 277,108.696 / 318,675.000 | 3,565.095 / 3,957.256 / 4,309.131 / 4,745.114 / 5,160.311 | 21,390.573 / 25,347.829 / 29,656.960 / 34,402.073 / 39,562.384 | 9,979.103 / 9,390.408 / 8,064.982 / 7,047.161 / 5,403.620 |
| central_rights_subscribed | 151,639.218 / 173,912.062 / 200,294.521 / 226,853.575 / 252,987.107 | 30,327.844 / 32,173.731 / 34,050.069 / 36,296.572 / 37,948.066 | 8,055.000 / 5,791.272 / 7,491.015 / 10,163.040 / 12,143.381 | 173,912.062 / 200,294.521 / 226,853.575 / 252,987.107 / 278,791.792 | 3,012.076 / 3,195.405 / 3,381.757 / 3,604.874 / 3,768.895 | 17,272.458 / 19,892.690 / 22,530.461 / 25,125.970 / 27,688.819 | 10,538.926 / 9,478.207 / 7,911.634 / 6,692.180 / 4,933.249 |
| central_rights_lapsed | 151,639.218 / 173,912.062 / 200,294.521 / 226,853.575 / 252,987.107 | 30,327.844 / 32,173.731 / 34,050.069 / 36,296.572 / 37,948.066 | 8,055.000 / 5,791.272 / 7,491.015 / 10,163.040 / 12,143.381 | 173,912.062 / 200,294.521 / 226,853.575 / 252,987.107 / 278,791.792 | 3,012.076 / 3,195.405 / 3,381.757 / 3,604.874 / 3,768.895 | 17,272.458 / 19,892.690 / 22,530.461 / 25,125.970 / 27,688.819 | 10,538.926 / 9,478.207 / 7,911.634 / 6,692.180 / 4,933.249 |
| central_rights_and_placement_at_par | 153,639.218 / 176,312.062 / 203,058.601 / 229,984.172 / 256,478.348 | 30,727.844 / 32,617.731 / 34,519.962 / 36,797.467 / 38,471.752 | 8,055.000 / 5,871.192 / 7,594.392 / 10,303.291 / 12,310.961 | 176,312.062 / 203,058.601 / 229,984.172 / 256,478.348 / 282,639.140 | 2,992.365 / 3,176.407 / 3,361.652 / 3,583.442 / 3,746.488 | 17,169.769 / 19,774.423 / 22,396.511 / 24,976.589 / 27,524.201 | 10,677.926 / 9,609.007 / 8,020.815 / 6,784.533 / 5,001.328 |
| central_rights_and_placement_at_observed_quote | 156,849.218 / 180,164.062 / 207,494.950 / 235,008.780 / 262,081.792 | 31,369.844 / 33,330.351 / 35,274.141 / 37,601.405 / 39,312.269 | 8,055.000 / 5,999.463 / 7,760.311 / 10,528.393 / 12,579.926 | 180,164.062 / 207,494.950 / 235,008.780 / 262,081.792 / 288,814.134 | 3,054.884 / 3,245.804 / 3,435.096 / 3,661.731 / 3,828.340 | 17,544.888 / 20,206.447 / 22,885.822 / 25,522.268 / 28,125.540 | 10,901.021 / 9,818.941 / 8,196.051 / 6,932.759 / 5,110.595 |
| conservative_funded_flat_multiple | 143,584.218 / 163,111.672 / 183,084.696 / 202,995.157 / 222,726.286 | 24,409.317 / 25,282.309 / 26,547.281 / 27,404.346 / 27,840.786 | 4,881.863 / 5,309.285 / 6,636.820 / 7,673.217 / 8,909.051 | 163,111.672 / 183,084.696 / 202,995.157 / 222,726.286 / 241,658.020 | 3,030.331 / 3,138.710 / 3,295.752 / 3,402.153 / 3,456.336 | 20,249.742 / 22,729.323 / 25,201.137 / 27,650.688 / 30,000.996 | 5,671.577 / 3,996.236 / 2,654.728 / 913.478 / -1,224.995 |
| conservative_funded_zero_credit_adverse | 143,584.218 / 163,111.672 / 183,084.696 / 202,995.157 / 222,726.286 | 24,409.317 / 25,282.309 / 26,547.281 / 27,404.346 / 27,840.786 | 4,881.863 / 5,309.285 / 6,636.820 / 7,673.217 / 8,909.051 | 163,111.672 / 183,084.696 / 202,995.157 / 222,726.286 / 241,658.020 | 3,030.331 / 3,138.710 / 3,295.752 / 3,402.153 / 3,456.336 | 20,249.742 / 22,729.323 / 25,201.137 / 27,650.688 / 30,000.996 | 5,671.577 / 3,996.236 / 2,654.728 / 913.478 / -1,224.995 |
| conservative_funded_zero_cash_full_retention | 143,584.218 / 167,993.535 / 194,032.533 / 222,167.250 / 252,159.829 | 24,409.317 / 26,038.998 / 28,134.717 / 29,992.579 / 31,519.979 | 0 / 0 / 0 / 0 / 0 | 167,993.535 / 194,032.533 / 222,167.250 / 252,159.829 / 283,679.808 | 3,030.331 / 3,232.650 / 3,492.827 / 3,723.474 / 3,913.095 | 20,855.808 / 24,088.459 / 27,581.285 / 31,304.759 / 35,217.854 | 5,671.577 / 4,115.842 / 2,813.472 / 999.753 / -1,386.879 |
| conservative_funded_rights_subscribed | 151,639.218 / 169,362.885 / 190,101.370 / 210,774.894 / 231,262.214 | 25,778.667 / 26,251.247 / 27,564.699 / 28,454.611 / 28,907.777 | 8,055.000 / 5,512.762 / 6,891.175 / 7,967.291 / 9,250.489 | 169,362.885 / 190,101.370 / 210,774.894 / 231,262.214 / 250,919.502 | 2,560.265 / 2,607.200 / 2,737.649 / 2,826.032 / 2,871.039 | 16,820.647 / 18,880.335 / 20,933.571 / 22,968.315 / 24,920.621 | 5,989.749 / 4,149.391 / 2,756.470 / 948.487 / -1,271.942 |
| conservative_funded_rights_lapsed | 151,639.218 / 169,362.885 / 190,101.370 / 210,774.894 / 231,262.214 | 25,778.667 / 26,251.247 / 27,564.699 / 28,454.611 / 28,907.777 | 8,055.000 / 5,512.762 / 6,891.175 / 7,967.291 / 9,250.489 | 169,362.885 / 190,101.370 / 210,774.894 / 231,262.214 / 250,919.502 | 2,560.265 / 2,607.200 / 2,737.649 / 2,826.032 / 2,871.039 | 16,820.647 / 18,880.335 / 20,933.571 / 22,968.315 / 24,920.621 | 5,989.749 / 4,149.391 / 2,756.470 / 948.487 / -1,271.942 |
| conservative_funded_rights_and_placement_at_par | 153,639.218 / 171,702.885 / 192,727.903 / 213,687.063 / 234,457.445 | 26,118.667 / 26,613.947 / 27,945.546 / 28,847.753 / 29,307.181 | 8,055.000 / 5,588.929 / 6,986.386 / 8,077.371 / 9,378.298 | 171,702.885 / 192,727.903 / 213,687.063 / 234,457.445 / 254,386.328 | 2,543.510 / 2,591.742 / 2,721.417 / 2,809.276 / 2,854.016 | 16,720.914 / 18,768.390 / 20,809.452 / 22,832.131 / 24,772.862 | 6,068.749 / 4,206.721 / 2,794.555 / 961.592 / -1,289.516 |
| conservative_funded_rights_and_placement_at_observed_quote | 156,849.218 / 175,458.585 / 196,943.489 / 218,361.093 / 239,585.791 | 26,664.367 / 27,196.081 / 28,556.806 / 29,478.748 / 29,948.224 | 8,055.000 / 5,711.177 / 7,139.201 / 8,254.049 / 9,583.432 | 175,458.585 / 196,943.489 / 218,361.093 / 239,585.791 / 259,950.584 | 2,596.652 / 2,648.432 / 2,780.943 / 2,870.724 / 2,916.443 | 17,086.655 / 19,178.916 / 21,264.623 / 23,331.544 / 25,314.725 | 6,195.544 / 4,298.735 / 2,855.681 / 982.625 / -1,317.722 |
| impairment_challenge_flat_multiple | 138,584.218 / 157,431.672 / 176,709.180 / 195,926.303 / 214,970.340 | 23,559.317 / 24,401.909 / 25,622.831 / 26,450.051 / 26,871.292 | 4,711.863 / 5,124.401 / 6,405.708 / 7,406.014 / 8,598.814 | 157,431.672 / 176,709.180 / 195,926.303 / 214,970.340 / 233,242.819 | 2,924.807 / 3,029.411 / 3,180.985 / 3,283.681 / 3,335.977 | 19,544.590 / 21,937.825 / 24,323.564 / 26,687.814 / 28,956.278 | 4,157.527 / 2,361.475 / 883.546 / -979.632 / -3,224.555 |
| impairment_challenge_zero_credit_adverse | 138,584.218 / 157,431.672 / 176,709.180 / 195,926.303 / 214,970.340 | 23,559.317 / 24,401.909 / 25,622.831 / 26,450.051 / 26,871.292 | 4,711.863 / 5,124.401 / 6,405.708 / 7,406.014 / 8,598.814 | 157,431.672 / 176,709.180 / 195,926.303 / 214,970.340 / 233,242.819 | 2,924.807 / 3,029.411 / 3,180.985 / 3,283.681 / 3,335.977 | 19,544.590 / 21,937.825 / 24,323.564 / 26,687.814 / 28,956.278 | 4,157.527 / 2,361.475 / 883.546 / -979.632 / -3,224.555 |
| impairment_challenge_zero_cash_full_retention | 138,584.218 / 162,143.535 / 187,275.783 / 214,430.772 / 243,378.926 | 23,559.317 / 25,132.248 / 27,154.989 / 28,948.154 / 30,422.366 | 0 / 0 / 0 / 0 / 0 | 162,143.535 / 187,275.783 / 214,430.772 / 243,378.926 / 273,801.291 | 2,924.807 / 3,120.080 / 3,371.197 / 3,593.812 / 3,776.830 | 20,129.551 / 23,249.632 / 26,620.829 / 30,214.640 / 33,991.470 | 4,157.527 / 2,432.153 / 936.379 / -1,072.154 / -3,650.684 |
| impairment_challenge_rights_subscribed | 146,639.218 / 163,512.885 / 183,535.038 / 203,494.473 / 223,274.136 | 24,928.667 / 25,344.497 / 26,612.580 / 27,471.754 / 27,909.267 | 8,055.000 / 5,322.344 / 6,653.145 / 7,692.091 / 8,930.965 | 163,512.885 / 183,535.038 / 203,494.473 / 223,274.136 / 242,252.438 | 2,475.845 / 2,517.144 / 2,643.087 / 2,728.418 / 2,771.870 | 16,239.641 / 18,228.185 / 20,210.500 / 22,174.961 / 24,059.833 | 4,399.177 / 2,452.693 / 917.675 / -1,017.472 / -3,349.112 |
| impairment_challenge_rights_lapsed | 146,639.218 / 163,512.885 / 183,535.038 / 203,494.473 / 223,274.136 | 24,928.667 / 25,344.497 / 26,612.580 / 27,471.754 / 27,909.267 | 8,055.000 / 5,322.344 / 6,653.145 / 7,692.091 / 8,930.965 | 163,512.885 / 183,535.038 / 203,494.473 / 223,274.136 / 242,252.438 | 2,475.845 / 2,517.144 / 2,643.087 / 2,728.418 / 2,771.870 | 16,239.641 / 18,228.185 / 20,210.500 / 22,174.961 / 24,059.833 | 4,399.177 / 2,452.693 / 917.675 / -1,017.472 / -3,349.112 |
| impairment_challenge_rights_and_placement_at_par | 148,639.218 / 165,852.885 / 186,161.571 / 206,406.642 / 226,469.367 | 25,268.667 / 25,707.197 / 26,993.428 / 27,864.897 / 28,308.671 | 8,055.000 / 5,398.511 / 6,748.357 / 7,802.171 / 9,058.775 | 165,852.885 / 186,161.571 / 206,406.642 / 226,469.367 / 245,719.263 | 2,460.734 / 2,503.440 / 2,628.697 / 2,713.563 / 2,756.779 | 16,151.225 / 18,128.942 / 20,100.464 / 22,054.230 / 23,928.839 | 4,459.177 / 2,487.793 / 930.808 / -1,032.033 / -3,397.041 |
| impairment_challenge_rights_and_placement_at_observed_quote | 151,849.218 / 169,608.585 / 190,377.156 / 211,080.672 / 231,597.713 | 25,814.367 / 26,289.331 / 27,604.688 / 28,495.891 / 28,949.714 | 8,055.000 / 5,520.759 / 6,901.172 / 7,978.849 / 9,263.909 | 169,608.585 / 190,377.156 / 211,080.672 / 231,597.713 / 251,283.519 | 2,513.876 / 2,560.130 / 2,688.223 / 2,775.011 / 2,819.205 | 16,516.965 / 18,539.468 / 20,555.635 / 22,553.642 / 24,470.702 | 4,555.477 / 2,544.129 / 951.886 / -1,055.403 / -3,473.966 |

November pre-pilot ancestor WP05 `workpapers.VAL-PRIMARY.calculations.scenarios` is a distinct diagnostic, not the integrated E model. It models static sustainable ROE, book growth, Ke/g, terminal ROE and future dilution. The final retained November diagnostic uses E/J/T, the corrected raw-close/retrospective share admission and v2.1/v2.2 native wrappers. The economic methods remain single versus detailed and do not imply acceptance. Exact source pins and case selections below.
| WP05 legacy case | Original numerical operands (key = value; percent inputs as fractions) |
| --- | --- |
| base | bookGrowth=0.079; impliedRetention=0.525; initialBookPerIssuedShare=15,594.465; intrinsicVndBeforeDilution=18,971.700; ke=0.120; mos=0.035; roe=0.150; terminalGrowth=0.030; terminalRoe=0.130; year5ExitVnd=24,819.856; yearlyDilutionSensitivity=0.004; zeroCreditedDividendsAnnualReturn=0.063 |
| downside | bookGrowth=0.040; impliedRetention=0.400; initialBookPerIssuedShare=15,594.465; intrinsicVndBeforeDilution=8,796.040; ke=0.155; mos=-1.080; roe=0.100; terminalGrowth=0.020; terminalRoe=0.100; year5ExitVnd=10,189.432; yearlyDilutionSensitivity=0.020; zeroCreditedDividendsAnnualReturn=-0.111 |
| upside | bookGrowth=0.090; impliedRetention=0.491; initialBookPerIssuedShare=15,594.465; intrinsicVndBeforeDilution=33,812.019; ke=0.100; mos=0.459; roe=0.183; terminalGrowth=0.040; terminalRoe=0.150; year5ExitVnd=43,989.031; yearlyDilutionSensitivity=0; zeroCreditedDividendsAnnualReturn=0.192 |

| Workpaper stage | Retained scope / selected inputs | Local source |
| --- | --- | --- |
| E01–E07 | Forecast drivers, historical anchors, terminal and calibration, explicit loss/recap grid; tables D1–3 and F | `outputs/vn30-rollout/acceptance/mbb-2026-11-30/MBB_WP5_ESTIMATION_PILOT/MBB_E01_E07_VALUATION_WORKPAPERS.json` |
| T02–T04 | Reverse valuation; five-year zero-credit exit/dilution; historical loss and capital stress | `outputs/vn30-rollout/acceptance/mbb-2026-11-30/MBB_WP5_TARGETED_RESOLUTION/MBB_WP5_TARGETED_ECONOMICS.json` |
| G01–G10 & JQ | Joint funding, book, terminal and impairment checks; retained estimates and limitations, no jointly qualified downside | `outputs/vn30-rollout/acceptance/mbb-2026-11-30/MBB_WP5_JOINT_QUALIFICATION/MBB_WP5_JOINT_ECONOMICS.json` |
| SS selection/v2.1 | Central PRIMARY; conservative funded RET; conservative impairment challenge MOS; no supportable band | `outputs/vn30-rollout/acceptance/mbb-2026-11-30/MBB_WP5_PROVISIONAL_IMPLEMENTATION_VALIDATION.json` |
| v2.2 | Same cutoff and retained evidence, confirmed/provisional neither produced numeric. New BR05 qualifier evaluated case separately; no Analyst acceptance | `docs/fundamental-data-engine/wp5-historical-feasibility/2026-12-14/WP5_V22_ACTIVATION_VALIDATION.json` |

## E. Central-to-conservative earnings bridge

| Y1 component | Central | Conservative | Conservative − central | Driver |
| --- | --- | --- | --- | --- |
| Gross interest | 145,874.469 | 137,668.577 | -8,205.892 | Average earning assets and asset yield (growth + yield) |
| Funding expense | -81,297.262 | -82,705.390 | -1,408.128 | Deposit/wholesale mix, balance and cost |
| Net interest income | 64,577.207 | 54,963.187 | -9,614.020 | Subtotal, not added again |
| Non-interest income | 10,371.071 | 9,860.167 | -510.904 | Operating scale and non-interest base |
| Operating cost | -20,610.776 | -18,798.773 | 1,812.004 | CIR and operating revenue |
| Recurring credit provision | -20,242.980 | -23,939.867 | -3,696.887 | Coverage of forward credit charges, not opening write-down |
| PBT | 34,094.521 | 22,084.714 | -12,009.807 | Subtotal |
| Tax | -6,818.904 | -4,416.943 | 2,401.961 | Tax effect at same 20% modeled rate |
| NCI profit | -681.890 | -441.694 | 240.196 | Same 2.5% modeled minority share |
| Common earnings | 26,593.727 | 17,226.077 | -9,367.650 | Final parent-shareholder profit |

Source E `integratedScenarios.{central,conservative}.years[0]`; all amounts FORECAST. Below, effect ordering is an arithmetic decomposition not a new modeled operating case. Growth/yield effects use the conservative asset base for rate differences, and central rates for quantity differences. The funding split uses the same convention for deposits and wholesale pools. Retained models do not separately identify issuer marginal wholesale sources, so arithmetic driver separation does not establish empirical causal estimates.
| Component | Avg operand central | Avg operand conservative | Rate C % | Rate K % | Quantity effect | Rate effect | Total contribution |
| --- | --- | --- | --- | --- | --- | --- | --- |
| Gross interest | 1,716,170.228 | 1,699,612.061 | 8.500 | 8.100 | -1,407.444 | -6,798.448 | -8,205.892 |
| Deposit funding | 1,046,868.206 | 1,033,151.171 | 4.350 | 4.450 | 596.691 | -1,033.151 | -436.460 |
| Wholesale funding | 576,749.927 | 573,908.794 | 6.200 | 6.400 | 176.150 | -1,147.818 | -971.667 |
| Recurring provision | 1,349,532.005 | 1,329,992.617 | 1.500 | 1.800 | 293.091 | -3,989.978 | -3,696.887 |

Bridge closes to **26,593.727 → 17,226.077**, difference **-9,367.650**. Unexplained residual **-0.000000** at retained precision. The opening **12,881.284** impairment affects common book and BVPS only in this E model; it is not included as Y1 P&L, recurring provision or tax. Financing proceeds and dilution are zero in both cases. NIM compression is captured by yield and funding changes above, not subtracted again. Reduced growth changes average assets and loans. No arbitrary residual allocation.

## F. Existing impairment treatment

All rows here are SENSITIVITY_ONLY. The 3,292 is rounded T04 NPL 21,474 minus allowance 18,182. Exact issuer notes give 21,474.326 − 18,181.887 = 3,292.439; both are reserve coverage arithmetic, not incremental permanent loss. For the E grid gross loans 1,288,128.443 are multiplied by 0.5%, 1%, 2%, 3%. The hypothetical additional opening principal loss is separate from booked and baseline expected losses. Valuation uses no immediate tax or recovery credit; separate tax-realizable column is 80% of gross. Source E E06.scenarioGrid, E07, T04 historicalRecapAlternatives. Historical capital proxy 157,884.939 and stressed RWA 1,575,983.969 = 1,432,712.699 × 1.10. Capital after loss = proxy − full loss; shortfall = max(0, target CAR × stressed RWA − remaining capital). No loss-induced RWA release or current regulatory capital is assumed. Retention payback = shortfall / conditional annual eligible retention. Credit proceeds and dilute shares once, without deducting the funding need as a second loss.
| Stress | Gross loss | If tax realized | Remaining cap | RWA | CAR % | 8% shortfall | 10% shortfall | 10% shares @15,090 | 10% shares @14,640 | 10% dilution % @15,090 | 10% RWA reduction | Years @14,000 |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 0.5% | 6,440.642 | 5,152.514 | 151,444.297 | 1,575,983.969 | 9.610 | 0 | 6,154.100 | 407826354 | 420362000 | 3.893 | 61,540.997 | 0.440 |
| 1.0% | 12,881.284 | 10,305.028 | 145,003.655 | 1,575,983.969 | 9.201 | 0 | 12,594.742 | 834641610 | 860296577 | 7.655 | 125,947.419 | 0.900 |
| 2.0% | 25,762.569 | 20,610.055 | 132,122.371 | 1,575,983.969 | 8.383 | 0 | 25,476.026 | 1688272122 | 1740165732 | 14.360 | 254,760.263 | 1.820 |
| 3.0% | 38,643.853 | 30,915.083 | 119,241.086 | 1,575,983.969 | 7.566 | 6,837.631 | 38,357.311 | 2541902634 | 2620034887 | 20.157 | 383,573.108 | 2.740 |

| T04 loss | Screen % | Capital after | Stressed RWA | CAR % | Shortfall | Shares @14,640 | Dilution % | Book/share post-funding | RWA reduction | Retention years |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 3,292.000 | 8.000 | 154,592.939 | 1,575,983.969 | 9.809 | 0 | 0.000 | 0.000 | 15,267.512 | 0 | 0.000 |
| 3,292.000 | 10.000 | 154,592.939 | 1,575,983.969 | 9.809 | 3,005.457 | 205,290,810.123 | 1.998 | 15,254.974 | 30,054.575 | 0.247 |
| 12,881.284 | 8.000 | 145,003.655 | 1,575,983.969 | 9.201 | 0 | 0.000 | 0.000 | 14,315.131 | 0 | 0.000 |
| 12,881.284 | 10.000 | 145,003.655 | 1,575,983.969 | 9.201 | 12,594.742 | 860,296,577.199 | 7.872 | 14,340.704 | 125,947.419 | 1.037 |
| 38,643.853 | 8.000 | 119,241.086 | 1,575,983.969 | 7.566 | 6,837.631 | 467,051,323.238 | 4.433 | 11,884.292 | 85,470.392 | 0.563 |
| 38,643.853 | 10.000 | 119,241.086 | 1,575,983.969 | 7.566 | 38,357.311 | 2,620,034,887.309 | 20.648 | 12,351.870 | 383,573.108 | 3.157 |

Only 1% conservative and 3% downside use the opening grid losses in the integrated valuation. Downside adds 38,357.311 capital at 14,640 and issues shares. The conservative case has no recap. D3 shows full-case values, not marginal impairment-only effects. No isolated intrinsic-value delta was retained for 3,292 / 6,440.642 / 25,762.569. Do not charge the coverage gap, current gross bad-loan stock, off-book old principal, reserve usage and future baseline provision as separate new permanent losses.
| Cohort case | NPL severity % | G2 migration/severity % | Performing migration/severity % | Net NPL proxy | G2 loss | Performing loss | Gross uncovered proxy |
| --- | --- | --- | --- | --- | --- | --- | --- |
| moderate | 70.000 | 25 / 40 | 1 / 40 | 0 | 1,700.330 | 4,998.454 | 6,698.783 |
| severe | 95.000 | 75 / 65 | 5 / 60 | 2,222.163 | 8,289.107 | 37,488.402 | 47,999.672 |

E06 cohort formulas: NPL residual = max(0, proxy NPL × severity − proxy reserve); G2 and performing loss = population × migration × severity; performing population = gross loans less proxy NPL and watchlist. Unverified allocation, recoveries and baseline overlap prevent treating the disjoint proxy as an additional loss to the grid. T04 stock-flow NPL formation proxy is 15,310 = 21,474 − 14,027 + 7,863, with no cures, sales or perimeter offsets identified.

## G. Native requirements and schemas

| Input | Clause | Exact implementation path | Shape / requirement | Rejection | Retained MBB | Limitation |
| --- | --- | --- | --- | --- | --- | --- |
| foundation | VA09/18, BR03/05 | src/domain/current-scoring/valuation-research-v12.ts:70–112 · evaluateBoundedReturn | Affirmatively qualified book and operating return basis. | BOUNDED_DEPENDENCY_UNQUALIFIED:foundation | [15594.464535653722, 15594.464535653722] · SENSITIVITY_ONLY | Opening book quantified, recurring supported funding/return foundation missing. |
| growth | VA18, BR05, JQ03–04 | src/domain/current-scoring/valuation-research-v12.ts:70–112 · evaluateBoundedReturn | Each of five annual growth factors bound and >−1. | BOUNDED_DEPENDENCY_UNQUALIFIED:growth | [0.03418391771313711, 0.15214363840104772] · SENSITIVITY_ONLY | Joint cost of funds and capital calibration. |
| entitlement | VA09, RR18 | src/domain/current-scoring/valuation-research-v12.ts:70–112 · evaluateBoundedReturn | Comparable basis and no double dilution. | BOUNDED_DEPENDENCY_UNQUALIFIED:entitlement | [1, 1] · QUALIFIED | Qualified retrospective basis only. |
| dilution | VA18, BR05, RR18 | src/domain/current-scoring/valuation-research-v12.ts:70–112 · evaluateBoundedReturn | Yearly nonnegative dilution inside qualified bounds. | BOUNDED_DEPENDENCY_UNQUALIFIED:dilution | [0, 0.2602145169195198] · SENSITIVITY_ONLY | Future stress financing size and terms unsupported. |
| distribution | VA18/19, BR07 | src/domain/current-scoring/valuation-research-v12.ts:70–112 · evaluateBoundedReturn | ZERO_CREDIT forces zero DPS; otherwise require finite qualified bounds. | BOUNDED_DEPENDENCY_UNQUALIFIED:distribution | [0, 0] · QUALIFIED | Zero credit qualified, future positive distributions not carried. |
| relative_multiple | VA19, BR05 | src/domain/current-scoring/valuation-research-v12.ts:70–112 · evaluateBoundedReturn | Selected factor ≤1 and bounded; a qualified bounded contraction comparator is needed. | BOUNDED_DEPENDENCY_UNQUALIFIED:relative_multiple | [0.19046229330509784, 1.543030957373516] · SENSITIVITY_ONLY | Exit contraction lacks affirmative funding/exit calibration. |
| terminal_stub | VA18, RR18, BR05 | src/domain/current-scoring/valuation-research-v12.ts:70–112 · evaluateBoundedReturn | Positive, inside supported bounds, with exact five-year terminal date. | BOUNDED_DEPENDENCY_UNQUALIFIED:terminal_stub | [0.9179623615728214, 1.0] · SENSITIVITY_ONLY | Loss/proceeds/start-share adjustment not qualified. |
| funding_downside | BR03/05, JQ03–06 | src/domain/current-scoring/valuation-research-v12.ts:70–112 · evaluateBoundedReturn | Material QUALIFIED field with rationale and usable refs. | BOUNDED_DEPENDENCY_UNQUALIFIED:funding_downside | [0, 1] · SENSITIVITY_ONLY | Retained 0–1 is a sensitivity placeholder, not a cost interval. |
| cash_basis | VA09/21 | src/domain/current-scoring/valuation-research-v12.ts:70–112 · evaluateBoundedReturn | Every material extra declared by the model needs qualified support. | BOUNDED_DEPENDENCY_UNQUALIFIED:cash_basis | 'none' · QUALIFIED | Cutoff retrospective only; production and historical PIT distinct. |
| Uncertainty set | BR04/05, SS05–08 | src/domain/current-scoring/valuation-research-v12.ts:93–145 | Full range requires complete qualified set, ordered bounds and interior. Selected case still needs eligible refs, coherent plausible alternatives and no material unresolved exclusion. | ECONOMIC_UNCERTAINTY_SET_UNQUALIFIED; SELECTED_CASE_ALTERNATIVES_OR_MATERIAL_RISKS_UNRESOLVED | SENSITIVITY_ONLY; complete=false; excluded=[] | An unrelated incomplete endpoint is sensitivity; material mechanisms still must qualify. |
| Selected conservative return | BR05, SS07 | src/domain/current-scoring/valuation-research-v12.ts:126–171 | Explicit CONSERVATIVE_CASE and named supported bounded path, independentlySupported and no adverse veto. | SELECTED_CONSERVATIVE_RETURN_UNQUALIFIED; NO_DEFENSIBLE_RETURN_CONCLUSION; BOUNDED_COUNTEREVIDENCE_UNRESOLVED; MATERIAL_COMMON_DEPENDENCY_ADVERSE_VETO | conservative; independent=false; factor 0.664902; stub 0.917962; ZERO_CREDIT | Affirmative funding/downside/dilution/exit case. |
| Impairment and loss bridge | VA20, JQ05–06 | src/domain/current-scoring/valuation-research-v11.ts:18–23, :141–171 | Finite positive value, impairmentReviewed, refs and reasoned bridge. INCREMENTAL_ESTIMATE needs positive finite per-share loss; REFLECTED_IN_MODEL and NO_MATERIAL_RESIDUAL omit separate loss. | CONSERVATIVE_VALUE_AND_IMPAIRMENT_REVIEW_REQUIRED; MATERIAL_IMPAIRMENT_ASSESSMENT_REQUIRED | 11,685.667529; impairmentReviewed=false; assessment absent | Book/ongoing/residual loss and matched capital recovery. |
| Cross-check | VA22, RR11/12/17 | src/domain/current-scoring/valuation-research-v11.ts:14–18, :155–164 | Same rubric/model/date, cutoff-eligible refs and reason; no material contradiction. Single reproducible A model permitted. | MODEL_CROSS_CHECK_UNRESOLVED; COUNTEREVIDENCE_BLOCKS | PRIMARY A crossCheck RESOLVED for arithmetic, B absent | Shared-input RI/DCF reconciliation does not establish terminal spread. |
| Canonical band | VA01/04/05, BR06 | src/domain/current-scoring/valuation-research-v11.ts:148–172; src/domain/current-scoring/valuation-research-v12.ts:153–165 | Integer existing band, basis price and shares, rationale and adjacent alternatives; stronger evidence where applicable. A ceilings 6/6/3. | NO_ANALYST_BAND_PROPOSED; CANONICAL_BAND_OR_CEILING | proposal=null for all three retained v2.2 rows | No defensible selected band was submitted. |
| Amendment, market, horizon | VA08/09, RR01/02/13/18 | src/domain/current-scoring/valuation-research-v20-campaign.ts:66–93, :134–145; src/domain/current-scoring/valuation-research-v12.ts:62–69 | Exact v2.2 amendment hash, freeze/review, market and entitlement, five-year horizon. | WP5_FEASIBILITY_AMENDMENT_UNBOUND; DATA_FREEZE_OR_PROPOSAL_REVIEW_BINDING; FIVE_YEAR_HORIZON_REQUIRED; INVESTOR_ENTITLEMENT_OR_TERMINAL_BASIS_UNQUALIFIED; BOUNDED_MODEL_OR_MARKET_BINDING | b1eb7056…; 18,300 / 10,068,749,885; 2031-11-30 | Retrospective qualification does not establish PIT or production authority. |

Exact local type excerpts. Current active clause source `docs/03 SCORING/WP5_HISTORICAL_VALUATION_FEASIBILITY_AMENDMENT_v2.2.md`. Native computes the zero-credit IRR as (multipleFactor × terminalFactor × product[(1+growth)/(1+dilution)])^(1/5) − 1. With distributions, it solves the resulting NPV. Financial statement and economic plausibility checks remain independent workpaper/review duties.

BR schema at src/domain/current-scoring/valuation-research-v12.ts:6

```typescript
const keys = ["foundation", "growth", "entitlement", "dilution", "distribution", "relative_multiple", "terminal_stub", "funding_downside"] as const;
type Key = typeof keys[number];
type Evidence = { status: "QUALIFIED" | "UNBOUNDED" | "SENSITIVITY_ONLY"; refs: string[]; rationale: string };
type Interval = readonly [number, number];
type Path = { id: string; years: { growth: number; dilution: number }[]; multipleFactor: number; equivalentDps: number[];
  terminalFactor: number; role: "LOWER" | "INTERIOR" | "UPPER" };
type Dependency = Evidence & { material: boolean; bounds?: Interval };
type Proposal = { points: number; band: string; basisPrice: number; basisShares: number;
  rationale: string; higher: string; lower: string; strongerEvidence: boolean };
export type BoundedReturn = {
  issuer: string; cutoff: string; informationCutoff: string; model: string; terminal: string;
  marketPrice: number; shares: number; shareBasis: string;
  distribution: "ZERO_CREDIT" | "QUALIFIED_DISTRIBUTIONS";
  dependencies: Record<Key, Dependency> & Record<string, Dependency>;
  uncertainty: Evidence & { complete: boolean; boundaryLogic: string; coherence: string; excluded: { scenario: string; reason: string; material: boolean }[] };
  investorEntitlement: { comparableBasis: boolean; noDoubleDilution: boolean; rationale: string };
  counter: Evidence & { materialContradiction: boolean };
  paths: Path[];
  scoringBasis?: "QUALIFIED_RANGE" | "CONSERVATIVE_CASE";
  conservativeCase?: Evidence & { scenarioId: string; independentlySupported: boolean };
  proposal: Proposal | null;
};

```


Model checks and impairment schema at src/domain/current-scoring/valuation-research-v11.ts:12

```typescript
type Model = Omit<Original, "crossCheckResolved" | "proposals" | "counterevidence"> & {
  rubric: Id; route: "A" | "B"; cutoff: string;
  proposal?: NonNullable<Original["proposals"][Id]>;
  crossCheck: { rubric: Id; model: string; status: "RESOLVED" | "NOT_MATERIAL" | "MATERIAL_CONTRADICTION";
    refs: string[]; reason: string; commonAssumptions?: string[] };
  counterevidence: Original["counterevidence"] & { commonDependency?: string };
  impairmentAssessment?: {
    treatment: "REFLECTED_IN_MODEL" | "INCREMENTAL_ESTIMATE" | "NO_MATERIAL_RESIDUAL" | "MATERIAL_UNMODELED";
    refs: string[];
    lossBridge: string;
    incrementalLossPerShare?: number;
  };
  dividendCredit?: "ZERO_CREDIT" | "QUALIFIED_DISTRIBUTIONS";
  returnForm?: "ORDINARY" | "SCALE_FREE_ZERO_CREDIT";
  scaleFree?: { foundation: { comparable: boolean; description: string; refs: string[] };
    base: Path; moderate: Path; downside: Path; upside: Path };
};
```


Campaign inputs and binding at src/domain/current-scoring/valuation-research-v20-campaign.ts:8

```typescript
type Id = typeof valuationIds[number];
type Estimate = Omit<Assumption, "qualification" | "classification"> & {
  classification: "ANALYST_ESTIMATE"; alternatives: string; historicalAnchor: string; externalAnchor: string | null;
};
type Model = NonNullable<ValuationReviewV11["routes"]["A"][Id]>;
type Proposal = {
  freeze: string; revision: 0 | 1; previousProposal?: string;
  cutoff: string; ticker: string; terminal: string;
  market: ValuationReviewV11["market"];
  confidence: ValuationReviewV11["confidence"];
  estimates: Estimate[];
  returnBasis?: {
    shareBasis: string; proRataNeutral: boolean; noDoubleDilution: boolean;
    terminalExtension: string; cashTiming: string; refs: string[];
  };
  boundedReturn?: BoundedReturn;
  feasibilityAmendment?: string;
  models: ValuationReviewV11["routes"]["A"];
  provisionalForecast?: { amendment: string; rows: Partial<Record<Id, Partial<Record<"A" | "B", ForecastRoute>>>> };
};
```

v11 ordinary dependency statuses FACTUAL, QUALIFIED_ESTIMATE, BOUNDED_ESTIMATE are accepted with fresh model/rubric/cutoff scope, usable refs and finite numerical values and rationale. Campaign estimates use ANALYST_ESTIMATE with historicalAnchor, alternatives and nullable externalAnchor. Provisional v2.1/v2.2 requires selected case, plausible bands, counterevidence, confidence, expiry/update triggers and independent review before effective coverage. See v11 lines 30,75–102 and v20 lines 210–308. Retained v2.2 receipt `docs/fundamental-data-engine/wp5-historical-feasibility/2026-12-14/WP5_V22_ACTIVATION_VALIDATION.json`.

Source lineage for selected published/broker facts and forecast anchors. Broker market snapshot observations are FACT as published estimates, not audited FS. Future broker figures retain FORECAST classification.
| Evidence | Public date | Report locator | Retained numeric fields (original units) | Archive |
| --- | --- | --- | --- | --- |
| BOND | 2026-10-28 | p16 10-year row; October 13 par observation | MarchRetainedAuctionProxy=0.0411; SeptemberTradedYield=0.04461; tenYearParYield=0.04473 | outputs/vn30-rollout/acceptance/mbb-2026-11-30/MBB_WP5_ESTIMATION_PILOT/BOND.pdf |
| ERP | 2026-01-05 | p47 Vietnam row | countryRiskPremium=0.039; matureEquityPremium=0.0423; sovereignDefaultSpread=0.0256; totalEquityPremium=0.0813 | https://pages.stern.nyu.edu/~adamodar/pdfiles/country/val2dayEurope2026.pdf#page=47 |
| MACRO | 2026-11-06 | p18 IMF CPI table; medium-term forecasts through 2031 | 2030AverageCpi=0.042; 2031AverageCpi=0.038 | outputs/vn30-rollout/acceptance/mbb-2026-11-30/MBB_WP5_ESTIMATION_PILOT/MACRO.pdf |
| MAS | 2026-11-23 | p1 Key Indicators and forecast tables | 12MonthPublishedBeta=0.9; 2027CommonEarningstn=41.032; 2027LoanGrowthEstimate=0.298; 2027Niitn=87.499 | https://masvn.com/api/attachment/file/1795418059377-EN_MBB_3Q26_Forecastreview_report.pdf |
| TCBS | 2026-11-09 | pp6, 10; earnings and peer context | 2027CreditCostEstimate=0.015; 2027Niitn=82.769; 2027NimEstimate=0.039; Q3AssetYield=0.088; Q3CreditCost=0.017; Q3FundingCost=0.051; Q3Nim=0.042 | outputs/vn30-rollout/acceptance/mbb-2026-11-30/MBB_WP5_ESTIMATION_PILOT/TCBS.pdf |
| VIETCAP | MISSING exact retained date | 9M 2026 vs 9M 2025 group earnings table; asset-quality text | nii9Mtn=49.643; nonNi9Mtn=9.313; opex9Mtn=15.494; pbt9Mtn=30.518; ppop9Mtn=43.462 | https://www.vietcap.com.vn/trung-tam-phan-tich/mbb-thu-nhap-lai-thuan-tich-cuc-va-chi-phi-hoat-dong-duoc-kiem-soat-tot-thuc-day-tang-truong-loi-nhuan-chat-luong-tai-san-giam-bao-cao-kqkd |

## H. Evidence completeness matrix

| Dependency | Availability | Numerical input / range | Remaining qualification gap |
| --- | --- | --- | --- |
| Historical earnings normalization | AVAILABLE_DERIVED | FY25 25,692.554 / 22,762.391; March 24,912.720–26,778.939 | Different normalization policies and reviewed period. |
| Historical credit cost | AVAILABLE_DERIVED | FY23 1.141%, FY24 1.374%, FY25 1.472% loan-only | Group P&L provision differs. |
| Conservative credit cost | AVAILABLE_ESTIMATE | Y1–5 1.80/1.70/1.60/1.60/1.60%; Y1 23,939.867 | Sensitivity-only under retained downside. |
| Current common equity | AVAILABLE_DERIVED | 157,016.763 as at Sep 30 = 164,141.608 − 7,124.845 | No November accounting snapshot. |
| Historical regulatory capital | AVAILABLE_FACT | 157,901.461 FY25; stress proxy 157,884.939 | Proxy and reported numerator differ. |
| Historical RWA | AVAILABLE_FACT | FY25 1,432,712.699 group; stressed 1,575,983.969 | Scenario held flat after stress. |
| Current regulatory capital | MISSING | No qualifying June/Sep/Nov consolidated capital or CET1 | June formal deferral. |
| Current RWA | MISSING | No current denominator | Cannot infer from accounting equity or loan balance. |
| Capital generation | PARTIALLY_AVAILABLE | 27,329.888 standalone profit, 8,054.999909 paid and 29.473% payout | Regulatory eligibility and current distributability not proven. |
| Funding capacity | AVAILABLE_ESTIMATE | 993,988.042 base deposits; 122,807.124 / 89,690.788 Y1 pool growth | Wholesale shadow accounting perimeter. |
| Funding downside | AVAILABLE_SENSITIVITY_ONLY | 4.45% / 6.40% conservative costs; −94,958.644 three-month accounting gap | Timing, rate and regulatory resilience scenario not qualified. |
| Capital-constrained growth | PARTIALLY_AVAILABLE | E loan growth and accounting retention screen; Y1 conservative loan growth 6.5% | Current eligible capital, RWA migration and retained capital calibration. |
| Capital shortfall | AVAILABLE_SENSITIVITY_ONLY | 10% screen grid 6,154.100–38,357.311 | Dated proxy and stress, not actual shortfall. |
| Dilution | PARTIALLY_AVAILABLE | 10,068,749,885 retrospective shares; T04 10% screen downside conditional voting dilution 20.648% | Future issuance and pricing not qualified for scenario. |
| Allowance reconciliation | PARTIALLY_AVAILABLE | FY22–25 and H1 fully reconciled; Q1/9M partial | Q1 close/other and 9M exact customer-loan charge/FX missing. |
| Historical write-offs | AVAILABLE_FACT | 4,412.070 / 6,622.439 / 9,396.915 / 12,185.137 FY22–25 reserve use; 4,184.760 H1 | Reserve use is the observed proxy. |
| Historical recoveries | AVAILABLE_FACT | 1,648.266 / 1,711.016 / 2,451.560 / 4,141.692 FY22–25 cash; 1,565.193 H1 | Different loan vintages, 9M broker recovery income separate. |
| Conservative earnings bridge | AVAILABLE_DERIVED | 26,593.727 → 17,226.077; −9,367.650; residual 0 | Forecast arithmetic reproduced, no native promotion. |
| Modeled impairment | AVAILABLE_SENSITIVITY_ONLY | 3,292 / 6,440.642 / 12,881.284 / 25,762.569 / 38,643.853 | Coverage scenario and severity grids kept separate. |
| Residual permanent impairment | MISSING | No qualified amount beyond booked and recurring loss | No matched net cohort LGD or associated capital restoration. |
| Terminal distributable capital | PARTIALLY_AVAILABLE | Terminal model payout 62.25% central / 58.54% conservative vs 29.47% standalone historic proxy | Model implied, capital/reinvestment and actual scope not interchangeable. |
| Exit valuation multiple | AVAILABLE_SENSITIVITY_ONLY | Central 1.2779× approx., conservative 0.7803×; T03 1.10×/1.00×/0.85× | Funding- and dilution-adjusted selected contraction unqualified. |

## I. Exact missing inputs and limitations

- **Current regulatory capacity.** Missing contemporaneous consolidated numerator and RWA, CET1 composition, eligibility of incremental retained earnings and funded risk-weight growth. Keep June admission deferral, March-vs-June and standalone-vs-consolidated distinctions.
- **Funding and distributions.** Missing independently anchored tenor/funding-pool rates, marginal cost curve under adverse conditions, accessible liquidity perimeter, regulatory LDR, full parent distributable and retained regulatory profit bridge, and scenario-specific dilution conditions. Use dated model assumptions only as labeled.
- **Credit cohorts.** Missing linkage among G2 migration/cures, workout cash, collateral disposal, coverage allocation, restructuring/VAMC, provision already embedded and incremental net permanent loss. Q1 and 9M allowance components remain incomplete. Gross historical recoveries do not identify current cohort recovery.
- **Market and entitlement.** Entry market and November share basis are eligible for this retrospective scope. December event outcome and registration/rights proof are separate. No backdating, no formal production admission and no new native result.
- **Validation distinction.** The existing v2.2 diagnostic has three OPEN rows. Reported issuer facts, calculated values, forecasts and stress cases are disclosed for CIO work and do not become qualified scoring operands by inclusion here. Neither proposed CIO methodology is designed or implemented in this extract.
