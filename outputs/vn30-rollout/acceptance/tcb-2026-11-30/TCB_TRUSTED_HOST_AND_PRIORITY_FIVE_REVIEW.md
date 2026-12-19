# TCB trusted host and priority five review

**Checkpoint for 30 November 2026.** Market candidate validated in the retained read-only composition. Live admission awaits authorization to bind the TCB capture in the trusted operator. Both BANK consumer approvals remain conditional. The five TCB rubrics retain N/R. The CIO can review the completed calculations below.

## Trusted host and next authorization

The installed operator `tools/scoring/acb-november-market.mjs` uses fixed ACB capture, date, price and security assertions, then injects its capture into `VersionStandingAuthority.catalogs.cafef` and calls `admitCafefAdditiveObservation`. The candidate builder and admission service already take a ticker-specific spec. There is no installed external ticker parameter or registered live TCB composition at this entry point. The existing CaféF v2 registered decision approves adapter code and purpose. Catalog trust is supplied by the host. The read-only TCB classification is APPROVED_STANDING_SOURCE for the exact capture in its test catalog. SQLite contains no live link for the prepared TCB identity.

**Owner statement for the bounded host change and admission**

> Approve exact TCB CaféF v2 trusted-host binding b338057a9cb3d4716d2bdecfa5ac91fa90046f192cd9da4f1df070d6f0a3a964 for the TCB/HOSE 2026-11-30 raw close. Authorize configuring the existing governed operator for this pinned observation and admitting it through the existing service with actual receipt time preserved for current-knowledge valuation. Historical PIT and production activation are excluded.

The proposed operational authorization binds the JSON below. SHA-256 uses the existing canonical control digest. The statement uses the owner's authority over the live host configuration. The existing CaféF service continues to apply its registered version check.

```json
{
  "scope": "TCB_CAFEF_V2_RAW_CLOSE_HOST_BINDING",
  "ticker": "TCB",
  "exchange": "HOSE",
  "securityId": "2a3c69b1-08aa-473c-bbd5-92d096a0d23a",
  "session": "2026-11-30",
  "value": "20350",
  "unit": "VND_PER_SHARE",
  "source": {
    "path": "data/market-history/cafef/TCB.json",
    "sha256": "5d20114252db02822b0638ef2fb18ed2396bfab3d5de631663ea9324b1a95182"
  },
  "profile": {
    "path": "docs/fundamental-data-engine/acb-formal-blocker-resolution/2026-11-30/ACB_CAFEF_STANDING_PROFILE.json",
    "sha256": "f5918fc636edb5dea221fb3fd09795b9667026e28d960161b1e6e1f0e833b57f"
  },
  "versionAuthority": {
    "payloadHash": "24df33f6b064d92b5b350a6b53279f9a33b0df2866ed5f9d27921603a376112f",
    "registration": {
      "path": "docs/fundamental-data-engine/acb-final-admission-infrastructure/2026-11-30/CAFEF_V2_REGISTERED_OWNER_DECISION.json",
      "sha256": "d414975b4e4520f90fdcdfaf2621f7912db1366d1cc4fee2df8b89bb470ff07e"
    },
    "scope": "CAFEF_RAW_CLOSE_VALUATION_ADDITIVE_SCHEMA_V2"
  },
  "existingOperator": {
    "path": "tools/scoring/acb-november-market.mjs",
    "sha256": "3da8d4da26c3a95c716f3c3381918563b48a1d43d4992e84d2980f801080be5f"
  },
  "market": {
    "hash": "b1a6bebec89852979dc177b074f30d0ba81582296aa331715654122fc53a9df7",
    "id": "cafef-market:86264da62ed8b759a5b779ba8dfec6288d333bff2923a24c123a98b3abfb83e6",
    "identityKey": "d86bb77cc6d5e65ecb3bb83676e1240f25cc401487f0dda715b17a326fce2783",
    "rawHash": "5d20114252db02822b0638ef2fb18ed2396bfab3d5de631663ea9324b1a95182"
  },
  "originalReceivedAt": "2026-12-02T15:01:49.867618+00:00",
  "knownAt": "2026-12-02T15:01:49.868Z",
  "historicalPIT": false
}
```

The observation points to `/prices/1/raw/GiaDongCua`, VND 20,350/share. Original receipt is `2026-12-02T15:01:49.867618+00:00`; the service clock representation is `2026-12-02T15:01:49.868Z`. Historical PIT eligibility remains false. The original WR01 freeze exclusion persists.

**Prepared consumer subjects.** Canonical digests and market payload identity match. Applicability still requires the actual live linkage and readback. These are the existing conditional statements for that checkpoint.

