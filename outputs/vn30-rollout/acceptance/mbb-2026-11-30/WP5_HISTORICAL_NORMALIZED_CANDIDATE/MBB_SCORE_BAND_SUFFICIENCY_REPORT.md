# MBB WP5 score band sufficiency

MBB · HOSE · BANK · 2026-11-30 retrospective cutoff. One isolated pass using retained WP5 workpapers, historical P/B qualification and current registered residual-income Method A. Method B had no independent model. [Complete native receipt](MBB_SCORE_BAND_SUFFICIENCY_RECEIPT.json), SHA-256 `4fc314ceba6f209c3cfb3c0213142f358b3422adaf492212e5880d0886d33d9b`. This receipt includes actual input packets, v1.1 direct rows, v1.2 bounded paths, campaign rows, a segregated provisional threshold challenge, the calculations and an exact catalog comparison.

| Rubric | Sole economic disposition | Native band and points |
| --- | --- | --- |
| VAL-PRIMARY | **OPEN.** Entry is plausible in the central case. Sustainable funded profitability and distributable capital leave the representative valuation unresolved near entry. | Null / null |
| VAL-RET | **OPEN.** Historical contraction is the preferable reference path. The underlying earnings, funding and net dilution are insufficiently supported to qualify that path. | Null / null |
| VAL-MOS | **OPEN.** The direction of downside is credible. The conservative intrinsic-value reference and material residual loss/response bridge are incomplete. | Null / null |

## PRIMARY · representative value

The VND 18,300 raw close and 10,068,749,885 retrospective shares on VND 157,016.763bn common book imply entry P/B of 1.173493×. The 1.311337× qualified historical median implies VND 20,449.60 as a relative reference. Reversing justified P/B with ROE = g + P/B × (Ke − g):

| Inputs | ROE required at entry | ROE required at median P/B | Retained terminal ROE | Justified P/B equivalent |
| --- | ---: | ---: | ---: | ---: |
| Central, Ke 9.62%, g 4.20% | 10.56% | 11.31% | 11.13% | VND 19,928, +8.9% vs entry |
| Adverse, Ke 10.6775%, g 3.80% | 11.87% | 12.82% | 9.17% | VND 12,168, −33.5% vs entry |

The central multi-stage conditional value is VND 23,026. Its operating and terminal assumptions differ from a steady-state P/B cross-check. Historical normalized FY25 ROE of 18.34–20.70% on average book makes the modeled terminal returns plausible. Historical FY23–25 loan-only credit cost increased from 1.141% to 1.472%, and the dated Q3 broker credit-cost observation is 1.70% on its separate basis. Historical profitability therefore cannot settle the terminal spread. In the retained no-growth earnings-power cross-check, break-even requires roughly 69.0% of conditional central earnings or 86.4% of conditional adverse earnings to be economically distributable. That leaves maximum annual maintenance of VND 7,967bn or VND 3,088bn respectively. Those are conditional hurdle calculations. The 12.88% matched historical cash payout is evidence of actual historical behavior, with distinct regulatory and economic meanings.

- **Essential, satisfied:** raw quote, common book and aligned share entitlement, period and sector. Historical P/B is usable as a reasonableness check.
- **Materially uncertain:** durable funded spread and necessary common-capital retention. The supported directions straddle entry and can move a representative conclusion from unattractive to slight upside. “Fair” would assert a defensible representative near-entry value. Neither averaging the cases nor dropping an adjacent band establishes that value.
- **Non-material to this conclusion:** a second full model, exact future outcomes, the unresolved fourth historical P/B observation and lack of a qualifying normalized P/E series. The approved route already accepts a reasoned independent anchor.
- **Implementation limitation outside selected route:** Historical Relative P/B is not an approved PRIMARY model slot. This execution uses RESIDUAL_INCOME only.

Native Method A returned `MODEL_CROSS_CHECK_UNRESOLVED` and `NO_ANALYST_BAND_PROPOSED`. v1.1 lines 157–165 require a scoped model and a non-contradictory reasoned cross-check. WP5 v2.2 VA22 requires that the selected band survive durable funding, maintenance, retention and financing scrutiny. The unresolved cross-check is economic. The absence of a proposal records the Analyst disposition.

## RET · funded selected case

All paths use zero investor dividend credit and deduct corporate cash distributions in the common-book roll-forward. Historical contraction below entry avoids favorable rerating. The unchanged case is a comparison. The recap case tests a dated conditional loss and funding response rather than a forecast of the financing terms.

| Path | Native v1.2 IRR | Incremental annual retained common book to reach 8% | To reach 12% |
| --- | ---: | ---: | ---: |
| Historical contraction 1.041725× | 7.6893% | VND +743.5bn | VND +11,109.0bn |
| Unchanged 1.173493× | 10.2854% | VND −5,093.0bn | VND +4,108.6bn |
| Conditional loss and matched recap at contraction | 5.0707% | VND +7,542.5bn | VND +19,251.8bn |

These are reverse calculations holding that path's multiple and share count fixed and spreading the book delta evenly over five years. At fixed undiluted closing book, 8% requires 1.05684× exit P/B, and 12% requires 1.26758×. The receipt also includes 15%, 18% and 22%. At the contraction multiple, annual net funding drag of VND 1,000bn or 3,000bn reduces return to 7.27% or 6.40%. A 1% share increase with unchanged book yields 7.48%, an isolated denominator sensitivity. The actual stress sensitivity credits VND 19,697bn proceeds once, introduces 1.305bn incremental shares once and books its VND 20,000bn loss once.

