# TCB priority five — ACB method reuse and TCB input substitution

## Tóm tắt cho chủ dự án

Đã tái lập phép tính ACB và chạy cùng cấu trúc tính với dữ liệu và giả định TCB đã lưu. Kết quả TCB nhạy với chi phí vốn, tổn thất tín dụng, tăng trưởng RWA và mức chiết khấu khi thoái vốn. Giá CaféF 20.350 đồng đã vượt kiểm tra v2, nhưng chưa có liên kết tiếp nhận qua host tin cậy. Năm rubric vẫn thiếu căn cứ kinh tế để chốt điểm mới. Không thay đổi kết quả WR01 đã duyệt.

## Verified ACB reference and TCB readiness

ACB November production scorecard acb-company-2026-11-30-cd27478be33df642, body SHA-256 a817615b361b2e4143a013f8600383f0ad4243441015a8781f2ed36256e6b996, matched SQLite and the final production receipt. ACB/FPT retained-publication replay both passed. The exact ACB research and CA01–CA03 approvals are issuer-specific. All five rows were confirmed current; PA05, REJ and historical carry were not used for these five.

| Rubric | ACB route | Direct and Effective | TCB primary disposition |
|---|---|---:|---|
| BQ-EQ | B | 3/8 | GENUINE_TCB_SPECIFIC_ECONOMIC_INSUFFICIENCY |
| FH-STRESS | A_ANALYST_RISK | 2/5 | GENUINE_TCB_SPECIFIC_ECONOMIC_INSUFFICIENCY |
| VAL-PRIMARY | A | 2/8 | GENUINE_TCB_SPECIFIC_ECONOMIC_INSUFFICIENCY |
| VAL-RET | A | 2/8 | GENUINE_TCB_SPECIFIC_ECONOMIC_INSUFFICIENCY |
| VAL-MOS | A | 0/4 | GENUINE_TCB_SPECIFIC_ECONOMIC_INSUFFICIENCY |

**Newly qualified weight: 0 of 33.** BQ-CASH, GQ-FWD and IC-CYCLE remain preserved as C3-ready. Source/consumer integration is a separate blocker; fixing it alone would not qualify these five.

### BQ-EQ · BANK sector-equivalent returns

ACB’s exact FY2022–25 formula reproduced all four normalized end-book return observations. It uses normalized common earnings with a 65 bp credit assumption and written-off recoveries removed, divided by ending common book. FY2025 normalized return was **14.8427%**, or **−2.1573 to +0.8427 pp** against the reviewed ACB 14–17% equity hurdle range. Q3 provision deterioration and representative terminal ROE of 14% informed the current result. No point Ke, precise ROTE or private forecasts required.

TCB used the same end-book structure with FY2025 ordinary earnings, average core loan exposure and comparable credit expense, stripping 1,354.286bn VND recoveries and passing incremental credit charges through with no tax offset. Reported 16.011259% is the separate average-book reference.

| TCB credit anchor | Adjusted common-income proxy, VND bn | End-book return | Spread vs 9.98–11.56% | Spread vs 12.6% |
|---:|---:|---:|---:|---:|
| 0.67% | 23,900.565 | 14.06% | +2.50 to +4.08 pp | +1.46 pp |
| 0.79% | 23,092.872 | 13.58% | +2.02 to +3.60 pp | +0.98 pp |
| 0.92% | 22,248.189 | 13.08% | +1.52 to +3.10 pp | +0.48 pp |

The October TCB Ke references were actually used in sensitivity: (4.46% − 2.40%) + 1.10 × 7.92% = 10.772%; beta sensitivity 9.98–11.56%; SHS model 12.6%. No double CRP. Date, risk exposure and economic calibration for November remain unqualified. A retained VND 3,042.39bn funding stress alone can subtract 1.79 pp on the same end-book proxy if entirely borne by common earnings. That could reverse the low-end positive spread. Sustainable owner economics, funding incidence and materially compatible November hurdle bounds, rather than exact precision, distinguish this from the accepted ACB case.

### FH-STRESS · WP2 v1.2 Method A

The ACB calculator matched every retained FY2025 and current scenario. It separately models first-month rollover gap, replacement premium on a positive gap for 30/365, credit loss, earnings haircut and stressed RWA/headroom. The approved current severe inputs included issuer-specific 60%/25% rollover, 0.6% loss, 10% earnings haircut and 6% RWA increase. Detailed B lacked a qualified funding response; Method A was sufficient without ICAAP.

