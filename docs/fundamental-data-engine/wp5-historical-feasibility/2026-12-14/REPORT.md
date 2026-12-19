# WP5 historical valuation feasibility audit

**Decision.** WP5 can produce valuation scores from cutoff-eligible facts and defensible forecasts. Real retained cases demonstrate this for all three rubrics. The selected-case BR05 route is unnecessarily constrained by whole-range requirements. Three wrapper defects affecting route eligibility or review binding were corrected locally. The substantive replacements for BR05, VA20 and VA22 are in one approval subject. MBB remains closed on the Analyst side.

## 1. Active contract and feasible inputs

The active prospective research method is WP5 2.1. Read the cumulative v1.2 VA/BR rules, v2.0 RR principles and v2.1 replacements together. The technical implementation composes the v1.1 sector/model evaluator, v1.2 bounded return evaluator, v2.0 campaign wrapper and the effective score consumer. The v2.1 approval registers research methodology only. Specific historical grants and native pins retain their original scope. [Requirement inventory](REQUIREMENT_INVENTORY.md) · [Prospective registry](../../vn30-research-consolidation/fa01-fa05-v1.0/VN30_RESEARCH_METHODOLOGY_REGISTRY_v1.5.json) · [Operating skill](../../../../skills/equity-s1-s5-assessment/SKILL.md)