> Approve exact TCB BANK share-action acceptance 25fc0f300af8028bbf40136f96ef19ac497e99bbf44af9446bbbe3bb9a883ab1 for 2026-11-30 under COMPANY_ASSESSMENT_ONLY.

> Approve exact BANK Company Assessment dataset admission 7e3a2ac8c229c4119a51fefdb29716d1bf6b65b76ab3108eef1cb9e1634b9396

## BQ-EQ

| FY | ACB reported ROE | ACB normalized end-book ROE | TCB retained consolidated group average-book ROE |
|---|---:|---:|---:|
| 2022 | 26.20% | 18.73% | Unavailable in cited series |
| 2023 | 24.57% | 20.14% | 14.85% |
| 2024 | 21.23% | 17.14% | 15.57% |
| 2025 | 17.45% | 14.84% | 15.85% |

The TCB group series provides historical context. The substitution used FY2025 common-income/end-book, with 16.01% separately retained as the average-book reference. ACB removed written-off recoveries and normalized credit cost to 65 bp. TCB removed VND 1,354.286bn recoveries from VND 25,254.851bn owner income, used VND 664,785.558bn average core loan exposure and charged the incremental loss in full over VND 170,044.504bn ending common book. The resulting 0.67% / 0.79% / 0.92% credit cases yield **14.06% / 13.58% / 13.08%**. Possible funding pressure of VND 3,042.39bn can reduce the proxy by 1.79 pp.

ACB used an analyst equity hurdle of 14–17%, with no separately retained risk-free/ERP/beta decomposition in this route. FY2025 spread was −2.16 to +0.84 pp, and 14% was representative terminal ROE. TCB tested October risk-free 4.46% less 2.40% country default-spread adjustment, and total ERP 7.92% times issuer beta 1.10 (10.772% Ke), spanning 9.98–11.56% under beta sensitivity. SHS 12.6% is a separate issuer reference. The common currency/maturity sovereign anchor, country adjustment and market ERP can be reused for banks when date, currency and risk basis align. Beta and issuer-specific exposure or adjustments require issuer justification. Avoid a second country premium. TCB spread across cases was +1.52 to +4.08 pp against the October range and +0.48 to +1.46 pp against 12.6%, before the funding sensitivity.

**Equal standard.** ACB Route B, 3/8 Average economics, CONFIRMED_CURRENT, used the four-year normalization and Q3 provision deterioration with a reviewed hurdle interval. TCB can use the same interval-based fallback. Its current common earnings adjustments and funding-cost incidence can move the spread across zero and the old hurdle lacks a reviewed November bridge. The unresolved requirement is a directionally stable range for normalized common economics against a date-compatible hurdle. This is an economic calibration issue.

## FH-STRESS

All amounts in VND bn. ACB starts with H1 consolidated capital/RWA 100,347.09/845,674.17 and parent 86,774.23/826,234.58. Q3 first-month assets/liabilities 201,427.86/384,533.07 precede behavioral rollover. Moderate, severe and tail use customer/wholesale rollover of 85%/50%, 60%/25%, 50%/0%, credit loss rates 0.3%/0.6%/1%, earnings pressure 5%/10%/15% on 9M NII of 22,969.20, annual replacement premium 2%/4%/5% on the positive 30-day gap and RWA shocks 3%/6%/9%. No unverified liquidity contribution. The earnings pressure is a capital deduction, with no positive earnings absorption credit.

| ACB case | Residual funding deficit | Credit loss | Earnings pressure | Funding premium | Post-stress capital consolidated / parent | Stressed RWA consolidated / parent | CAR consolidated / parent |
|---|---:|---:|---:|---:|---:|---:|---:|
| Moderate | -80,005.14 | 2,296.84 | 1,148.46 | 0.00 | 96,901.79 / 83,328.93 | 871,044.40 / 851,021.62 | 11.12% / 9.79% |
| Severe | 12,075.67 | 4,593.69 | 2,296.92 | 39.70 | 93,416.79 / 79,843.93 | 896,414.62 / 875,808.66 | 10.42% / 9.12% |
| Tail sensitivity | 70,321.32 | 7,656.14 | 3,445.38 | 288.99 | 88,956.58 / 75,383.72 | 921,784.85 / 900,595.70 | 9.65% / 8.37% |

TCB starts with approximate Q3 consolidated capital/RWA of 199,077.90/1,327,186.00 derived from rounded 15% CAR. First-month liabilities are 183,911.26. No refinancing credit or earnings absorption was assumed. Q3 PBT of 10,375 is a scale check. The conditional funding rate was 0.46% with no positive first-month gaps, so no premium applies.