TCB reran the same calculator with its Q3 first-month ladder, 5%/10% asset haircuts, zero additional refinancing credit, its observed 473bn quarterly provisioning swing and separate 1,652.376bn historical credit shock, and TCB 4.2%/15.3% RWA references. No additional headline-earnings haircut was assumed. Capital is approximate consolidated capital derived from rounded 15.0% CAR on VND 1,327,186bn RWA; standalone headroom and CET1 are unavailable.

| TCB sensitivity | First-month deficit after haircut¹, VND bn | Incremental loss, VND bn | Stressed CAR | Headroom vs observed 15%, VND bn |
|---|---:|---:|---:|---:|
| Observed worsening, no refinancing assumed | -63,730.86 | 473.00 | 14.36% | -8,834.27 |
| Historical credit sensitivity, no refinancing assumed | -50,697.07 | 1,652.38 | 12.90% | -32,111.29 |

¹ Negative deficit is a surplus; conditional replacement premium is zero in these first-month cases. The separate three-month position is +25,474.916bn base, +5,855.673bn at 5%, −13,763.569bn at 10%. No liquidity gap was charged as P&L and no provision buffer was credited twice. Losses are 4.56% and 15.93% of Q3 PBT as scale diagnostics, with no immediate earnings credit in regulatory capital. TCB shows potential vulnerability; the current observations do not calibrate severe incremental credit loss and time-matched funding stress sufficiently to separate vulnerability from available buffers. The 15% observed CAR is not a minimum or a finding of capital failure.

### VAL-PRIMARY, VAL-RET and VAL-MOS · WP5 ordinary Method A

The retained ACB model matched both windows and every case, and the exact shareholder IRR function reproduced the three ordinary zero-dividend-credit results. Current RIM was 6,596 / 16,102 / 27,517 VND/share, base justified P/B 16,213, returns −8.00% / 8.29% / 20.25% on VND 19,600. Retained no-rerating checks are 6.45% P/E and 12.48% P/B. The separately tested bounded return remained sensitivity-only. ACB VAL-MOS used 1 − price / conservative value, about −197%. The close, common book, reviewed entitlement, retained capital mechanics and ordinary analyst assumptions were accepted for that issuer. RIM and P/B used shared economic assumptions, so their agreement alone cannot count as independent corroboration.

The TCB isolated test parameterized the retained ACB model’s issuer settings, preserving the forecast, RIM, payout and capital-growth formulas. It uses TCB Q3 common book 187,086.971bn and the scoped 10,629,355,539-share basis, giving BVPS **VND 17,600.97**. Q3 anchors were NIM 3.5%, NFI/NII 4,210/11,700 and CIR 31.9%. Simplifications: loans proxy earning assets, NFI proxies noninterest income, loan/deposit growth track the scenario RWA assumption, and tax/owner incidence, payout, Ke, terminal return and retention use TCB’s retained hypothetical sandbox settings. None was selected as a future expected value.

| TCB case | Hypothetical RIM / P/B, VND/share | Year-5 modeled CAR | Growth scale in year 1 at 15% screen | Annual same multiple, zero credit | With 20% contraction |
|---|---:|---:|---:|---:|---:|
| BEAR | 5,260 / 7,543 | 14.00% | 0.248 | 4.49% | -0.07% |
| BASE | 15,983 / 19,601 | 13.62% | 1.000 | 3.35% | -1.16% |
| BULL | 38,103 / 49,283 | 12.70% | 1.000 | 4.77% | 0.20% |

At the stricter 15% diagnostic, bear expansion is clipped to 24.8% of the assumed path from year one. That is a modeled capital condition, not proof the bank can achieve the path or an accepted downside valuation. This fresh calculation is distinct from the original historical capital-infeasible TCB bear.

- **VAL-PRIMARY:** The retained SHS TCB historical 1.25× P/B was tested as a reference to book, with outputs retained as a sensitivity, not an approved independent corroboration. Comparable accounting, share basis, vintage and normalized economic cross-check remain unqualified. No defensible valuation range selected.

- **VAL-RET:** The exact IRR function ran without the market quote. Opening projected EPS provides the constant-multiple numeraire; the year-five EPS path supplies proceeds, with 1.0 and 0.8 terminal multiple ratios. Zero dividend credit and zero nonproportional dilution are explicit scenario assumptions. Past distributions were excluded. Contraction reverses the sign in two cases and the per-share forecast cannot be defended as a sustainable range; no N/R was converted to zero.

