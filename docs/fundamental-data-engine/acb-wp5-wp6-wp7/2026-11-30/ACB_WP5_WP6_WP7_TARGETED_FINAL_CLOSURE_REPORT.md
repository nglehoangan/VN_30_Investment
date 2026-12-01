# ACB WP5–WP7 targeted final closure v1.1

**ACB / HOSE / BANK · economic cutoff 2026-11-30.** Bounded IRR now returns a valid sensitivity-only disposition. RG-RISK and current CA-DIST remain genuine N/R after targeted validation. FY2025 CA-DIST qualifies for **0/1 under Method A**, and its historical score does not carry to the current cutoff. Cumulative research is unchanged at **15/23 rubrics, 24 points across 66 assessed weight**.

| Work item | Disposition |
| --- | --- |
| B01 · Bounded IRR | Targeted caller corrected. Sensitivity-only range, no qualified bounded score. Ordinary VAL-RET stays 2/8. |
| B02 · RG-RISK | FY2025 N/R. Direct current N/R. Effective N/R. |
| B03 · CA-DIST | FY2025 0/1. Direct current N/R. Latest valid 0/1, FY2025. Effective N/R. |
| B04 · Python regressions | FH and IC skill assertions scoped to their named sections, with existing rejection and preservation checks retained. |

## B01 · Bounded IRR

The retained WP5 v2.0 call supplied a bounded candidate and no eligible B model. `evaluateAnalystValuation` passed a candidate with `routes.B = {}` into `evaluateBoundedReturn`. Its legacy call materialized `routes.B = { "VAL-RET": undefined }`. The pinned v1.1 evaluator accepts an omitted route, but its adverse scan iterates values of the partial route map. Dereferencing `model.counterevidence` on the undefined value threw `TypeError: Cannot read properties of undefined (reading 'counterevidence')`.

The targeted caller evaluates the exact retained bounded packet using the existing v1.2 validator and the v2.0 estimate mapping. At this boundary, a missing detailed route receives an explicitly ineligible, non-adverse model entry. An actual detailed route is passed through. The negative-control probe verifies that a material contradiction from a supplied B route still triggers `MATERIAL_COMMON_DEPENDENCY_ADVERSE_VETO`. The frozen v1.1, v1.2 and v2.0 files and original replay stay byte-identical. The original caller outside this targeted adapter still has the historical sparse-slot limitation.

The real ACB packet returned `SENSITIVITY_ONLY_RANGE`, a calculated range of **−8.00% to 20.25%**, and a null qualified range and base. Exact gaps are `BOUNDED_DEPENDENCY_UNQUALIFIED:funding_downside`, `ECONOMIC_UNCERTAINTY_SET_UNQUALIFIED`, `NO_DEFENSIBLE_RETURN_CONCLUSION` and `NO_ANALYST_BAND_PROPOSED`. A severe joint funding downside and actionable response remain unbounded, and an ordinary working scenario is not an independently supported conservative floor. The ordinary 2/8 survives unchanged. No historical market-data lookup was undertaken. Historical WP5 and RG-UNC limitations remain.

## B02 · RG-RISK

The material unresolved related-party loss channel is a transfer of economic value from ACB shareholders through fees or non-arm’s-length pricing. The FY2025 parent Note 42 reports subsidiary and other related-party loans of VND 2,464,915m and 399,604m. H1 parent Note 38 reports VND 1,836,402m and 599,898m. These are dated, aggregate exposures. Q3 parent Note 6 confirms ACBI is wholly owned. It does not identify what was executed under the October authorization. Resolution 4490 establishes approval and an internal pricing framework. The H1 Board of Supervisors disclosures and audited three-lines notes show a control mechanism. Neither establishes recusal, independent price review, oversight or outcomes for the October transactions.