- **Essential facts under VA08/09 and RR01–04.** Verify eligible price, issuer, accounting scope, common book or another applicable financial anchor, shares and entitlement. Confirmed historical corporate actions require eligible evidence. Separate future financing scenarios from existing shareholder rights. In the retained contexts, the HOSE calendar guard is scoped to 2026. A non-session cutoff outside the supported calendar requires a qualified market-calendar binding or explicit existing eligible cutoff handling.
- **Forecasts under VA10/13/14/15 and RR06–12.** Cash basis, sustainable ROE/ROIC, EPS, funded growth, Ke/WACC, future retention and payout, recurring credit costs and terminal valuation can be estimated. v1.1 checks scope, finite value or bounds, chronology, references, and explanations. The campaign accepts an Analyst estimate with no external exact numerical anchor. RV02 permits optional corroboration absence. No evaluator requires the forecast-period actual value. Later actuals are successor reconciliation evidence under RR19, JQ08 and FR10–12.
- **Method precedence.** Detailed B and bounded A are outcome-specific. Native first attempts confirmed B then A, followed by provisional B then A. Zero is scored when supported. Missing B or an absent second model does not block an independently supported A. A material adverse finding on a shared dependency can block the fallback. At 6/8, 6/8 and 3/4, A ceilings are unchanged.
- **Scoring versus uncertainty.** Canonical return bands are derived from the IRR. PRIMARY/MOS use Analyst and Reviewer economic band judgments with the native band and ceiling constraints. v2.1 records scenario selection, alternative bands, confidence and triggers separately. A provisional 0 remains a numeric result at low confidence. The current prospective evaluator supports it. The historical bridge deliberately emits no top-level effective provisional points. A prospective signed runner/receipt binding must be qualified before such results can move beyond isolated research. [Native assumptions and guards](../../../../src/domain/current-scoring/valuation-research-v11.ts#L55) · [Provisional scoring and validity](../../../../src/domain/current-scoring/valuation-research-v20-campaign.ts#L216) · [Historical bridge](../../../../tools/scoring/vn30_wr01_native.mjs#L69)

## 2. Root causes and dispositions

| Requirement | Root cause and disposition |
|---|---|
| VA22 and RR17, VAL-PRIMARY | The v1.1 executable requires scoped cross-check status and rationale. It does not count independent models for A. A reproducible single model can be challenged through anchored reverse valuation, peer checks or a differently grounded driver sensitivity. Same-model variants do not establish independent confirmation. Historical payout is relevant counterevidence against BANK distributability, while retention and capital constraints can support a different projected payout. **REPLACE** VA22 to distinguish A from the applicable detailed B requirements. **RECLASSIFY TO CONFIDENCE** absent optional second-model corroboration where the required cross-check is otherwise adequate. |
| BR05 and RR18, VAL-RET | The v1.2 selector can choose an independently supported interior case across canonical bands. Before selection, it still requires a qualified complete uncertainty set, lower/upper roles, bounded inputs for all paths, and no material exclusions. The same gate remains when the provisional evaluator delegates to v1.2. This can reject a defensible selected case because a non-decisive alternative lacks a qualified endpoint. **REPLACE** BR05 to separate full-range qualification from selected-case qualification. **RECLASSIFY TO SENSITIVITY** alternative endpoints that do not carry the proposed band. Preserve essential dependencies, withheld review and material contradiction vetoes. |
| VA20, VAL-MOS | v1.1 requires a positive finite conservative value and `impairmentReviewed`. The native evaluator does not require a quantified universal second shock, actual future loss cohorts, or an absolute floor. Future certainty and universal separate impairment are Analyst overreach. The current clause does not state when risk embedded in operations suffices. **REPLACE** with an overlap bridge and separate incremental loss only for material residual exposure. |
| VA26–28 and BR10 | Retain earlier FPT-specific data windows and execution requests for historical replay. **REMOVE** them from prospective requirements inventory interpretation. They are not universal restrictions. |
| Provisional campaign consumption | **IMPLEMENT MISSING** once exact prospective registration is available. Isolated native qualification and forecast acceptance logic exist, but historical receipt rules cannot represent new effective provisional coverage. Existing accepted publications and their executables must remain sealed. |

### Verified implementation corrections

1. The compound wrapper formerly required point-model/Analyst-estimate binding before invoking BR05. It now calls BR05 with the model and its own supported evidence. v1.2 still requires every model dependency, qualified funding, growth, entitlement, dilution, distribution, terminal basis and multiples, path bounds, economics and counterevidence. The ordinary point route retains its prior operand checks.
2. Confirmed Method B formerly bypassed common wrapper freeze, review, revision and entitlement conditions because it was selected straight from v1.1. B now obeys common conditions without acquiring A-specific estimate requirements.
3. A revision to another rubric formerly could change a confirmed VAL-RET bounded packet without requesting review of VAL-RET. The existing revision guard now compares that packet for VAL-RET.

The corrections are local source changes. The historical pin catalogs, assessments, grants and publications were preserved. A prospective executable registration must reconcile the corrected campaign wrapper and the pre-existing v1.1 market-session pin difference against the v1.5 registry. Both exact pin pairs are in the replay receipt. [Corrected wrapper](../../../../src/domain/current-scoring/valuation-research-v20-campaign.ts#L124) · [BR05 evaluator](../../../../src/domain/current-scoring/valuation-research-v12.ts#L47) · [Executable pin comparison](REPLAY_RESULTS.json)

## 3. Executable validation

Points below are PRIMARY / RET / MOS in each retained replay. These are historical regression results, without new acceptance or publication.

| Case | Sector | Replay outcome |
|---|---|---|
| FPT | TECHNOLOGY | Native WP5 historical annual **2 / 0 / 0**, current **4 / 0 / 1**. Exact historical economic output reproduced with executable hash compared separately. |
| TCB | BANK | Native WP5 current **4 / 0 / 0**, all Method A. The actual workpaper uses audited history, estimated Ke, residual income, capital-constrained projected operations and conservative impairment. |
| ACB | BANK | Unified retained replay **2 / 2 / 0**. Existing report comparison passed. |
| VNM | CONSUMER | Exact historical scorecard replay **2 / 0 / 1**. This is the retained legacy Consumer contract, without a new Consumer WP5 v2.1 issuer assessment. |
| REAL_ESTATE, RETAIL, MATERIALS, UTILITIES, SECURITIES, CONGLOMERATE | Six further native sectors | Controlled tests passed on every registered sector/method combination for all three rubrics. No qualified retained full issuer packet was located for a comparable v2.1 economic replay in these sectors. Coverage is registered-route executable validation, with real issuer replication still open. |

**86 tests passed** across four WP5 suites. The 27 controlled sector/method combinations cover the complete native allow-list. Tests use the native selector and route formulas with supported inputs. They do not claim that a fixture proves issuer-level economics in a sector. Real replay, source pins and exact MBB diagnostics are recorded separately. [Replay results](REPLAY_RESULTS.json) · [Sector and provisional tests](../../../../tests/unit/valuation-research-v20.test.ts) · [BR05 and precedence tests](../../../../tests/unit/valuation-research-v12.test.ts)

| Mandatory behavior | Verification |
|---|---|
| Audited history and eligible price | Real TCB and FPT valuation executables and sealed VNM replay. MBB separately tests March and April price basis and November retrospective entitlement. |
| Forecast earnings without later actuals, sustainable ROE/ROIC, estimated discount rate and coherent terminal parameters | Real TCB and FPT forecast inputs plus controlled sector-native cases. ROE drives TCB residual income. ROIC is a workpaper driver where applicable; native accepts the derived valuation and scoped assumptions and does not independently forecast issuer ROIC. |
| Exit, funding and dilution estimates, zero dividends | Real retained forecasts and native controlled BR05. A case carrying its own funded dependencies can score with no duplicated point-return inputs. Validate no rerating, adverse contraction, zero credit and comparable entitlement. |
| Conservative value and impairment | Native TCB MOS 0 reflects qualified poor asymmetry. Tests reject missing impairment review. Existing model review owns the no-double-count bridge. |
| Cross-band selection, low-confidence provisional and zero | Supported conservative interior native test; v2.1 low-confidence provisional 0 with independent review, then confirmed precedence when zero fully qualifies. The more flexible BR05 selected-case rule for imperfect endpoint qualification remains subject to the proposed amendment. |
| Missing essential history, unsupported inputs and material adverse evidence | Missing/unusable evidence and market inputs, false or sensitivity-only assumptions, cross-check material contradictions, and incorrect review/freeze were rejected. Missing exact forecasts or later actuals were not used as rejection reasons. |

Repository typecheck remains blocked by the two existing `Clock` and `Instant` issues in `app/server/acb-bank-admission.ts` at lines 73 and 97. No WP5 type errors were reported.

## 4. MBB retained diagnostics

| Cutoff | Native outcome | Root cause |
|---|---|---|
| 10/03/2026 | **OPEN / OPEN / OPEN** | The dated packet carries audited anchors, market and numerical paths. The retained proposal input omits explicit qualified valuation operands and a band, and labels the cross-check unresolved. That establishes incomplete input/selection, not proof that the economics can never be scored. Binding missing operands in a new proposal would reopen the issuer decision and was outside the audit. |
| 30/04/2026 | **OPEN / OPEN / OPEN** | The eligible 29 April close was reused for the holiday cutoff. BR05 now reaches its economic checks and rejects dilution, funding downside and uncertainty set. PRIMARY/MOS retain unbound valuation operands and unresolved comparison; MOS also has no qualified impairment review. |
| 30/11/2026 | **OPEN / OPEN / OPEN** | Primary residual-income input reaches the band decision with `NO_ANALYST_BAND_PROPOSED`; the normalized earnings alternative remains unqualified. Lack of a selected defensible band is the retained Analyst decision, and by itself is not a native rejection of an attempted proposal. BR05 now surfaces unqualified foundation, growth, dilution, relative multiple, terminal basis and funding downside before case/band selection. MOS has a sensitivity value but no qualified impairment review. |

These were read-only diagnostics using retained inputs. No new MBB research, authority, band, effective score, evidence download, or campaign change was recorded. The March proposal-input reconstruction uses retained calculations and diagnostics; the April diagnostic reused the pre-existing CaféF-qualified market record. The 20 Campaign V2 results and prior review subject remain preserved, as do the June consolidated CAR/CET1 deferral, FR01–FR12 and production SQLite.

## 5. Remaining legitimate OPEN and Owner decision

Leave a row OPEN for an unqualified historical foundation, cutoff price or investor entitlement, missing evidence that materially changes the selected economics, unresolved contradiction, an unsupported case/range, or no defensible canonical band. Record distinct review, receipt and authority blockers. Missing future actuals, alternative paths spanning another band and low confidence alone do not justify OPEN.

The single approval subject is [OWNER_AMENDMENT.md](OWNER_AMENDMENT.md), SHA-256 `b1eb70563e9000db0ae8b9719257df90cd98a438b785de368e497e7e8fecb7bd`. It contains the exact current and replacement wording for **VA20, VA22 and BR05**, implementation boundaries and regression conditions. Approval would authorize the prospective methodology replacement, with exact executable registration and ticker authority remaining separately governed.