- **Essential, satisfied:** current entitlement, zero-credit treatment, historical exit reference, exact five-year endpoint and matched proceeds/share mechanics.
- **Materially uncertain, growth:** the flat conditional normalized earnings and 87.12% historical cash retention produce VND 19,831bn annual accounting accretion. Ongoing credit and funding costs can change the earnings base. The contraction reference needs only 3.75% more retained earnings to move into the next band.
- **Materially uncertain, dilution:** current regulatory headroom and recognized retention are insufficient to affirm a zero-issue path. Conditional proceeds and shares give a valid sensitivity. Actual future issuance is unnecessary to qualify a supported recap estimate.
- **Materially uncertain, funding downside:** the dated capital evidence cannot affirm the marginal cost, reserve and funding response throughout the flat earnings path. Both loss and distribution responses affect feasible retained book.
- **Non-material:** all plausible alternatives sharing a single band, exact future outcomes, and the ordinary-route exit P/E when an independently qualified BR05 path is available.

v1.1 ordinary A returned `ASSUMPTION_UNQUALIFIED:normalized_eps`, `:growth`, `:dilution`, `:exit_pe`, `QUALIFIED_RETURN_SCENARIOS_REQUIRED` and `NO_ANALYST_BAND_PROPOSED` (lines 76–103 and 166–172). The v1.2 bounded result returned `BOUNDED_DEPENDENCY_UNQUALIFIED:growth`, `:dilution`, `:funding_downside`, `SELECTED_CONSERVATIVE_RETURN_UNQUALIFIED`, `NO_DEFENSIBLE_RETURN_CONCLUSION` and `NO_ANALYST_BAND_PROPOSED` (lines 71–79, 119–164). Native independently calculated each path and left `qualifiedBase` null. The segregated counterfactual provisional challenge returned OPEN/null through v2.0 campaign `validateProvisionalForecast` lines 222–312, preserving the A-prefixed economic gaps. Its `A:CANONICAL_BAND_OR_CEILING` follows from the bounded calculator having no qualified selected band to bind. Zero in that input is a validator probe only. It is not an Analyst proposal. VA15, VA17–19 and approved v2.2 BR05 explain the economic rejection. The approved provisional route can tolerate residual uncertainty only when the selected band remains affirmatively supported.

## MOS · poor-asymmetry sufficiency

The retained conservative paths are materially below entry. With no added opening loss, the diagnostic value is VND 11,197.76 and cushion −63.43%. With VND 12,881.284bn added opening loss it is VND 11,685.67 and cushion −56.60%. Holding path inputs fixed, break-even needs terminal ROE of 12.30% and 12.82% versus 8.60% and 9.17% used. The resulting 3.70pp and 3.65pp terminal-ROE differences are material. The retained central model exceeds price by VND 4,726, establishing how a different joint path can overturn direction, without supplying a qualified conservative value.

- **Essential:** reproduce an impairment-reviewed conservative value with a supported net residual bridge. Q3 undercoverage arithmetic of VND 3,292.439bn is not identified permanent loss. Opening equity already carries recognized loss, and the adverse forecast already embeds recurring credit costs. Reconciliation must match allowances, recoveries and recurring expense by cohort before assigning residual impairment.
- **Materially uncertain:** recovery/offset amounts and scope, recognition of retained capital, funding need, recapitalization and dilution. The paired sensitivity increases value when opening loss is added under its endogenous book and payout mechanics. This prevents an adverse-only inference from the pair and makes a one-point negative MOS insufficient for Poor asymmetry.
- **Non-material:** exact future loss and recovery and an absolute lower bound. Under VA20 a supported already-reflected loss bridge can qualify without a new impairment number. The present packet neither demonstrates `REFLECTED_IN_MODEL` nor supports `INCREMENTAL_ESTIMATE` or `NO_MATERIAL_RESIDUAL`.

v1.1 lines 140–147 and 170–172 require a conservative value and documented impairment treatment. The native result was `CONSERVATIVE_VALUE_AND_IMPAIRMENT_REVIEW_REQUIRED`, `MATERIAL_IMPAIRMENT_ASSESSMENT_REQUIRED` and `NO_ANALYST_BAND_PROPOSED`. Economic insufficiency under v2.2 VA20 remains. Additional haircuts on the same loss would double-count the risk.

## Catalog, approval and preservation

Read-only catalog validation found four pre-existing byte mismatches in `VN30_UNIFIED_RESOLUTION_PLAN_CATALOG.json`. BQ-EQ effective-score changes from historical `f2a567e1…` to checkout `fccc7704…` at the FR baseline implementation. The WP5 v2.0, v1.1 and v1.2 historical pins differ from their current checkout counterparts following later amendments. Exact pins and affected rubric scopes are in the receipt. Those original bytes are available in Git from commits `2333dbf5`, `05f1586e`, `499e93e0` and `f4978e1a`. The catalog has prospective execution disabled and was left intact. The isolated execution directly used the approved v2.2 candidate inputs and current native validators.

No new methodology amendment or exact Owner approval request follows from this pass. VA20, VA22 and BR05 already provide the relevant qualification routes. The current evidence falls short on material economics, and the evaluator’s resulting gaps follow those clauses. Historical P/B registration remains a separate prospective subject and was not needed to use the benchmark in this pass.

[Reproducible analysis](assess_band_sufficiency.py) ran with `python3 -B` from repository root. The four WP5 Vitest suites passed **88/88** using Node environment and the repository SQLite/strip-types flags. Protected SHA-256 checks and `git diff --check` passed. Original MBB coverage is **20/23 native proposals, 34 points across 80 rated weight, 20 open weight and zero genuine N/R weight**. No new proposals or independent acceptance. Production SQLite, active registry, publications, prior MBB artifacts, FR01–FR12 and separate June consolidated CAR/CET1 deferral were preserved.