A separate operational-service loss channel covers interruption or compromise of digital banking and the resulting recovery costs. The FY2025 annual report describes an operating 24/7 monitoring center, periodic testing and recovery exercises. Those disclosures support control implementation. They do not quantify loss experience, recovery exercise performance or cutoff control effectiveness. Compliance and supervisory-process evidence was screened without inferring a sanction or realized loss. Concentration was reviewed using related-party exposures. Credit loss, funding and liquidity consequences already assessed in WP2 were excluded. Approval and reporting were not scored twice as proof of residual-risk mitigation.

WP6 Method B rejected both windows with `DETAILED_ROUTE_REQUIRES_DIRECT_EVIDENCE` and `RESIDUAL_CONTROL_EFFECTIVENESS_UNQUALIFIED`. Method A rejected the controlled-risk candidate in both windows with `RESIDUAL_CONTROL_EFFECTIVENESS_UNQUALIFIED`. The available records support neither a controlled band nor an affirmative HIGH or ELEVATED_WEAK conclusion. A bounded estimate would need a transaction base and a defensible fee or pricing range. The approval threshold is not a transaction amount, and the aggregate balance categories cannot serve as an ACBI upper bound.

The exact additional evidence is the post-authorization ACB standalone related-party note or dated contract/transaction ledger for ACBI, including executed gross amounts, net balances, terms, fee or pricing arrangements and affected exposure. Pair it with dated voting or recusal records, independent pricing review or supervisory testing and follow-up. Operational-risk results can supplement this record if they show measured recovery, loss or control outcomes. The existing methodology can assess the rubric on qualifying evidence. No methodology amendment is required to retain N/R.

## B03 · CA-DIST

The FY2025 audited standalone cash flow and appropriation notes reconcile payment of **VND 4,466,658m** at VND 1,000 on 4,466,657,912 opening shares, within statement rounding. The **VND 6,699,987m** stock dividend is a capital reclassification. Parent investment contributions were VND 4,500,000m and receipts from investees were VND 60,585m. Issued and outstanding shares tie, share movements reconcile to the proportional stock dividend, and financing flows show the cash payout without a buyback line. These sources support the no-buyback disposition within the audited calendar FY2025 population. Standalone capital of VND 82,023,187m and RWA of VND 742,571,950m imply **11.05% observed year-end CAR**. This supports a bounded historical resilience review. Actual payment and headroom weigh against a stronger adverse conclusion. The weakening incremental productivity and lack of established return advantage for retained capital support the lower canonical band. Method A validated **0/1** with no gaps. Detailed B remained ineligible with `NO_DEFENSIBLE_BAND` and `resilience`.

For 2026, the April AGM authorized VND 700 cash per opening share and a 13% stock dividend. The H1 and Q3 parent statements both show **VND 3,595,660m paid**. The nominal **VND 6,677,654m** stock dividend is separate. Through Q3, parent contributions were VND 2,000,000m and investee distributions were VND 145,584m. Q3 retained earnings were VND 24,435,371m and issued and outstanding shares both totaled 5,804,421,957. These records and the pro-rata rollforward support no buyback in the reviewed reporting population through September. The October–November notices bound observed issued-share changes. They do not establish complete treasury-transaction coverage for that interval.

H1 standalone capital and RWA imply **10.50% observed CAR**. The latest accounting retained earnings cannot be used as Q3 regulatory capital. The retained standalone sensitivity at 3% RWA growth and 50% Q3-profit recognition reverses headroom when moving from the 9.25% reference to a 10.25% planning sensitivity, from about +VND 4,496bn to −VND 4,014bn after the hypothetical payout. The approved WP2 research and WP5 modeled capital-constrained cash distributions inform the resilience challenge. The test does not certify regulatory compliance or future cash distributions.

Current B and A both returned `NO_DEFENSIBLE_BAND`, `buybackDisposition` and `resilience`. `parentCash` is resolved. PX04, PX05 and REJ do not apply to CA-DIST. V4 selected the evidence-does-not-demonstrate band using the limited review's distribution and sensitivity evidence. The successor route separately requires qualified buyback disposition and resilience. The historic 0/1 is a new validator result and the current N/R is a coverage and economic evidence limit. The changed distribution, deployment and prudential position prevent assuming continued FY2025 applicability.

