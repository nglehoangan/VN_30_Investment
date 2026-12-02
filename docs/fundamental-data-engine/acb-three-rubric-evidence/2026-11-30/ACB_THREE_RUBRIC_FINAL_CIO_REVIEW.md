# ACB three-rubric final CIO review

**Economic cutoff 2026-11-30.** The evidence campaign resolved IC-POS. ACB now has **21/23 eligible Effective Scores, 38 points across 95 assessed weight**, and all 23 rubrics have research dispositions. **18 confirmed-current** rubrics contribute 32 points on 82 weight; three provisional contribute six points on 13 weight. Two genuine N/R leave five weight unassessed. All 20 starting Effective Score objects are byte-identical in the integrated ledger.

| Rubric | FY2025 | Direct current | Latest valid | Effective |
| --- | ---: | ---: | ---: | --- |
| IC-POS | 2/4 | 2/4 | 2/4 | **2/4 CONFIRMED_CURRENT**, Method A, confidence 7/10 |
| RG-RISK | N/R | N/R | N/R | **N/R**, reasoned fallback rejected |
| CA-DIST | 0/1, Method A | N/R | 0/1, FY2025 | **N/R**, reasoned fallback rejected and carry blocked |

## Acquisition and analysis

Downloaded and hashed nine public PDFs: ACB FY2025 sustainability, TCBS Q2/2026, RP046, TCB annual and 9M interim, VIB annual, ACBI establishment, ACBS November prospectus and the HNX-origin ACBS listing prospectus. Also retained ACB/VIB interim releases and the navigational responses. The register lists byte counts, exact URLs, timestamp, date bounds and physical pages. The PDFs and HTML are retained in the local ignored evidence store. The scoring packets reference those exact bytes. PDFKit extracted searchable pages and local rendering/OCR recovered VIB's scanned English retail disclosures. ACB FY2025, H1 and Q3 financial statements, parent regulatory capital, governance report, annual report and Resolution 4490 were reused.

The SBV endpoint returned an access error for direct acquisition. The public statistics page and retained issuer/TCBS sources were reviewed as scope references, without inferring a retail/SME denominator. The Vietstock collector reused the original VNM URL contract for ACB and the entire October–November interval. It received HTTP 200 with a zero-byte API body before pagination. The failure receipt is retained and hash-pinned. Public ACB, HOSE-indexed and VSDC disclosures could not close the complete treasury register. [Acquisition register](ACB_THREE_RUBRIC_DOCUMENT_ACQUISITION_REGISTER.json) · [SBV statistics](https://sbv.gov.vn/vi/thong-ke-mot-so-chi-tieu-co-ban)

**IC-POS.** The quantitative delivery, customer access and commercial evidence supports Established Competitive Capability. Exact matched market share and relative unit cost remain unavailable for Direct/PX03. Independent operating context and dated active usage qualify the lower Method A band. [IC-POS report](ACB_IC_POS_EVIDENCE_RESOLUTION_REPORT.md) · [Reusable dataset](BANK_COMPETITIVE_EVIDENCE_DATASET.json)

**RG-RISK.** ACBI's VND 500bn charter capital represents 0.48% of ACB book equity and approximately 3.56% of normalized FY2025 common earnings. The indirect capital structure and ACBS compliance evidence are newly mapped. This does not size executed fees, pricing transfers, guarantees or operational control effectiveness. The expanded evidence packet still returns `MATERIAL_UNCERTAINTY_COULD_REVERSE`. [RG-RISK report](ACB_RG_RISK_MATERIALITY_ASSESSMENT.md)

**CA-DIST.** RP046 p.15 reports 5,804,421,957 registered securities at 27 November. ACB standalone Q3 p.24 independently reports identical issued and outstanding counts at 30 September, and FY2025 annual p.43 reports no treasury shares since 1 April 2020 in its stated coverage. None provides complete October–November treasury activity, so the exact disposition is `COVERAGE_INCOMPLETE`.

H1 standalone reported capital was VND 86,774.234bn on RWA of VND 826,234.583bn, or **10.50%**. Reported Tier 1 and Tier 2 were VND 83,425.178bn and 3,349.055bn. Q3 standalone NPAT was VND 4,490.823bn. Cash paid was VND 3,595.660bn at H1 and stayed at that amount on the 9M statement. The model applies no second deduction to the H1 base. Scrip is separate. With 0/50/100% eligibility of Q3 NPAT and 6/3/0% RWA sensitivity, modeled CAR is **9.91% / 10.46% / 11.05%**. These are conditional sensitivities across retained reporting dates, with Q4 capital, RWA, loss adjustments and treasury events unresolved. Standalone and consolidated figures stay separate.

Existing detailed/Method A replay reproduces prior gaps in current buyback coverage and resilience. The expanded reasoned review remains band-reversible and the incremental resolver rejects FY2025 carry. A dated complete treasury register or qualified no-event record and a same-scope capital/RWA and distribution-decision bridge remain the exact economic dependencies. [Treasury reconciliation](ACB_CA_DIST_TREASURY_RECONCILIATION.json) · [Prudential bridge](ACB_CA_DIST_PRUDENTIAL_CAPITAL_BRIDGE.json) · [Continued applicability](ACB_CA_DIST_CONTINUED_APPLICABILITY_REVIEW.json)

## Regression and preservation

TypeScript **89/89**, broader Python successor **32/32**, and read-only FPT compatibility **2/2** passed. The actual ACB run replays all three targeted states, checks route priority including numeric historical CA-DIST zero, checks treasury dispositions and capital-scenario ordering, and compares generated outputs byte for byte. Existing formal authority rejection remains in the TypeScript suite. SQLite integrity returned `ok`; live DB SHA-256 remains `6a704557f118b49204486aa1c4296f6bbba5c4298618d8656bd510ee0b45e9e7`. ACB V4 catalog hash remains `d7bf7095aa984decbf521df18290f841dd7e502521a7192d4833767226059c88`. FPT stays **47/100**, including RG-RISK **1/4** and CA-DIST **1/1**, with **25/25** frozen hashes verified. Its catalog hash remains `1aa03435093bd9764d80fcb2b2ff83da63e66c96d9458a1136668449b021c733`.

Eight existing assessment, external-evidence, coverage, incremental, remediation, orchestration and corporate-action skills now reference the [permanent acquisition checklist](BANK_TARGETED_EVIDENCE_CHECKLIST.md). No scoring methodology was added or amended. [Validation and exact integrated ledger](ACB_THREE_RUBRIC_VALIDATION_RESULT.json) · [Replay](replay.mjs)

## CIO disposition

Accept or return the new IC-POS research result and the limited **38 points across 95 assessed weight** with the two genuine N/R. No automatic further campaign was initiated. BQ-MOAT, WP2, WP3 and FPT remain CLOSED. ACB V4 remains published. Formal residual risk remains NOT_RATED, formal liquidity and stress remain NOT_ASSESSED, M1 remains PENDING and Investment Actionability remains BLOCKED. Formal BANK admission, exact Company Assessment binding and separate authority remain pending.