| TCB case | First-month asset haircut | Funding deficit | Credit loss / share of Q3 PBT | RWA shock / stressed RWA | Post-stress capital | CAR |
|---|---:|---:|---:|---:|---:|---:|
| Observed worsening, no refinancing assumed | 5.00% | -63,730.86 | 473.00 / 4.56% | 4.20% / 1,382,927.81 | 198,604.90 | 14.36% |
| Historical credit sensitivity, no refinancing assumed | 10.00% | -50,697.07 | 1,652.38 / 15.93% | 15.30% / 1,530,245.46 | 197,425.52 | 12.90% |

**Equal standard.** The retained substitution explicitly exercised Method A's bounded vulnerability calculation. It found first-month surplus in both cases and a separate three-month position of +5,855.67bn and −13,763.57bn at 5% and 10% haircuts. The retained result stops at diagnostic outputs. ACB could select **Material stress vulnerability, 2/5, CONFIRMED_CURRENT** because its severe assumptions linked the observed 2,423bn rise in problem loans to a 4,593.69bn modeled loss and a stressed same-scope parent CAR of 9.12% against the 9.25% model reference, while consolidated headroom stayed positive. TCB's 473bn provision move and 1,652.38bn historical credit shock lack that demonstrated severity bridge; the three-month shortfall is unpaired with same-horizon funding cost and loss absorption, and 15% is an observed baseline. Standalone headroom is unavailable in this substitution. A credible bounded link from the observed exposures to joint losses and funding pressure against usable capital would suffice for Method A. Full internal ICAAP was unnecessary for ACB and is unnecessary here.

## VAL-PRIMARY, VAL-RET and VAL-MOS

ACB opening BVPS was VND 17,919.64 on 5,804,421,957 shares. TCB opening BVPS was VND 17,600.97 on 10,629,355,539 shares. ACB used a 10.5% modeled buffer and 50% retained earnings recognition. TCB projected NIM 3.5%, NFI/NII 35.98% and CIR 31.9%, with loans as earning assets and deposit growth tracking RWA. All TCB cases are parameter sensitivities.

| Case | Ke / terminal ROE / g | RIM / justified P/B, VND | Year 5 modeled CAR | EPS year 1 → 5, VND | Annual return |
|---|---:|---:|---:|---:|---:|
| ACB Bear | 17.00% / 10.00% / 3.00% | 6,596.15 / 8,959.82 | 10.50% | 1,602.07 → 1,874.16 | -8.00% |
| ACB Base | 15.00% / 14.00% / 4.50% | 16,101.53 / 16,213.00 | 10.50% | 2,744.84 → 3,751.25 | 8.29% |
| ACB Bull | 14.00% / 16.50% / 5.50% | 27,517.46 / 23,190.12 | 10.50% | 3,501.97 → 5,583.50 | 20.25% |
| TCB BEAR | 16.00% / 8.00% / 2.00% | 5,260.11 / 7,543.27 | 14.00% | 1,447.06 → 1,802.68 | 4.49% same multiple / -0.07% contraction |
| TCB BASE | 13.00% / 14.00% / 4.20% | 15,983.14 / 19,601.08 | 13.62% | 1,469.41 → 1,732.27 | 3.35% same multiple / -1.16% contraction |
| TCB BULL | 11.00% / 20.00% / 6.00% | 38,103.07 / 49,282.72 | 12.70% | 1,555.99 → 1,964.40 | 4.77% same multiple / 0.20% contraction |

**VAL-PRIMARY.** ACB Expensive, **2/8 CONFIRMED_CURRENT**, used representative RIM VND 16,102 against an eligible VND 19,600 price, supported by a VND 16,213 justified P/B calculation under shared assumptions. The accepted P/B cross-check shares the RIM economics and has no independent thesis in this packet. TCB used the same check. Historical SHS 1.25× multiplied by projected ending book gives VND 32,223 / 24,998 / 25,290 across cases and remains a sensitivity due to date, common book and economics mismatch. TCB's RIM span is VND 5,260–38,103. A stricter 15% CAR screen clips bear growth to 24.83% of assumed growth and changes bear RIM to VND 5,148. The TCB settlement/market binding is an integration issue. Separately, sustainable owner ROE, growth and capital-recognition assumptions still lack an economically supported joint range. The ACB ordinary method fallback is available and has been calculated for TCB as a sensitivity.

