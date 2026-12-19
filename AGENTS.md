<!-- BEGIN:nextjs-agent-rules -->

# This is NOT the Next.js you know

This version has breaking changes — APIs, conventions, and file structure may all differ from your training data. Read the relevant guide in `node_modules/next/dist/docs/` (resolved from this file's directory; in monorepos the `next` package may not be visible from the repo root) before writing any code. Heed deprecation notices.

This block is written and re-added by `next dev` — verify at `node_modules/next/dist/server/lib/generate-agent-files.js`. Removing it from a diff only re-creates the uncommitted change; committing it with your work keeps the tree clean.

<!-- END:nextjs-agent-rules -->

## Owner financial reporting baseline and incremental scoring (2026-12-14)

Apply [FR01–FR12](docs/03%20SCORING/FINANCIAL_REPORTING_BASELINE_AND_INCREMENTAL_SCORING.md) to every prospective VN30 assessment. Discover an eligible reporting baseline, progress through public disclosures in date order, and evaluate historical applicability for each unresolved rubric. Use the rollout coordinator and existing rubric services. Preserve exact historical replay, review, authority and publication contracts.

## Owner single-ticker architecture amendment (2026-11-18)

- Every ticker-processing Skill invocation accepts exactly one required ticker. Reject ALL, wildcard, arrays, joined symbols and repeated ticker arguments. Use `skills/vn30-rollout-orchestrator/references/single-ticker-contract.md` and its prepare guard with a pinned VN30 universe version/reference date.
- Universe-wide inventory/readiness may remain read-only. Multi-ticker work goes through `skills/vn30-rollout-orchestrator/SKILL.md`: separate one-ticker jobs, concurrency=1, isolated execution IDs/checkpoints/evidence/blockers and safe idempotent retry. No parallel workers.
- The initial retained universe version covers03Aug–15Nov2026; an uncovered reference date is unverified coverage, not constituent expiry. Reuse qualified membership evidence without importing VNM prices, financial authority, assessments or PUB-04 permission for other tickers.
- This foundation installs no live worker, scoring, deployment or publication adapter. Preserve hash-pinned legacy processors for replay; they are not bypass entrypoints. Research/queue completion never approves assessment, production or publication; retain sector-specific M3/M4 rules and actual ticker-scoped authority checks.

## PDF reading skill — JSON first

- Owner source confirmation16/11/2026: trước khi kiểm chứng M3/M4 hoặc nêu blocker về xuất xứ, đọc `docs/03 SCORING/M3_M4_OWNER_SOURCE_CONFIRMATION_2026-11-16.md` và JSON cùng tên. Owner đã kiểm tra và xác nhận các file/website/API đang dùng là nguồn thật; không hỏi lại, yêu cầu chứng minh lại, tải lại hoặc xin approval từng fact/PDF. Kiểm thử trên dữ liệu thật đã giữ để xác nhận mapping/kỳ/scope/unit/hash/công thức và admission/consumer đúng; lỗi adapter không phải thiếu nguồn thật. Chỉ nêu lại nguồn khi có defect cụ thể hoặc input mới ngoài phạm vi.

- VN30 periodic-review reference (owner15/11/2026): đọc `docs/02 DATABASE/VN30_REVIEW_CYCLE_REFERENCE.md` khi xác định membership. Kỳ định kỳ tháng1/tháng7 thường hiệu lực tháng2/tháng8; dùng ngày thực tế của thông báo. Danh sách là anchor liên tục, không cần snapshot từng ngày; kiểm sự kiện ngoài kỳ/correction nếu có. Ngày cuối reviewed coverage không phải ngày danh sách hết hiệu lực. Kế nhiệm F1 đã xác minh: `docs/fundamental-data-engine/vnm-f1-membership-closure/2026-11-15/F1_MEMBERSHIP_ACCEPTANCE.json` và `MARKET_PROFILE.json` trong cùng thư mục, coverage03/08–15/11/2026, raw VNM30/10 admitted/consumed trong DB cô lập. Reuse release này thay vì mở lại gap17–30Oct; không suy closure F2/dataset binding hoặc production. Không tự coi lịch định kỳ là chứng nhận formal coverage hoặc ngày15/07 là cố định mọi năm.

- Khi đánh giá tổng hợp hoặc xử lý khoảng trống S1–S5 cho một mã, dùng `skills/equity-s1-s5-assessment/SKILL.md`. Chọn phương pháp theo ngành, tái sử dụng acceptance/bằng chứng đã có; nghiên cứu CLOSED không tự cấp formal scoring/admission hoặc production. Skill này gọi skill S4/PDF hiện có, không nhân bản pipeline hoặc dùng giả định VNM cho mã khác.

- Owner explicitly authorized the CaféF standing RAW CLOSE source-governance principle in `docs/fundamental-data-engine/cafef-standing-source/2026-11-12/SOURCE_POLICY_AUTHORIZATION.json`, anchored to the verbatim OWNER_REQUEST.txt. This replaces repetitive per-ticker source permission only after independently accepted code/material and per-observation validation. It does not approve arbitrary observations/code, F2 financial facts, the VNM17-fact proposal or production. Governed ingestion uses the existing Market Boundary SQLite extension; the existing fetch-only skill remains raw-only. See the standing work package and reusable skill reference.

- For reusable ticker/exchange/cutoff S4 evidence review, use `skills/vn30-market-price-corporate-actions/SKILL.md`. Reuse retained sources and existing fetch/normalization/carry-forward contracts. Research approval never closes F1/F2 formal admission or PIT; do not self-promote sources or activate production.
- VNM17-fact research admission is `PENDING_EXPLICIT_OWNER_APPROVAL`. The earlier conditional-approval receipt is superseded by `docs/fundamental-data-engine/governance/VNM_S4_APPROVAL_PROVENANCE_CORRECTION_2026-11-12.json`; retain it for audit, never use it as authorization. An assistant recommendation or ambiguous approval cannot authorize an exact admission. R1/R4 remain closed under their separately explicit owner policies; F1/F2 remain open.

- Khi cần lịch sử giá CafeF theo mã và số năm lùi từ hiện tại, dùng `skills/fetch-cafef-price-history/SKILL.md`. Mỗi request tối đa một năm, quét mọi trang, gộp vào `data/market-history/cafef/<TICKER>.json`, bỏ qua phiên trùng và giữ riêng giá đóng cửa/giá điều chỉnh; không tự ghi vào SQLite hoặc dashboard.

- Owner policy 2026-11-12: mọi phép tính dùng giá CafeF chỉ được chọn `GiaDongCua`, quy đổi nghìn VND sang VND khi có chứng cứ đơn vị. `GiaDieuChinh` chỉ giữ trong raw để audit, không fallback khi thiếu raw close. Historical return/backtest dùng raw close + cổ tức/corporate actions đã kiểm chứng riêng; thiếu bằng chứng thì `NOT_QUALIFIED`. `ADJUSTED_PRICE_SERIES=EXCLUDED_BY_OWNER_POLICY`, `RAW_CLOSE_CUTOFF=RESEARCH_QUALIFIED`, `S4-R4=CLOSED_BY_SCOPE_EXCLUSION`; không mở lại yêu cầu phương pháp điều chỉnh CafeF. Xem `docs/fundamental-data-engine/CAFEF_RAW_CLOSE_ONLY_POLICY.md`. Không cấp source admission hoặc production activation.

- Khi cần PDF cổ tức tiền mặt, cổ tức cổ phiếu, cổ phiếu thưởng hoặc phát hành thêm theo từng mã, dùng `skills/fetch-vietstock-dividend-pdfs/SKILL.md`. Skill lưu link lịch sự kiện Vietstock, hướng dẫn quét tất cả các trang và tải tệp theo phạm vi được yêu cầu; không tự chạy toàn bộ VN30 hay ghi nhận tài khoản.

- For PDF reading, lookup or extraction in this project, read and use `skills/read-pdf-json-first/SKILL.md`.
- Reuse matching extracted JSON first; if missing, extract the retained PDF. Download only when the required PDF is also absent. Preserve document/period/scope/revision identity and the current direct-PDF workflow.

## Owner share-count carry-forward rule (2026-11-12)

- For valuation denominators, carry the latest owner-eligible financial-statement ending outstanding count forward when no effective change is found in reviewed downloaded Vietstock documents. Review issuance, cancellation, stock dividends/bonuses, splits/consolidation and treasury transactions by effective date, not announcement date. Confirmed changes/conflicts/unresolved relevant effective dates block automatic carry-forward.
- Preserve source/page/hash, interval, inventory coverage and review timestamp. Incomplete external disclosure coverage must stay explicit; never claim an exhaustive negative search or verified zero treasury activity. An identified relevant unread document blocks adoption until reviewed.
- VNM30Oct2026: Q3 Note22 ending outstanding2089955445, review01–30Oct; `CARRIED_FORWARD_NO_CHANGE_FOUND_IN_REVIEWED_DOCUMENTS`; `S4-R1=CLOSED_BY_OWNER_APPROVED_CARRY_FORWARD_POLICY`. See `docs/fundamental-data-engine/vnm-s4-share-carry-forward/2026-11-12/REVIEW.json`. Q3 listing is31Oct/retrieved2Nov; this owner-selected retrospective denominator does not prove30Oct PIT availability or grant source admission, scoring or production authority. STOP for CIO review.

## Owner-confirmed portfolio reconciliation — do not ask again (2026-10-31)

- Before reopening Phase A1 findings or asking about these facts, read `docs/fundamental-data-engine/governance/PORTFOLIO_OWNER_CONFIRMATIONS_2026-10-31.md` and its adjacent JSON. The owner explicitly requested preserving prior confirmations and not asking again. This is a successor clarification; preserve the historical A1 assessment.
- TCB: retained TCBS 4.14 received 2026-10-29 explicitly records 150 total = 100 available + 50 `stockDividend` pending. The owner acknowledges the retained findings in the 2026-10-31 request. Do not describe the 50 as missing owner evidence, 150 tradable shares, or an extra purchase. Do not backdate this finding into the 2026-10-28 observation.
- Cash/dividend: the 95,000 VND difference is the received MWG net dividend on 2026-10-16, record date 2026-10-08, verified in 2026 cash Excel row71 (A71–E71). The economic bridge is cash232420+95000=327420 and receivables570000−95000=475000. It is already included in confirmed cash; do not add it or deduct it from remaining pending again. Source issuer/date/description and original account claim support the bridge, not just amount equality.
- Custody fee420 VND is owner-confirmed accrued payable at 2026-10-28, increasing daily and deducted at month end. Do not ask its nature again, infer a daily rate or actual payment date, or subtract it twice from broker-reported NAV.
- FPT: 220 owned = 200 available + 20 pending `FPT_WFT`; the owner already authorized pending ownership and conversion of availability only when evidenced. Do not ask whether the20exist, invent conversion dates, or add another20.
- These owner facts and lifecycle instructions are resolved for dated personal reconciliation. Ledger application, exact production acceptance bindings and pending-right valuation are separate implementation/acceptance work, not requests to reconfirm known facts. Unknown metadata remains null; inspect retained sources first and ask only for genuinely new, contradictory or out-of-scope evidence. This receipt does not authorize production activation, source promotion, ledger postings or rewriting opening history.

## Direct TCBS API data persistence (owner instruction 2026-10-29)

- `node api/tcbs.mjs` now writes API observations and display prices directly into the application SQLite database (`DATABASE_URL` or default `data/vn30.sqlite`). Do not add per-run capture folders, raw/manifest/capture JSON files, staging imports or extra data copies to this live workflow. Existing historical captures stay unchanged. Private authentication/session state remains separate from API result data.
- Raw REST text, parameters/variants, receipt time and SHA-256 are preserved in immutable `broker_observation` rows; display prices use `TCBS_MARKET_PRICE`. Market display updates are independent of account capture HTTP failures and never admit accounting facts or scoring authority.
- Dashboard/holdings and VN30 board read validated DB prices through `src/infrastructure/repositories/direct-market-prices.ts`; preserve ticker/unit/date/raw lineage and imported basis. Use valid exact match prices when supplied, otherwise explicitly dated eligible daily bars. Never invent a current quote from pre-open reference metadata or roll prices back to an older session. Mixed-day positions retain their own dates and do not produce a misleading aggregate valuation.
- Implementation: `api/direct-data.mjs`; verification: `docs/fundamental-data-engine/evidence/2026-10-29-direct-api-dashboard/`. Existing29Oct API bytes were verified and loaded directly for30market prices; original ledger/portfolio/projection fingerprints unchanged. This closes the display-price integration issue, not remaining B6 release gates.

## Active B1–B5 personal account runtime (2026-10-28)

- Owner explicitly authorized runtime integration after the original B6 campaign. `data/account-current/personal-account.json` is the active dated personal-account observation; earlier per-topic JSON remains evidence/diagnostics, not additional additive balances. Runtime: `src/infrastructure/personal-account.ts`, `src/domain/portfolio/personal-account.ts`, `src/ui/personal-account.tsx`, wired through `app/server/dashboard.ts`.
- Match portfolio, ledger revision, all quantities and imported costs before showing it. Refuse invalid/stale revisions; do not silently fall back to old broker snapshots on invalid owner data. Display dated personal data separately from immutable accounting history; do not post duplicate purchases/dividends or rewrite opening balances.
- Corrected buying-power arithmetic: 327420 + 12152752 - accrued custody fee420 = 12479752. Fee is not already paid; broker NAV already subtracts it. Pending475000 remains outside cash; FPT220 includes200tradable+20pending. P/L uses imported basis and explicitly dated source prices, not claimed live prices.
- Integration verification and latest readiness: `docs/fundamental-data-engine/evidence/2026-10-28-b1-b5-runtime-integration/`. Personal data integration passes; whole-production gates still require resolution of prior tests/lint and independent acceptance. Earlier statements below saying runtime unchanged describe their original review stage, superseded for the owner read model by this authorization.

## B1 personal portfolio source policy (owner instruction 2026-10-28)

- Use owner-supplied broker Excel stock statements and trade history as the preferred personal portfolio source. PDF is optional; never require a PDF snapshot or continuous historical PDF chain to identify current holdings.
- Owner removed historical snapshot/continuity requirements from current B1 personal-portfolio identity scope. The 11-stock public identity comparison is complete; B1 identity in this bounded owner workflow is resolved. Do not reintroduce historical PDF requests from old planning packages.
- FPT total ownership is 220: 200 tradable plus 20 bonus shares under FPT_WFT, not tradable. Record the pending shares as owned; change availability only on confirmed conversion and never add another 20. Unknown conversion dates stay unknown.
- Current decision and read-only Excel inspection: `docs/fundamental-data-engine/evidence/2026-10-28-b1-excel-source-policy/`. This supersedes earlier B1 history/PDF workflow requirements, not independent production acceptance, accounting admission or B2–B7.
- Preserve source files, ledger transactions and sealed evidence. Removal of the B1 history requirement does not authorize deleting accounting history or claiming historical NAV validation. No runtime activation is implied.

## B2 cash sources (owner instruction 2026-10-28)

- Use owner-supplied cash statement Excel for cash movement history and the owner-provided account image for its displayed cash/dividend/buying-power categories; no PDF requirement. Review: `docs/fundamental-data-engine/evidence/2026-10-28-b2-cash-excel-screen-review/`.
- 93 supplied cash rows reconcile to 327420 VND at the 2026 export end; 2026 row 71 explicitly identifies MWG net dividend 95000 on 16 October, record date 8 October.
- Owner confirmed image date 2026-10-28: cash 327420, pending dividends 475000, total money 802420; buying power 12479752 includes linked-bank availability 12152752. Do not double count buying power, linked bank, pending dividends or cash.
- Owner confirmed debt420 is accrued custody fee increasing daily and deducted at month end. Keep it payable until actual payment evidence; no invented daily rate. Broker NAV already subtracts it, so never subtract again from broker NAV. B2 is resolved for owner current cash/obligations scope at 2026-10-28; this is not independent production acceptance. Do not infer historical105/390 transitions or historical500000 classification. Image does not identify issuer/action for pending475000; B4 remains separate. DB and runtime unchanged.

## B4 pending dividends (owner instruction 2026-10-28)

- Store 475000 VND separately as `Cổ tức chờ về` in `data/account-current/pending-dividends.json`, as of 2026-10-28. It is not received cash or spendable cash. Issuer/action/payment date remain unknown; no GAS inference.
- Recognize as received only on confirmed account credit; reduce pending by the matched receipt and increase cash once. Preserve partial pending balances and do not duplicate entries already in cash statements. Do not subtract the already-received October16 MWG95000 again from current pending475000.
- B4 is resolved for owner pending-display/current-cash scope. Historical claim matching and production acceptance are not implied. Record and limitations: `docs/fundamental-data-engine/evidence/2026-10-28-b4-pending-dividend-policy/`. Data is saved separately, not yet integrated into runtime; ledger unchanged. Preserve broker NAV as reported and never add pending to it again.

## B5 Excel acquisition cost (2026-10-28)

- Read-only replay of supplied Excel covers 17 trades, 29 stock events and 14 purchase-date cash/fee reconciliations. Acquisition cost for all 11 current holdings is stored separately in `data/account-current/acquisition-cost-basis.json`; evidence and remaining differences: `docs/fundamental-data-engine/evidence/2026-10-28-b5-excel-cost-basis/`.
- Acquisition cost is matched BUY gross + BUY fees + BUY taxes; use execution price, never order price or broker trade cost column. Stock dividends conserve total cost; no automatic cash-dividend reduction or custody-fee capitalization. FPT20pending owner-confirmed shares affect ownership denominator without adding purchase cost. No held-security sales appear in supplied Excel; disposed TPB remains outside the11holding result.
- Owner subsequently selected imported cost basis for P/L on 2026-10-28. B5 is resolved for personal portfolio P/L on that basis; no further broker rounding/adjustment proof is required for this chosen scope. `data/account-current/selected-pnl-basis.json` pins all11 imported bases verified against ledger. P/L = dated market value minus imported openCost; Excel acquisition cost remains reconciliation-only. Existing valuation already uses ledger openCost. Do not deduct cash dividends again from selected basis or count pending dividends as received; do not label this as independently reconstructed lifetime total return. Preserve both figures, source dates and limitations; no ledger rewrite, runtime activation or production acceptance.

## B6 validation campaign (2026-10-28)

- Latest recheck after owner ran data: `docs/fundamental-data-engine/evidence/2026-10-29-b6-recheck/REPORT.md` and `ISSUE_REGISTER.json`. Full2474tests:2445pass/29fail, including28baseline failures and one backup20s timeout; isolated backup rerun3/3passes. B1–B5all12tests and actual-copy runtime pass; build/typecheck/boundaries pass; lint16errors/4warnings persists. B6 remainsNO_GO. No source fixes/data mutations/deployment performed by that review.
- Fresh29Octmarket capture has28Octdaily bars for all11holdings and61hash-valid HTTP200market requests, but dashboard still consumes11Octsnapshot/09Octquote date. Unified capture partial due account APIs4.16/4.17 HTTP400. Fix market/read-model integration separately from owner-resolved B1–B5 and optional account capture; never turn HTTP400 into zero or edit historical seals to fix tests.

- Original campaign: `docs/fundamental-data-engine/evidence/2026-10-28-b6-validation/REPORT.md`. Latest integration/recheck: `docs/fundamental-data-engine/evidence/2026-10-28-b1-b5-runtime-integration/REPORT.md` and `FINAL_STATUS.json`. Personal B1–B5 runtime passes12newtests,113personal/architecture checks,actual-copy composition root,actual browser1440/390/FPTdetail,13synthetic browser checks,build/typecheck/changed-code lint. Whole release remains NO_GO:28baseline test failures and16lint errors/4warnings remain. Full integration run2445/2474passes/29fails included one new timezone test that subsequently passed with all12newtests on final code; no final full-suite PASS claim.
- Owner personal-scope B1/B2/B4/B5 resolutions stand, but their saved data is not runtime integration. Actual ledger still cash232420/receivable570000/payable0 vs owner28Oct327420/475000/420. No ledger rewrite, migration or release was performed; source/database hashes unchanged.
- Remediate runtime integration, current migration/adapter/research failures and exact authority hash mismatch, and classify cleanup-dependent historical replay tests without restoring deleted source folders or altering seals. Do not ask owner to resend existing Excel/PDF to cure engineering gaps. Independent M7 acceptance and B7 deployment remain separate.

## Report API data storage convention

User-confirmed convention (2026-10-18): use the CafeF display mapping as the default pattern when storing financial report API data for future website rendering.

- Keep immutable raw API responses plus a request inventory containing parameters, retrieval time, response status, SHA-256 and raw payload path. Keep provider namespaces separate.
- Store presentation JSON per ticker with the hierarchy `reports → report key → periods → year/quarter key → variants[] → groups[] → rows[]`. Annual, quarterly and YTD periods must remain distinct.
- Preserve provider template labels, group IDs, row codes and array order. Use codes and occurrence-aware IDs for identity, not labels. Preserve provider level metadata without assuming it defines tree depth.
- Preserve separate captures/report types/request modes as variants; do not silently overwrite or select the latest. Flag mode mismatches and duplicate template codes. Retain cells absent from the template separately; record invalid periods or failed captures in a manifest.
- Store financial values as lossless decimal strings. Distinguish zero, explicit null and missing cells. Keep declared units and per-share metadata; mark undeclared units explicitly, without guessing conversion factors.
- Retain source hash, raw payload path, retrieval time and an exact JSON Pointer for each available cell so values can be traced to the original response.
- Presentation data alone does not authorize accounting admission or scoring. Keep its status explicit and follow the existing admission rules independently.
- CafeF reference implementation: `src/infrastructure/fundamentals/cafef-display.ts`; rebuild command: `node scripts/map-cafef-display.mjs` with the project's supported Node version. Current output: `data/providers/cafef/display-v1/<TICKER>.json`; documentation: `data/providers/cafef/display-v1/README.md`.
- Apply this pattern to other report APIs using their own provider directory, versioned schema and adapters. Do not mix raw captures from different providers or rewrite existing sealed evidence.

## Manual PDF report display JSON

- User requested the same presentation hierarchy for all PDFs under `data/manual-fundamentals`. Output per ticker: `data/manual-extracted/display-v1/<TICKER>.json`.
- Workflow and limitations: `docs/fundamental-data-engine/MANUAL_PDF_DISPLAY_JSON.md`. Scripts: `scripts/extract-manual-display.py`, `scripts/map-manual-display.py`, `scripts/verify-manual-display.py` (Python with PyMuPDF; local Apple Vision for missing scan readers).
- Keep all physical PDFs/pages represented in the inventory. Preserve separate source documents, comparative periods, consolidation scopes and revision variants. Preserve source PDF hashes, page/box evidence and exact raw reader JSON pointers.
- Geometry/OCR output is an unreviewed presentation candidate; do not promote its labels, period assignments or amounts to approved accounting facts. Unknown periods, units, missing cells and ambiguous readings must remain explicit.

## Readable report comparisons

- User requested inline values and readable concept keys for comparing manual PDFs with CafeF, starting with VNM. Keep hashes in a separate provenance ledger, not as user-facing data keys.
- VNM FY2025 pilot: `docs/fundamental-data-engine/VNM_READABLE_COMPARISON_PILOT.md`; output `data/comparisons/VNM/FY2025/`; builder `scripts/compare-vnm-readable.py`.
- Match captions/definitions, period, scope and units explicitly; never choose mappings because amounts happen to match. Keep source captions/codes/values, unknown dimensions, classification differences, dash versus zero and aggregation formulas visible. Do not generalize the pilot's issuer/year-specific code crosswalk to the full universe without checking source templates.

## User source priority for readable report data

- User requested PDF first: use a readable numeric PDF value, including zero; only if unavailable use CafeF as a clearly labelled reference and list it for user checking. Preserve PDF when values differ. Never turn a PDF dash/null/unreadable OCR into zero automatically.
- Versioned rule: `src/domain/fundamentals/report-display-source-priority-v2.json`; implementation: `scripts/lib/report_source_priority.py`; workflow: `docs/fundamental-data-engine/PDF_FIRST_REPORT_RULE.md`.
- VNM outputs: `selected-pdf-first.json`, `review-pdf-first.json`, `review-pdf-first.md` under `data/comparisons/VNM/FY2025/`; rebuild with `scripts/select-vnm-pdf-first.py` after rebuilding the comparison.
- CafeF reference values and template zeros require review of PDF notes, definitions, period, unit, scope and duplicate/label-drift warnings. No latest-wins conflict resolution or automatic accounting/scoring admission is authorized by this display-selection rule.

- User-authorized exclusion (2026-10-18): omit nonzero CafeF-only fallback rows whose amount already appears under another PDF caption in the same issuer/period comparison. Preserve excluded values and PDF matches in an audit ledger; do not use equality to create mappings or assert proven provider errors. Do not exclude zeros or correctly mapped same-concept PDF/CafeF pairs. VNM ledger: `data/comparisons/VNM/FY2025/excluded-cafef-pdf-duplicates.json`.

## VNM historical readable reports

- Checked FY2022–FY2024 annual current-year columns: `scripts/compare-vnm-history.py`, transcripts/input pins in `docs/fundamental-data-engine/VNM_FY<year>_*`. Scope is the three primary statements on physical pages 7–14 of each original annual PDF. Keep FY2025's existing builder and evidence unchanged.
- Run `scripts/select-vnm-pdf-first.py <year>` for each rebuilt year, then `scripts/summarize-vnm-history.py`; verify with `scripts/test-vnm-history.py`. Multi-year output: `data/comparisons/VNM/annual-pdf-first.json`; review index: `data/comparisons/VNM/README.md`.
- Historical cashflow templates have repeated codes and extra captions. Keep loss on asset disposal, goodwill amortization, associate adjustments and NCI dividends separate; explicit comparison aggregates preserve operands. Do not reuse the FY2025 crosswalk blindly.
- Additional 2021 comparative columns and interim 2026 are separate unreviewed candidates. The interim OCR currently labels both Q2 and six-month income variants as YTD; do not select by period key alone.

## VN30 readable PDF-first data

- User requested applying the rule to the entire retained 30-stock universe. Builder: `scripts/build-vn30-readable.py`; tests: `scripts/test-vn30-readable.py`; workflow/limitations: `docs/fundamental-data-engine/VN30_READABLE_REPORTS.md`.
- Output: `data/comparisons/VN30/annual-pdf-first.json`, per-ticker `<TICKER>/annual-pdf-first.json`, `manifest.json`, `review-index.json`, readable review tables and source/exclusion/provenance ledgers.
- Annual scope: 2022–2025. Reuse checked VNM files unchanged; keep the other 29 stocks explicitly UNREVIEWED_OCR until source-image/caption review. Never describe full-corpus automated selection as VNM-level visual checking.
- Generic mappings require unique exact normalized captions, not equal codes, fuzzy labels, VNM crosswalk reuse or matching amounts. Resolve ambiguous PDF matches as issues, not provider fallback. Keep known/unknown units and standalone/consolidated scopes distinct. Do not guess generic EPS scaling.
- Relative year headers require explicit current/ending cues plus the original annual document year; opening/prior/quarter/ambiguous change columns stay separate. All primary-report input cells remain either in annual manual data or additional-period candidates.
- VIC FY2022 income extraction gap is supplied by the checked, hash-pinned `docs/fundamental-data-engine/VIC_FY2022_INCOME_TRANSCRIPTION.json`. Preserve signed million-VND amounts and separate EPS unit.

## User-authorized data-folder cleanup

- On 2026-10-18, the user explicitly requested deleting unnecessary artifacts in `data/` without backups, retaining extracted and aggregated JSON. This supersedes earlier source-retention instructions for the deleted data-folder artifacts.
- `scripts/prune-data-artifacts.py` previews cleanup; `--apply` executes deletion. Retain PDF display JSON (direct files in `data/manual-extracted/display-v1/`), CafeF JSON (including raw captures), comparison/aggregation JSON, current-analysis JSON and the active `data/vn30.sqlite` database/sidecars.
- Original PDFs, OCR readers/images, remediation work directories, old backups/import/session/onboarding artifacts and data-folder Markdown were removed. Do not claim source PDF/OCR replay still works, automatically regenerate deleted work directories or treat historical provenance pointers as extant files.
- Cleanup results and retained-byte verification are in `data/retained-data-index.json`. JSON values remain unchanged. Full source extraction/replay requires reacquiring source documents. Use retained-data checks for current JSON integrity; historical source-replay tests intentionally depend on removed artifacts.

## User-authorized full data rebuild (2026-10-19)

- The latest owner request supersedes the old data-folder retention and output paths above: delete everything in `data/` except `vn30.sqlite`, reacquire saved Vietstock PDFs and CafeF responses, and build four directories: `manual-download/`, `manual-extracted-pdf/`, `manual-extracted-api/`, `combine/`. Do not recreate historical folders or symlinks as substitutes for fresh acquisition.
- Control inventory and reset receipt: `docs/fundamental-data-engine/rebuild-2026-10-19/`. The database is preserved; the rebuild does not admit new accounting facts or scores.
- PDF display hierarchy and source-priority v2 still apply. PDF numeric values remain decimal strings in their declared native units. Notes include every page's full text and raw geometry pointers under `manual-extracted-pdf/notes/`; OCR is unreviewed.
- Preserve raw CafeF captures and all request variants in `manual-extracted-api/`; quarantine schema failures in the manifest. Keep failed PDF downloads visible. Missing documents/periods are not zero values.
- Current workflow: `docs/fundamental-data-engine/REBUILT_DATA_WORKFLOW.md`. Verification: `scripts/verify-vn30-rebuilt.py` and `data/combine/verification.json`. Historical artifact-specific checks may require the intentionally deleted old files; do not restore them by copying historical extracted amounts into the rebuilt data.
- `scripts/prune-data-artifacts.py` implements the superseded cleanup layout and is not the cleanup workflow for these four directories. Preserve freshly reacquired PDFs and API raw responses unless the owner explicitly requests another reset.
- Subsequent owner cleanup request: keep source files, raw data and results; clear disposable processing intermediates. Remove rendered page images, temporary previews, partial files and scratch logs/scripts after processing. The initial cleanup retained OCR raw; the later direct-PDF request below supersedes that retention. Cleanup receipt: `docs/fundamental-data-engine/rebuild-2026-10-19/temporary-cleanup.json`.

## Direct PDF evidence and OCR-reader removal

- Latest owner request: link directly to the source PDF instead of hash-named intermediate JSON, then delete `data/manual-extracted-pdf/documents/` and `readers/`.
- Migration: `scripts/link-pdf-sources.py`; receipt: `docs/fundamental-data-engine/rebuild-2026-10-19/direct-pdf-migration.json`. Source PDFs, API raw, extracted values and full-page notes remain. Direct evidence contains PDF path, physical page (`#page=N`) and normalized cell/caption boxes. Hashes remain integrity metadata only.
- Current PDF manifests have `evidenceMode: DIRECT_PDF`. Final combined rows contain `pdfEvidence.pdfPath`, `href`, page and boxes; their JSON Pointer to the readable per-ticker JSON remains available for value comparisons. No active result depends on removed OCR files.
- Exact prior word-level OCR/JSON-Pointer replay is unavailable after deletion. Re-extract PDFs to rebuild OCR if needed; do not silently recreate deleted raw readers during ordinary validation. Run `scripts/verify-vn30-rebuilt.py` to validate current PDF links, page coverage, values, API lineage and selection rules.

## Vietstock-only financial document acquisition (owner reconfirmed 2026-10-22)

- Discover and acquire financial PDFs only through `finance.vietstock.vn` and `static2.vietstock.vn`. No issuer/company or exchange website fallback, including historical `issuerDiscoveryUrl`/`officialDiscoveryUrl` fields or old PE1 acquisition scripts. Validate every redirect before requesting it.
- Current configuration: `docs/fundamental-data-engine/issuer-sources.json`, `issuer-document-routes.json`; policy: `VIETSTOCK_ONLY_SOURCE_POLICY.md` in the same directory. Historical sealed captures are audit history, not current source authorization. Do not edit old seals to reflect new policy.
- Recalculate coverage using `scripts/recalculate-vietstock-coverage.py`. Separate exact retained Vietstock PDF coverage from original-publication evidence and formal admission. Exclude prior company/HOSE discovery from current coverage. Vietstock remains a third-party mirror; no automatic D2/source approval or AS_KNOWN relaxation.

## Unified current-use source principles (owner instruction 2026-11-12)

- Standing CaféF RAW CLOSE and standing financial-source/automated-evidence admission for Current Formal Valuation are owner-authorized principles; do not repeat source approval requests for unchanged approved roles. Successor package: `docs/fundamental-data-engine/unified-source-admission/2026-11-12/`. Reuse retained evidence, qualified mappings, source hashes and existing domain validators. Actual integrity/semantic/time/conflict checks still govern each observation.
- Current operational availability must use actual receipt/review/ingestion knowledge; it is never historical publication/PIT proof. The prior pending VNM17-fact proposal is not silently approved. No production activation is authorized.

## Owner-approved standing authority per version amendment (2026-11-12)

- Current normal F1/F2 ingestion uses `VersionStandingAuthority` and `docs/fundamental-data-engine/standing-authority-version/2026-11-12/VERSIONED_SOURCE_REGISTRY.json`. The explicit owner amendment replaces mandatory independent per-material receipts; do not request repeated source/material approval inside an unchanged approved version. Legacy material packets remain audit history, not current routine blockers.
- Trusted acquisition/extraction catalogs and per-observation source/issuer/schema/unit/time/conflict/replay controls remain mandatory. User files/URLs are evidence inputs, never authorization. New authorities or material adapter/policy changes need version requalification. Keep U2 dated membership separate; VNM17 stays pending; R1/R4 remain closed. No production or portfolio activation is authorized.

## VN30 scoring coverage closure and retention

- Đây là hệ thống phân tích và dự báo cổ phiếu phục vụ đầu tư cá nhân. Khi dự báo cần thông tin doanh nghiệp chưa công bố hoặc chủ sở hữu khó tiếp cận (ví dụ kế hoạch RWA theo danh mục, ICAAP, giá và điều khoản chi tiết của thương vụ M&A), tiếp tục phân tích từ dữ liệu công bố hoặc đã xác nhận phù hợp cutoff. Không đặt tài liệu nội bộ làm điều kiện mặc định hoặc yêu cầu chủ sở hữu tìm tài liệu đó. Dùng ước tính, khoảng bảo thủ và phân tích độ nhạy khi có căn cứ; ghi rõ nguồn, công thức, giả định, độ tin cậy và điều kiện có thể làm đổi kết luận. Cập nhật dự báo khi có công bố đủ điều kiện ở kỳ sau. Chọn mức điểm nghiên cứu khi phương pháp và bằng chứng hỗ trợ; giữ N/R nếu phần chưa biết có thể làm đổi mức điểm và chưa có cách thay thế có căn cứ. Phạm vi chấm điểm chính thức và quyền thực thi vẫn theo phê duyệt hiện hành.

- Khi báo cho chủ sở hữu về dữ liệu đầu tư còn thiếu, ghi **tên hoặc loại tài liệu có thể tìm được**, đơn vị công bố hoặc nơi tra cứu, mã, kỳ/ngày, phạm vi, mục/bảng/trang hoặc trường cần đọc và lý do trường đó ảnh hưởng đến kết luận. Nêu rõ phần đã có trong repo và phần cụ thể cần bổ sung. Nếu dữ liệu là phép tính hoặc bảng phân tích cần ghép từ nhiều nguồn, nêu từng loại dữ liệu gốc và phần hệ thống có thể tự tính. Nếu chưa xác định được tài liệu công khai chứa đúng trường cần thiết, ghi rõ tình trạng đó. Ví dụ: “BCTC hợp nhất kiểm toán FY2026 của TCB, thuyết minh thuế TNDN, dòng đối chiếu thuế hiện hành/hoãn lại”. Kiểm tra kỳ và ngày công bố phù hợp cutoff trước khi yêu cầu, đồng thời tái sử dụng tài liệu đã lưu.

- Use [vn30-evidence-coverage-closure](skills/vn30-evidence-coverage-closure/SKILL.md) for a single-ticker evidence pass, reproducible rubric dispositions, explicit N/R coverage and future evidence triggers. Preserve the qualified sector methodology and exact approval gates.
- Use [vn30-scoring-publication-hygiene](skills/vn30-scoring-publication-hygiene/SKILL.md) for publication readback and retention. Keep unique replay inputs and use dry-run before owner-approved cleanup. Successful scoring alone does not open cleanup.
- Use [vn30-incremental-scoring](skills/vn30-incremental-scoring/SKILL.md) to prepare a single-ticker successor at a later cutoff. Start from the newest verified publication, trace changed inputs to affected rubrics and revalidate carried-forward evidence. Preserve the prior scorecard and obtain exact new approvals.