To distinguish the current binary bands, obtain the issuer's October–November treasury-share transaction register or explicit qualified no-event report and a co-dated standalone capital/RWA and distribution-decision bridge. The latter should identify regulatory capital components, deductions, retained earnings recognized in prudential capital, actual distribution and deployment, and the applicable prudential basis before and after the payout where available. A properly dated alternate evidence bridge could suffice. No owner methodology change is required for closure with N/R.

One combined targeted public lookup found no eligible post-approval ACBI terms, cutoff safeguard evidence, or complete October–November treasury report. The analysis used separately hashed targeted evidence freezes and kept both original freezes. No further discovery round was opened. [ACB investor relations](https://acb.com.vn/nha-dau-tu) · [ACB financial statements](https://acb.com.vn/nha-dau-tu/bao-cao-tai-chinh)

## B04 · Python and validation

FH scopes its checks to the named level-two section and retains subsections. IC scopes to its named level-three section until the next peer or parent heading. Both now assert that the named heading exists. All six skill checks in each test remain active, as do amendment existence, issuer neutrality within scope, exact replay, invalid binding, predecessor retention and publication rejection. The broader Python successor suite passed **32/32**. TypeScript passed **109/109** with the Node environment and SQLite flag. The real ACB targeted runner passed twice with byte-identical retained output and checked registered methodology source hashes. The separate formal executable probe rejected research authorization with `CURRENT_EXECUTABLE_APPROVAL_PENDING`.

The Q3 standalone PDF is a scan. The text layer and initial OCR path did not recover it. Selected pages were then rendered and read with local OCR and checked against the retained H1 cash and equity evidence. The recovered values and precise PDF page references are in the current freeze. No historical-market quote was qualified in this scope. [Replay](targeted-v1.1/replay.mjs) · [Result](targeted-v1.1/result.json) · [FY2025 freeze](targeted-v1.1/freeze-FY2025.json) · [Current freeze](targeted-v1.1/freeze-CURRENT.json)

## Preservation and CIO disposition

| Retained rubric | Effective score |
| --- | --- |
| VAL-PRIMARY | 2/8 · Confirmed Current |
| VAL-RET | 2/8 · Confirmed Current |
| VAL-MOS | 0/4 · Confirmed Current |
| RG-GOV | 2/4 · Confirmed Current |
| RG-UNC | 0/2 · Confirmed Current |
| CA-REINV | 1/2 · Provisional |
| CA-DIL | 1/1 · Confirmed Current under REJ |
| CA-PSV | 0/1 · Confirmed Current |

The seven approved predecessors and 33 original campaign files matched retained identities. Current cumulative coverage is **12 Confirmed Current, 18 points over 53 weight** and **3 Provisional, 6 points over 13 weight**. Two genuine in-scope N/R account for five unassessed weight. The other six rubrics remain outside scope. SQLite read-only integrity is `ok` and its file hash is unchanged. ACB V4 and FPT score bundle and publication hashes matched, and **25/25** FPT frozen hashes matched. [Preservation receipt](targeted-v1.1/preservation.json)

Recommend CIO acceptance of the exact bounded limitation, the FY2025 CA-DIST 0/1 with current N/R, the RG-RISK N/R disposition and the unchanged research results. No owner approval is recorded and no method amendment or further campaign is requested. BQ-MOAT, WP2, WP3 and FPT remain CLOSED. ACB V4 remains published. Formal liquidity adequacy and stress survivability remain NOT_ASSESSED, formal residual risk remains NOT_RATED, M1 remains PENDING and Investment Actionability remains BLOCKED. BANK dataset admission, exact Company Assessment binding and separately scoped authorities are still required for formal scoring or publication.