**VAL-RET.** ACB ordinary 8% to below 12%, **2/8 CONFIRMED_CURRENT**, used zero dividend credit, VND 19,600 opening price and year-five proceeds VND 12,917.37 / 29,184.74 / 49,290.12. With modeled cash the IRRs were −7.09% / 10.26% / 22.48%. Constant P/E and P/B checks were 6.45% and 12.48%. Representative operating payout/retention 35%/65% was curtailed to zero payout at year five by capital requirements. Terminal g/ROE gives 32.14% representative retention. Future nonproportional issuance was excluded from the retained scenario, as a model assumption. ACB bounded IRR separately failed its funding downside and uncertainty-set checks. TCB price-free sensitivities use projected starting EPS as the numeraire, year-five EPS proceeds, 1.0×/0.8× relative terminal multiple, zero dividend credit and zero nonproportional dilution. Operating payout assumptions 75%/70%/70% are clipped by capital (year-five modeled cash DPS VND 0/1,213/1,375), with terminal retention 25%/30%/30%. TCB's price-independent fallback is available for diagnosis. A conservative or zero band needs a defensible return conclusion. Negative and positive sensitivities, an unbounded downside and an unqualified common earnings path leave that conclusion open.

**VAL-MOS.** ACB Poor asymmetry, **0/4 CONFIRMED_CURRENT**, used the accepted VND 6,596 bear RIM and VND 19,600 price, approximately −197%. Conservative inputs were 17% Ke, 10% terminal ROE, 3% growth and the 10.5% capital screen with growth clipping. TCB bear uses 16% Ke, 8% terminal ROE, 2% growth, 0.92% credit cost and initially a 14% capital screen with 60% earnings recognition. The retained VND 5,260 bear RIM and VND 5,148 stricter-screen RIM give arithmetic sensitivities of roughly −287% and −295% if the verified but unadmitted VND 20,350 is used as a diagnostic operand in 1 − price/value. These are reconstructed ratios for CIO review only. No TCB valuation/MOS was accepted. The adverse common earnings, funding and regulatory capital path needs support jointly. ACB's bear-value fallback is methodologically available, with TCB economics and live price binding still unresolved.

## Provenance, preservation and next executable action

- Host paths `tools/scoring/acb-november-market.mjs` under `--admit-v2`, `src/infrastructure/source-admission/versioned-authority.ts` under `classifyEvidence`, and `src/infrastructure/market-boundary/cafef-standing-v2-admission.ts` under `admitCafefAdditiveObservation`. The retained [TCB C4 preflight](c4-adjusted-preparation/TCB_CAFEF_V2_READONLY_PREFLIGHT.json) and [prepared dataset payload](c4-adjusted-preparation/TCB_BANK_DATASET_APPROVAL_PAYLOAD_PREPARED.json) carry the exact link and anchors.
- ACB BQ `docs/fundamental-data-engine/acb-final-23-rubric-research/2026-11-30/ACB_WP1_BUSINESS_QUALITY_RESULT.json` at `/calculations/roe` and the BQ-EQ row. TCB group ROE at `docs/fundamental-data-engine/dfr-05/p2-3-b1-bank-07b94a51/issuers/TCB.json` pointers `/metrics/85`, `/metrics/97`, `/metrics/109`. The [completed calculation output](TCB_PRIORITY_FIVE_CALCULATION_OUTPUTS.json) has the distinct tested FY2025 proxy at `/tcb/bq`, stress at `/tcb/stress`, and valuation at `/tcb/cases`.
- ACB stress `docs/fundamental-data-engine/acb-wp2-financial-health/2026-11-30/ACB_WP2_FINANCIAL_HEALTH_INPUT.json` at `/observed/2026` and `docs/fundamental-data-engine/acb-wp2-financial-health/2026-11-30/ACB_WP2_FINANCIAL_HEALTH_RESULT.json` at `/scenarios/2026`. ACB valuation `docs/fundamental-data-engine/acb-wp5-wp6-wp7/2026-11-30/ACB_WP5_VALUATION_RESULT.json` at `/calculations/1` and `docs/fundamental-data-engine/acb-wp5-wp6-wp7/2026-11-30/ACB_WP5_WP6_WP7_TARGETED_FINAL_CLOSURE_REPORT.md` under B01. Further exact source locators are in the [prior execution report](TCB_PRIORITY_FIVE_ACB_METHOD_REUSE_REPORT.md).
- Read-only SQLite integrity returned `ok`. All 33 protected artifacts matched the C1 byte hashes. The ACB production scorecard matched its canonical digest and retained production receipt. Readback matched 5 ACB/FPT score-body hashes for existing matching IDs. No code, historical release, production record or protected file was written. The review extracted retained results without rerunning the models.

**Next executable action after the exact host authorization:** Configure the existing single-ticker operator for the pinned TCB host binding and dispatch the existing CaféF v2 admission service. Read back the active link and verify the market ID/hash, raw hash, version, exact scope and original receipt against the prepared payload before proceeding to consumer approvals.
