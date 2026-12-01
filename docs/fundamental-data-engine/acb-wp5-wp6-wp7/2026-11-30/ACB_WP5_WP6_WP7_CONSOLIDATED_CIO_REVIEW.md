# ACB WP5, WP6 and WP7 consolidated CIO review

**ACB / HOSE / BANK · 30 November 2026.** Isolated research after the three work packages covers **15/23 rubrics and 24 points across 66 assessed weight**. The three packages contribute **8 points across 30 assessed weight**. RG-RISK and CA-DIST are genuine current N/R. Historical price-dependent bands and bounded IRR remain unresolved. The candidate is submitted for owner review.

## Ten-rubric assessment

| Rubric | Weight | FY2025 foundation | Direct current | Latest valid | Effective | Research route | Confidence |
| --- | ---: | ---: | ---: | ---: | --- | --- | --- |
| VAL-PRIMARY | 8 | Unresolved market binding | 2 | 2 | 2 · Confirmed Current | WP5 v2 Method A, Residual Income | 6/10 |
| VAL-RET | 8 | Unresolved market binding | 2 | 2 | 2 · Confirmed Current | WP5 v2 ordinary Method A, zero dividend credit | 6/10 |
| VAL-MOS | 4 | Unresolved market binding | 0 | 0 | 0 · Confirmed Current | WP5 v2 Method A, conservative Residual Income | 6/10 |
| RG-GOV | 4 | 2 | 2 | 2 | 2 · Confirmed Current | WP6 v1 Method A | 6/10 |
| RG-RISK | 4 | N/R | N/R | N/R | N/R | WP6 v1 Method A candidate rejected | — |
| RG-UNC | 2 | Unresolved WP5 market dependency | 0 | 0 | 0 · Confirmed Current | WP6 v1 Method A, linked WP5 sensitivities | 6/10 |
| CA-REINV | 2 | 1 | N/R | 1, FY2025 | 1 · Provisional | REJ v1 portfolio mixed, bounded historical carry | 6/10 |
| CA-DIST | 1 | N/R | N/R | N/R | N/R | WP7 Method A no defensible band | 6/10 assessment confidence |
| CA-DIL | 1 | 1 | 1 | 1 | 1 · Confirmed Current | REJ v1 reasonable economic discipline | 6/10 |
| CA-PSV | 1 | 0 | 0 | 0 | 0 · Confirmed Current | WP7 v1 Method A | 6/10 |

Confirmed Current describes the research lifecycle for this cutoff. REJ and other Method A qualifiers remain attached in the JSON, with no formal gate credit or assumed equivalence across routes.

## Economic findings and open dependencies

**WP5.** At qualified isolated raw close VND 19,600, bear/representative/bull residual income values are **VND 6,596 / 16,102 / 27,517** per share. Representative justified P/B is **VND 16,213**. Zero-dividend-credit IRRs are **−8.00% / 8.29% / 20.25%**. Conservative MOS is **−197%**. Loan and RWA expansion respond to modeled capital capacity. The model keeps static CAR separate from recognized retention. Modeled distributions and no-rerating paths are sensitivities. The CaféF bytes were captured on 1 December for the 30 November trading observation. This retrospective qualification applies to isolated research. Formal market admission requires the trusted host's exact independently accepted material and controlled-capture provenance. Historical qualification requires an ACB/HOSE raw-close source for the selected FY2025 information-window valuation date and an aligned entitlement/share bridge to the FY2025 financial anchor. A closing price at a different date with mismatched rights is insufficient. The bounded IRR attempt exposed an undefined Method B slot in the frozen v1.1 adverse scan. A supported bound on severe joint funding downside is independently absent. No new approval is needed to retain the ordinary research outcome. [WP5 report](ACB_WP5_VALUATION_RESOLUTION_REPORT.md)

**WP6.** Audit, disclosures and an ACBI related-party approval support a bounded mixed governance band. Resolution 4490 does not establish recusal, transaction pricing or control effectiveness. RG-RISK's controlled candidate failed `RESIDUAL_CONTROL_EFFECTIVENESS_UNQUALIFIED`. The standalone related-party disclosure or equivalent scoped transaction documents must identify exposures and terms and show actual control operation. This is distinct from WP2 funding and credit losses. The current uncertainty band reflects around 28.25 percentage points of joint scenario dispersion, rather than low return direction or confidence. Historical RG-UNC shares the unqualified historical WP5 return foundation. [WP6 report](ACB_WP6_RISK_GOVERNANCE_RESOLUTION_REPORT.md)