- **VAL-MOS:** No admitted cutoff price or qualified conservative TCB common value. Hypothetical RIM is reported solely as feasibility output; no TCB MOS or observed-price comparison was performed. No second credit/funding stress deduction.

## Market admission and consumer checkpoint

CaféF v2 replay matched adjusted C4 byte-for-byte. The source remains covered by its approved standing version; v1 suspends on additive schema, v2 validates VND 20,350 for November 30 at actual December 2 knowledge time. Governed admission was not executed: installed live admission host pins ACB, and no trusted TCB catalog composition or exact nonrevoked link exists. Prepared candidate market hash **b1a6bebec89852979dc177b074f30d0ba81582296aa331715654122fc53a9df7**. Original WR01 exclusion and non-PIT status continue.

Read-only Company Assessment Prepare returned NO_ADMITTED_CURRENT_DATASET_AT_CUTOFF and COMPANY_BANK_PURPOSE_BINDING_REQUIRED. The nine-fact conditional BANK plan remains pinned. Existing consumer statements: “Approve exact TCB BANK share-action acceptance 25fc0f300af8028bbf40136f96ef19ac497e99bbf44af9446bbbe3bb9a883ab1 for 2026-11-30 under COMPANY_ASSESSMENT_ONLY.” and “Approve exact BANK Company Assessment dataset admission 7e3a2ac8c229c4119a51fefdb29716d1bf6b65b76ab3108eef1cb9e1634b9396”. These are existing prepared subjects, conditional on the actual market link and exact consumer binding, plus separate later CA01–CA03 approval. [Adjusted C4 readiness and authority artifacts](c4-adjusted-preparation/TCB_C4_ADJUSTED_EXECUTION_READINESS_REPORT.md)

## Executable lineage, permanence and next step

Actual ACB locators: docs/fundamental-data-engine/acb-autonomous-production/2026-11-30/ACB_AUTONOMOUS_PRODUCTION_FINAL_CLOSURE_RECEIPT.json /rubrics; docs/fundamental-data-engine/acb-final-23-rubric-research/2026-11-30/replay.mjs and ACB_WP1_BUSINESS_QUALITY_RESULT.json /calculations/roe; docs/fundamental-data-engine/acb-wp2-financial-health/2026-11-30/ACB_WP2_FINANCIAL_HEALTH_REPLAY.mjs::calculate with INPUT /observed and RESULT /scenarios; docs/fundamental-data-engine/acb-wp5-wp6-wp7/2026-11-30/ACB_RESEARCH_REPLAY.mjs::model and ACB_WP5_VALUATION_RESULT.json /calculations/1, plus the targeted final closure section B01. The published V4 is a separate limited historical result. Shared use of src/domain/current-scoring/valuation-research.ts::shareholderIrr was executed.

TCB locators: docs/fundamental-data-engine/dfr-05/p2-6-tcb-78d7069d/evidence-ledger.json /financials, the same-cutoff C3 matrix /calculations/reserves, /migration, /jointStress and /shares, TCB November 22 TCB_BLOCKER_CLOSURE_REPORT.md Ke and combined Bear/RWA sections, TCB_VALUATION_ECONOMIC_INPUT_REVIEW.json /historical, and TCB sandbox scenario-inputs.json /scenarios/inputs. The [reuse verification](ACB_TO_TCB_APPROVED_SOLUTION_REUSE_VERIFICATION.md) and adjusted C4 hold the approval and version bindings.

For owner review, parameterize the existing BANK calculation entries with a validated ticker-input packet, preserving the approved ACB executables. Route matched ROE, WP2 stress and WP5 current-knowledge valuation before generic N/R remediation. Keep operating assumptions and exact authority issuer-specific. No production code, skill or methodology changed.

**One next executable action:** Bind the verified TCB capture to a qualified trusted host and dispatch the existing admitCafefAdditiveObservation service. ACB’s ticker-specific CLI cannot supply that binding. Verify the resulting nonrevoked link against the prepared payload before obtaining share and dataset approval.

SQLite integrity, ACB/FPT replays and all 33 protected hashes passed. All C3 and adjusted-C4 files matched their starting bytes. No source admission, official score, grant, production write or publication. Original 23/43 partial assessment and both null totals remain unchanged.

[Detailed calculation outputs](TCB_PRIORITY_FIVE_CALCULATION_OUTPUTS.json)