**WP7.** Observed ACBA operations and FY2025 results support historical REJ mixed. Current deployment timing, economic outcomes and ACBS comparator conflict remain material. REJ retains the original score provisionally with current direct N/R. CA-DIST lacks the parent-only paid-distribution and retained-cash bridge, buyback coverage and post-distribution regulatory-capital capacity. Known stock dividends change the denominator proportionally. CA-DIL's separate REJ conclusion reflects that finding, with rounded and uncovered actions bounded. CA-PSV reflects the weak FY2023–25 normalized per-share trend despite positive reported longer-window EPS and distributions. The WP7 report documents the route failures and exact evidence that could change each band. [WP7 report](ACB_WP7_CAPITAL_ALLOCATION_RESOLUTION_REPORT.md)

## Integration and validation

| Cumulative state | Rubrics | Points | Assessed weight |
| --- | ---: | ---: | ---: |
| Confirmed Current | 12 | 18 | 53 |
| Provisional | 3 | 6 | 13 |
| Genuine current N/R | 2 | — | 0 of 5 possible |
| Out of scope | 6 | — | 0 of 29 possible |

The seven accepted predecessor scores retain **16 points / 36 assessed weight**, with their original qualifiers. BQ-EQ, BQ-CASH, BQ-RES, IC-IND, IC-POS and IC-CYCLE remain outside scope. The full Company Assessment total remains null.

The runner executed the shared validators sequentially on real ACB packets, using two retained immutable freezes and separate hash-bound proposals and review records. The analyst and review artifacts were prepared within this research campaign. Independent human review has not occurred. The runner verified the seven registered methodology families against their source pins and verified predecessor and executable hashes. Replays compared the retained JSON artifacts byte for byte. The consolidated JSON also keeps all seven predecessor rows verbatim. [Replay](ACB_RESEARCH_REPLAY.mjs) · [Integrated JSON](ACB_CONSOLIDATED_RESEARCH_RESULT.json)

TypeScript **109/109** passed in the Node environment with `NODE_OPTIONS=--experimental-sqlite`. The earlier default environment and CLI-only flag attempts each failed on the same `node:sqlite` import. A separate direct authority invocation rejected the research approval with `CURRENT_EXECUTABLE_APPROVAL_PENDING`. The WP5 analyst, WP6 risk and WP7 capital workflow tests passed **8/8**. The broader Python successor suite passed **30/32**. Its two existing FH and IC skill-reference assertions read beyond their named sections and encountered later FPT examples. The campaign made no changes to those assertions. The bounded IRR adapter exception is a separate observed execution issue.

Read-only SQLite integrity returned `ok`; the live DB SHA-256 matched the prior hash. The ACB V4 score bundle and catalog receipt matched `dabb1d9939ae0f126bcb591241779acdcd07db5343a4a13386b4078c673338ed` and `d7bf7095aa984decbf521df18290f841dd7e502521a7192d4833767226059c88`. The FPT publication receipt matched `1aa03435093bd9764d80fcb2b2ff83da63e66c96d9458a1136668449b021c733` and all **25/25** frozen hashes matched. The existing incremental scoring skill now references the validated BANK mapping.

## Owner decision

Accept or return for correction the ten-rubric research disposition and its historical market and bounded-IRR limitations. Any research approval should reference the exact replay, freeze and result hashes and retain CA-REINV's FY2025 provenance, the two genuine N/R results and all Method A/REJ restrictions. No owner approval was generated.

Formal scoring and publication remain pending BANK dataset admission, exact ACB Company Assessment binding and the separately scoped review, execution and publication authority. BQ-MOAT, WP2, WP3 and FPT remain CLOSED. ACB V4 remains published. Formal liquidity adequacy and stress survivability remain NOT_ASSESSED, formal residual risk remains NOT_RATED, M1 remains PENDING and Investment Actionability remains BLOCKED. No WP4, remaining WP1, final integration, ranking, allocation or trading was initiated.
