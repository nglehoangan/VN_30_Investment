# VN30 capital allocation acquisition audit · System Maintenance

VCB · HOSE · BANK · 2026-11-30 · vn30-20260803-lifecycle-20261130 · macOS Codex · 2026-12-27

Research remains accepted at 39 assessed points and 96% weight. No scoring, new admission or historical knowledge claim. One issuer was sampled. Other tickers must pass their own identity, fiscal period, sector, revision and action checks.

## Field-level capability matrix

Source keys resolve to repository paths below. Prior use means the previous VCB evidence trail, not an inference from code presence. **Used** means an output or input recorded by the research workpapers. **Attempt** means a retained failed call. **Unknown** means no dispatch receipt was found. Neither prior manual use nor this audit proves orchestrator worker dispatch. **Auto** describes the mechanical part only. All classifications apply to the specific field, not the entire rubric.

|Rubric|Required field|API or service · path key|Observed coverage|Acquisition classification|Processing|Prior use|Exact remaining dependency|Reusable maintenance action|
|---|---|---|---|---|---|---|---|---|
|CA-DIL|Security ID, ISIN, venue|TCBS 5.11 T|VCB, VN000000VCB4, 001, codeId 000193|AVAILABLE_BUT_NOT_INTEGRATED|Auto|Unknown|Map dated security master to HOSE identity|Join by security and vintage|
|CA-DIL|Listed quantity|5.11 T securitiesInfo.listingQtty|11 snapshots Oct 20–29, all 8,355,675,094|AVAILABLE_BUT_NOT_INTEGRATED|Auto|Unknown|Listing differs conceptually from issued and outstanding, no Nov endpoint observation|Compare snapshots with effective register|
|CA-DIL|Outstanding anchor|Q financialMapping.shares, S|Sep 30 quantity 8,355,675,094|AVAILABLE_AND_REUSABLE|Auto + review|Used|Carry only for approved reference use|Keep observation and carry separate|
|CA-DIL|Capital changes and pro rata entitlement|N P H|2022, 2023, 2025 additions, 2025 ratio 495/1000 and rounding|AVAILABLE_AND_REUSABLE|Analytical|Used|Historical bridge only|Separate mechanical rights from transfers|
|CA-DIL|Calendar date, type, ID and attachment|V eventstypedata E|Tab 1 by event date, no valid register in target window|RETRIEVABLE_VIA_EXISTING_API|Auto conditional|Attempt|Need valid paginated result with stable total. Specific events unproven|Report missing response separately from count zero|
|CA-DIL|Treasury transfers and buyback activity|V eventstransferdata|Type 5, empty array lacks filtered total|RETRIEVABLE_VIA_EXISTING_API|Auto conditional|Unknown|Need validated population plus completed purchases, sale and cancellation notices|Persist scope and completeness beside rows|
|CA-DIL|Treasury share balances|F CDKT, N FY25 p29|FY22–25 API balance zero, policy text alone insufficient|AVAILABLE_BUT_NOT_INTEGRATED|Auto + review|Used API|No intra-period movement or Nov closing reconciliation|Reconcile gross flows to balances|
|CA-DIL|Placement approval|E approval p2|Nov 3 approval document retained|AVAILABLE_AND_REUSABLE|Analytical|Used|No proof of allotment|Record proposal, permission and completion separately|
|CA-DIL|Actual issue, effective date, cancellations and closing count|V T S H|Neither API supplies complete Oct 1–Nov 30 register|REQUIRES_ECONOMIC_ANALYSIS|Reconcile|Used partial|Issuer completion or qualified negative coverage plus corroborating registry and treasury movements|Require a full interval reconciliation before PX05|
|CA-DIL|Price, quantity, beneficiaries, rights and restrictions|V attachments, D, B|Approval only, no verified executed terms|REQUIRES_ECONOMIC_ANALYSIS|Document review|Unknown|If executed, locate definitive terms and settlement, qualify dates and rights|Link notices by event and revision|
|CA-DIL|Gross proceeds, costs, net proceeds or bounds|B issueSensitivity, eventValueAssessment|No verified cash settlement|REQUIRES_ECONOMIC_ANALYSIS|Arithmetic + judgment|Unknown|Executed terms and costs or supported net bounds|Distinguish sensitivity from actual proceeds|
|CA-DIL|Aligned value, offsets and shareholder protection|B economicTransfer, PX05|Classifier incomplete, end-Nov close alone insufficient|REQUIRES_ECONOMIC_ANALYSIS|Analytical|Used classifier only|Event-date value known then, quantified benefits and rights or qualified no-material-event route|Gate valuation on coverage and effective clock|
|CA-PSV|Reported EPS and revised numerator|P N income and notes pp63,65, F Detail|FY21–25, FY22 5,821 vs 4,751, FY24 5,571 vs 3,727 VND/share|AVAILABLE_AND_REUSABLE|Review|Used|Retain both variants and distributions to funds|Match numerator to same revision denominator|
|CA-PSV|Weighted shares and stock dividend factor|P N FY22 p63 FY23 p65 FY25 p63|4,732,516,571 then 5,589,091,262 then 8,355,675,094|AVAILABLE_AND_REUSABLE|Auto + review|Used|Validate comparative restatements before applying factors|Guard against double adjustment|
|CA-PSV|Parent equity, minority interest and year-end denominator|P balance pp9–10, F CDKT|FY21–25, FY21 minority candidate 87,113 million VND unlabeled|AVAILABLE_BUT_NOT_INTEGRATED|Visual review|Used sensitivity|Inspect exact FY22 comparative page and bridge closing shares|Reject unlabeled OCR rows until confirmed|
|CA-PSV|Audited page originals and revision matching|D N|FY22–25 audit routes and OCR, originals missing at indexed paths|RETRIEVABLE_VIA_EXISTING_PDF_WORKFLOW|Conditional byte retrieval|Unknown|Check static URL access and exact hash, no automatic fresh OCR guarantee|Prioritize saved seed URLs and compare hashes|
|CA-PSV|Distribution and action history|V N FY25 pp14,56,60 H|Historical stock actions, partial dividend evidence|AVAILABLE_BUT_NOT_INTEGRATED|Reconcile|Used partial|Complete ex-rights, effective dates, cash and ownership bridge|Align actions to each comparison window|
|CA-PSV|Inflation series|H CPI|Annual averages FY22–25, 3.15%, 3.25%, 3.63%, 3.31%|AVAILABLE_AND_REUSABLE|Arithmetic|Used|Annual average is only a closing-book sensitivity|Retain series vintage and frequency|
|CA-PSV|Real EPS and BVPS cross-check|H B compoundRatios|EPS real +43.38% FY21–25, −1.24% FY23–25|REQUIRES_ECONOMIC_ANALYSIS|Analytical|Used sensitivity|Consistent action-adjusted bases and normalization across windows|Keep both windows visible|
|CA-PSV|Scope change and credit cycle|N FY25 p34 H1 2026 p38 H|Provision relief and Neo scope unresolved|REQUIRES_ECONOMIC_ANALYSIS|Analytical|Used partial|Validate scope, exceptional items, provisions and comparable cycle|Do not infer zero from weak short window|
|CA-REINV|Retained earnings, fund transfers and distributions|P F CDKT N|FY21–25 retained 48,502,536 to 87,822,642 million VND|AVAILABLE_AND_REUSABLE|Review|Used|Isolate capitalization, reserves and payouts|Reconcile stock and flow changes|
|CA-REINV|Incremental profits and provision effect|P income F Detail H|FY21–25 pre-provision gain 8,247,782 and provision relief 8,286,012 million VND|AVAILABLE_AND_REUSABLE|Arithmetic|Used|No project attribution from totals|Separate credit-cycle effects|
|CA-REINV|Capex, disposal cash, investment receipts|F LCTT N FY25 pp14,48–50,55 Q3 H|9M purchases 1,428,546 vs 845,578 million VND, receipts 384,996 portfolio level|AVAILABLE_AND_REUSABLE|Auto + review|Used aggregates|Map to same asset and cohort|Keep cash and carrying amounts separate|
|CA-REINV|Regulatory capital and RWA|U N|Five capital disclosures FY22–25 and June 2026|AVAILABLE_BUT_NOT_INTEGRATED|Review|Used June context|Reconcile prudential perimeter with deployment and periods|Bind supplement hashes to scope, avoid double counting|
|CA-REINV|Commissioning, CWIP, disposals and outcomes|N B evaluateOperatingLink|Asset note candidates, no linked in-service result|REQUIRES_ECONOMIC_ANALYSIS|Analytical|Unknown for helper|Same project, deployed cost, operational date and realized outcome|Use existing linkage checks|
|CA-REINV|Neo transfer, JV and acquisition outcomes|N H B portfolioLinkage|JV book 734,296 to 189,088 million VND, no isolated return|REQUIRES_ECONOMIC_ANALYSIS|Analytical|Used partial|Transfer terms, capital commitments, loss sharing, realized returns and scope|Track group and standalone separately|
|CA-REINV|BANK incremental capital productivity|B PX04 H|Aggregate growth and capital disclosures only|REQUIRES_ECONOMIC_ANALYSIS|Analytical|Used partial|Audited allocation, event coverage and attributable outcomes over matched horizon|Apply BANK prerequisites before interpreting growth|
|All three|Historical applicability and review|B resolveCapitalEffective|No previous qualified numeric anchor for these three in H|REQUIRES_ECONOMIC_ANALYSIS|Review|Used prior dispositions|Need eligible historical score, expiry and invalidation review|Keep null distinct from zero|
|All three|Formal source and scoring use|D F B H|Presentation candidates and manual research only|AUTHORITY_BLOCKED|Governed|No formal dispatch evidenced|Formal source qualification, execution authority and independent review remain separate|Record authority independently from evidence gaps|

API classifications indicate that a field is supported by a route, not that VCB rows were retrieved. The PDF classification covers retrieval of known bytes only. No field met the evidence threshold for PUBLIC_DISCLOSURE_UNAVAILABLE. Neither missing files nor an empty response establish issuer non-disclosure.

## Source keys and observed execution

- **H** `docs/maintenance/vcb-20261130/research/exec-531777fb479d96fa2354e7e0/five-final/` contains FINAL_THREE_DIAGNOSTIC.json, CAPITAL.json and the accepted closure. The parent folder contains inputs.py and MARKET.json. Prior execution exec-9c4a72434b293b0854b3ecfd pins P, F, approval and classifier. It does not prove a full API sweep. No previous worker receipt located for T, treasury, automated document discovery, all supplements or standalone notes integration. Historical VSDC and CPI references are recorded in the diagnostic.
- **Q** `outputs/vn30-rollout/acceptance/vcb-2026-11-30/VCB_Q3_MAPPING_20261221.json` is separate from the combined reports. **S** `skills/vn30-market-price-corporate-actions/scripts/share_count_carry_forward.py` was used in inputs.py. Its limited carry result explicitly leaves verifiedZeroMovement false.
- **V** `skills/fetch-vietstock-dividend-pdfs/scripts/fetch.py` with audit guard exec-f6e5942409bb324064834162. **E** `data/manual-download/VCB/events-2026-09-30_2026-11-30/` contains two failed manifests (DNS, empty response) and VCB_20261103_APPROVAL.pdf with receipt. No earlier treasury manifest in this folder.
- **T** `api/tcbs.mjs` 5.11 GET /ananke/v1/securities with fields=all and symbol filter. Replayed retained references only. The latest snapshot has a 2009 txDate and placeholder-like eps=1. Neither provides a current accounting fact. No authenticated session used.
- **F** `src/infrastructure/fundamentals/cafef-transport.ts` and `cafef.ts` serve GetReportCDKT v2, GetReportDetail, GetReportSummary and GetReportLCTT v1 in NAM and QUY. LUYKE is replay only. `data/manual-extracted-api/VCB.json` retains FY22–25 and 20 quarter keys starting 2021-Q2 through 2026-Q2 with 2024-Q2 absent in CDKT. Reference only. Check unit strings before matching API VND to PDF millions or EPS per share.
- **P** `data/manual-extracted-pdf/VCB.json` retains variants, sourcePage, caption and cell boxes, unit, scale and reviewStatus. FY21 appears in comparatives. **N** `data/manual-extracted-pdf/notes/VCB.json` contains 1,440 unreviewed Apple Vision pages (1,353 persistent reader and 87 supplemental). No calibrated accuracy inferred. **U** `data/manual-extracted-pdf/supplements/2026-10-30-b6-r1/VCB/` has five extractions, 87 pages already represented in N. **Combined** `data/combine/VCB.json` is UNREVIEWED_PRESENTATION. Main balance/income/cash reports have 33/32/32 period keys including unresolved columns, through Q2 2026. No Q3 2026 in these three. Guard exec-5ceb51bf17845ed4c1a80f4b.
- **D** `docs/fundamental-data-engine/issuer-{sources,document-routes}.json` and `src/infrastructure/fundamentals/issuer-documents.ts`. VCB landing https://finance.vietstock.vn/vcb/tai-tai-lieu.htm?doctype=1 and static2.vietstock.vn seeds. 22 catalog entries, 0 files currently at their retained paths, 21 distinct note hashes match catalog references. HTML discovery uses a 2025/26 year filter and bounded seed collection. Dynamic index completeness and older-year discovery cannot be assumed. `skills/vn30-rollout-orchestrator/scripts/capture_vietstock_publication_receipts.py` checks supplied listing metadata. `manual-document.ts` and `raw-document.ts` under the same infrastructure folder handle receipts/bytes. They do not extract audited values. Documented scripts discover-vietstock-documents.py, rebuild-vn30-downloads.py, recalculate-vietstock-coverage.py, lib/manual_display.py, process-b6-supplemental-pdfs.py and verify-vn30-rebuilt.py are absent from scripts/. No qualified fresh end-to-end OCR workflow verified. No PDF downloaded or replaced.
- **B** `src/domain/current-scoring/` contains capital-allocation-research.ts, capital-allocation-bounded.ts, capital-allocation-targeted-evidence.ts, public-proxy-review.ts and public-information-assessment.ts. The last module's public assessment selector is limited to RG-RISK and CA-DIST. Its event classifier accepts supplied flags and does not acquire evidence. PX04 and PX05 retain topic, economic and coverage requirements. No score produced by this audit.

## Read-only probes on 2026-12-27 UTC

Both Vietstock calls used VCB from 2026-10-01 to 2026-11-30 with page 1 and size 20. After sandbox transport failures the public calls succeeded outside the sandbox. No credentials or session tokens retained. These are diagnostic observations, not publication clocks or admission receipts.

- 14:23:56.196641 · finance.vietstock.vn/data/eventstypedata · eventTypeID 1, channelID 0 · HTTP 200, zero bytes · SHA-256 e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855. EMPTY_RESPONSE.
- 14:23:40.050148 · finance.vietstock.vn/data/eventstransferdata · transferTypeID 5 · HTTP 200, two bytes [] · SHA-256 4f53cda18c2baa0c0354bb5f9a3ecbe5ed12ab4d8e11ba873c2f11161202b945. EMPTY_ARRAY_WITHOUT_FILTERED_TOTAL.
- 14:26:36.507 · apiweb.cafef.vn/api/v2/BCTC/GetReportCDKT · symbol VCB, NAM, ALL, page 1 size 4 · HTTP 200, isSuccess true, transport payload hash 373c7d1a94429c515bafdb851af535b00e23fff2fcf8ef17528f283e3d89a3f1 matches retained CDKT. Other endpoints checked by retained payloads only.

## System Maintenance priorities

1. Reconcile catalog paths to actual bytes and surface missing revision links before any OCR-dependent job. Verify an existing supported extraction entrypoint before relying on historical runbooks.
2. Preserve separate invocation receipts for event calendar, treasury, identity snapshots and reconciliation. Test that an empty or uncounted response never closes an interval.
3. Route revision conflicts, project attribution and scope changes to analytical review. Never transfer a bank conclusion to another issuer. No architecture or runtime change made.

## Evidence appendix · SHA-256

The following pins identify local files or recorded source identities. Missing original paths are not proof of permanent deletion. Hashes of notes are not verification of missing PDFs.

20 of 26 notes records have null identity. Unknown scope or unit below requires checking the actual report variant and original page. Never infer it from a filename.

- 09ed944b5db70b6f20a8785fed2dc4866e4db8abec5960c2ca71ef086a08b5d5 · bytes unverified · CONSOLIDATED · CURRENCY_PER_SHARE;MILLION_CURRENCY · 86 pages · data/manual-download/VCB/VCB_Baocaotaichinh_2023_Kiemtoan_Hopnhat.pdf
- 1f71919eae463bd24e6978e4ebb89d54c5c53f5b0645adf0fd439e71bdb86aa8 · bytes unverified · unknown · unknown · 71 pages · data/manual-download/VCB/VCB_Baocaotaichinh_Q4_2025_Hopnhat.pdf
- 264a1b1c4e76a45357dc4c0e229558d940113cf365ce715b48a15f097eb67f84 · bytes unverified · unknown · unknown · 52 pages · data/manual-download/VCB/VCB_Baocaotaichinh_Q1_2025_Congtyme.pdf
- 295f397de287f84c26dafbfa06f668604aa696a013e236253149d8547d032d1f · bytes unverified · CONSOLIDATED · CURRENCY_PER_SHARE;MILLION_CURRENCY · 84 pages · data/manual-download/VCB/VCB_Baocaotaichinh_2025_Kiemtoan_Hopnhat.pdf
- 3afd2b964267c9ec5882fbaec57dabbef2707b40cace4dc0ecdab5b0f52791e7 · bytes unverified · unknown · unknown · 54 pages · data/manual-download/VCB/VCB_Baocaotaichinh_Q3_2025_Hopnhat.pdf
- 63498215e56d0d61a6c27c161913395cdbac45a027017b308301b771e27aa104 · bytes unverified · CONSOLIDATED · MILLION_CURRENCY · 90 pages · data/manual-download/VCB/VCB_Baocaotaichinh_2024_Kiemtoan_Hopnhat.pdf
- 789948b37004bdfcb11e56c0efa153bc745e4ec2b79b4336d2a8413ac87f034a · bytes unverified · CONSOLIDATED · MILLION_CURRENCY · 53 pages · data/manual-download/VCB/VCB_Baocaotaichinh_Q2_2025_Hopnhat.pdf
- 7f04237ba1450c5fa4cf386f21358f57d920ba16cf56c9aa16257ddfa080f3d4 · bytes unverified · unknown · unknown · 52 pages · data/manual-download/VCB/VCB_Baocaotaichinh_Q3_2025_Congtyme.pdf
- 8069fe2fd507c63b7307d0470cea3cfc1c05a28ea303610083c408a8152ef886 · bytes unverified · unknown · unknown · 68 pages · data/manual-download/VCB/VCB_Baocaotaichinh_6T_2026_Soatxet_Hopnhat-source-d07e68ba71.pdf or data/manual-download/VCB/VCB_Baocaotaichinh_6T_2026_Soatxet_Hopnhat.pdf
- a2869ddae22b6c9f545b360c049862ded9a323b603546bbb993b743dc6c9f957 · bytes unverified · CONSOLIDATED · CURRENCY_PER_SHARE;MILLION_CURRENCY · 65 pages · data/manual-download/VCB/VCB_Baocaotaichinh_6T_2025_Soatxet_Hopnhat.pdf
- b85c589b8b310a73e741742e27d8071d8d0fb1f7d12e6ff5d9ec87f43443a95e · bytes unverified · unknown · unknown · 64 pages · data/manual-download/VCB/VCB_Baocaotaichinh_6T_2026_Soatxet_Congtyme.pdf
- c1193981d825825c68b3d80944a9d9aa1e4301c4f7b6cf654b300ade93014fa7 · bytes unverified · unknown · unknown · 51 pages · data/manual-download/VCB/VCB_Baocaotaichinh_Q2_2025_Congtyme.pdf
- c444d29a046d339e93c162a43e3a69d2713e562508015697dbd9c140bda7889c · bytes unverified · CONSOLIDATED · CURRENCY_PER_SHARE;MILLION_CURRENCY · 84 pages · data/manual-download/VCB/VCB_Baocaotaichinh_2022_Kiemtoan_Hopnhat.pdf
- d17e30762fbf291a67d34481a8a7634da88861c3ce2eaf9f8882047f4ecfd164 · bytes unverified · unknown · unknown · 79 pages · data/manual-download/VCB/VCB_Baocaotaichinh_2025_Kiemtoan_Congtyme.pdf
- ea321ee81be934520ca58e57f68d616d42eec0d79dc292642a539794e058d3e6 · bytes unverified · unknown · unknown · 53 pages · data/manual-download/VCB/VCB_Baocaotaichinh_Q2_2026_Congtyme.pdf
- f25bf036ad962541961817d80b49fba2119881d75cbf7abd5c98854a8fad5321 · bytes unverified · unknown · unknown · 53 pages · data/manual-download/VCB/VCB_Baocaotaichinh_Q1_2025_Hopnhat.pdf
- f496aad21f1a731525d2d2f0f59fb4864c2204ddbab1b512f2ea8948b59d4dd4 · bytes unverified · unknown · unknown · 53 pages · data/manual-download/VCB/VCB_Baocaotaichinh_Q1_2026_Congtyme.pdf
- f6fe1a06a5edc0b768f1824007e196a7e5bb76bacb23ff4a8c9d02758faf9d09 · bytes unverified · unknown · unknown · 63 pages · data/manual-download/VCB/VCB_Baocaotaichinh_6T_2025_Soatxet_Congtyme.pdf
- fb0bc8ebbad76c175e61f7c2a7b78ae67608623a8d715d5470a08dbac00ff223 · bytes unverified · unknown · unknown · 55 pages · data/manual-download/VCB/VCB_Baocaotaichinh_Q2_2026_Hopnhat.pdf
- fd4d634f10478caa9f5f1e0b2b85f3dbae86d1f619e20f2e797ffb6ede244879 · bytes unverified · unknown · unknown · 53 pages · data/manual-download/VCB/VCB_Baocaotaichinh_Q1_2026_Hopnhat.pdf
- fe91531d279a3b13332794e2a11fabcee94d7988347638a24c0de03fe41e0b1c · bytes unverified · unknown · unknown · 70 pages · data/manual-download/VCB/VCB_Baocaotaichinh_Q4_2025_Congtyme.pdf
- 127fb0e539f92d148b8aab015b15ef76b26eae29906095d13e4051892cdf968c · bytes unverified · unknown · unknown · 17 pages · data/manual-download/VCB/2026-10-30-source-recovery/VCB_BaocaoTyleAnToanVon_2022.pdf
- 9287b20688a7b28fbd3b1ee5144aae62a961989b98326ec34f3b5dffc0f5c50b · bytes unverified · unknown · unknown · 17 pages · data/manual-download/VCB/2026-10-30-source-recovery/VCB_BaocaoTyleAnToanVon_2023.pdf
- be4de57a4e56ee970ed757e4375929c0d0ad334da5fe3ea0a735efaf7bd20a64 · bytes unverified · unknown · unknown · 18 pages · data/manual-download/VCB/2026-10-30-source-recovery/VCB_BaocaoTyleAnToanVon_2024.pdf
- 207f516f60c4d03b76e17051d90a8ee1bb0269408af468673451ca6d84f45566 · bytes unverified · unknown · unknown · 17 pages · data/manual-download/VCB/2026-10-30-source-recovery/VCB_BaocaoTyleAnToanVon_2025.pdf
- 00398b608ac1b0d6d3aafe958e4d041ee8c1972812550a744c7fb2146c9c7481 · bytes verified · unknown · unknown · 18 pages · data/manual-download/VCB/2026-10-30-source-recovery/VCB_BaocaoTyleAnToanVon_6T_2026.pdf

### Local files verified by byte hash

- f34e07ceb8316b60959315bda2572baa2da945bfd8f134073963a9ce1aa604e5 · docs/fundamental-data-engine/issuer-document-routes.json
- 44d7b84b01f49087d2f7bde44f53f45e92772a69c2dda31a0ea9dc96afc3c3d5 · data/manual-extracted-pdf/notes/VCB.json
- abab37d52453e69cd7d14355c95e3239c69a458ea74d0904b916273257f183ad · data/manual-extracted-api/VCB.json
- d273c97d73a6435345d8c0691586a1360674df8af8a6725b877222c75aa9687f · data/combine/VCB.json
- a3ea6b93ae4c7eb59ce1ece76a251018ce2180ecd7e3d421efad4c6853ee7672 · data/manual-extracted-pdf/VCB.json
- 373c7d1a94429c515bafdb851af535b00e23fff2fcf8ef17528f283e3d89a3f1 · data/manual-extracted-api/raw/cafef/373c7d1a94429c515bafdb851af535b00e23fff2fcf8ef17528f283e3d89a3f1.json
- 5408d689dd22679cc90377841dbbce037caaa7e915594cb473cdd05301daa7ae · data/manual-extracted-api/raw/cafef/5408d689dd22679cc90377841dbbce037caaa7e915594cb473cdd05301daa7ae.json
- 8e11edaf993f471e9b2a634db1045eca428c72d4d2dc754d226c6d041121497a · data/manual-extracted-api/raw/cafef/8e11edaf993f471e9b2a634db1045eca428c72d4d2dc754d226c6d041121497a.json
- 9deb4eb1c7637c660ee3abed38be008fa0106552ed4d5c6512cbe969fd7fdafb · data/manual-extracted-api/raw/cafef/9deb4eb1c7637c660ee3abed38be008fa0106552ed4d5c6512cbe969fd7fdafb.json
- c68dc4d7d4b471f9bcc5c2cb6a2715c226823eaf887b777f7291c81d8d6ab2d4 · data/manual-extracted-api/raw/cafef/c68dc4d7d4b471f9bcc5c2cb6a2715c226823eaf887b777f7291c81d8d6ab2d4.json
- d8bcbb7b90639d38e4786d59747b2e2095670b42baeb8c677280897a94a31c94 · data/manual-extracted-api/raw/cafef/d8bcbb7b90639d38e4786d59747b2e2095670b42baeb8c677280897a94a31c94.json
- dc8ecddb55c332713c30dfd51b8fc175f07e38f081849b01bf9486b47fc576eb · data/manual-extracted-api/raw/cafef/dc8ecddb55c332713c30dfd51b8fc175f07e38f081849b01bf9486b47fc576eb.json
- ea4c695aababc8debf712b6eeea055b242b23e0d06d447d5906d741ef1fee801 · data/manual-extracted-api/raw/cafef/ea4c695aababc8debf712b6eeea055b242b23e0d06d447d5906d741ef1fee801.json
- c5332f095c2b04d07df5f93367be513c778194cf681922bfe18e1288131b21db · data/market-source/tcbs/2026-10-20T01-07-04.887Z-vn30/5.11-VCB.raw.json
- c5332f095c2b04d07df5f93367be513c778194cf681922bfe18e1288131b21db · data/market-source/tcbs/2026-10-20T01-19-09.068Z-vn30/5.11-VCB.raw.json
- c5332f095c2b04d07df5f93367be513c778194cf681922bfe18e1288131b21db · data/market-source/tcbs/2026-10-20T01-25-50.338Z-vn30/5.11-VCB.raw.json
- ffd4af7d4f30e6b478d4a6e8bb2c68a0850d6bdb608f3979949000314fc3ae69 · data/market-source/tcbs/2026-10-21T02-25-07.024Z-unified/5.11-VCB.raw.json
- ffd4af7d4f30e6b478d4a6e8bb2c68a0850d6bdb608f3979949000314fc3ae69 · data/market-source/tcbs/2026-10-21T02-27-37.177Z-unified/5.11-VCB.raw.json
- ffd4af7d4f30e6b478d4a6e8bb2c68a0850d6bdb608f3979949000314fc3ae69 · data/market-source/tcbs/2026-10-21T02-45-03.359Z-unified/5.11-VCB.raw.json
- ffd4af7d4f30e6b478d4a6e8bb2c68a0850d6bdb608f3979949000314fc3ae69 · data/market-source/tcbs/2026-10-21T03-06-07.490Z-unified/5.11-VCB.raw.json
- ffd4af7d4f30e6b478d4a6e8bb2c68a0850d6bdb608f3979949000314fc3ae69 · data/market-source/tcbs/2026-10-21T08-20-29.260Z-unified/5.11-VCB.raw.json
- 95e4d8d6bcc6455ccbb9bd13db6869c7f77ae41e0813752cf4634612951755f3 · data/market-source/tcbs/2026-10-25T11-16-55.130Z-unified/5.11-VCB.raw.json
- 95e4d8d6bcc6455ccbb9bd13db6869c7f77ae41e0813752cf4634612951755f3 · data/market-source/tcbs/2026-10-26T03-45-54.560Z-unified/5.11-VCB.raw.json
- e9d9e6773ee1e31c79d1170a0db749fbdf3a0c0438524ccc43d565ee5b7f5e28 · data/market-source/tcbs/2026-10-29T01-48-59.704Z-unified/5.11-VCB.raw.json
- eca9e815a5dbe94072e13084f58c5b234d67b350b11d2825d4ec3449ec7e1087 · data/manual-extracted-pdf/supplements/2026-10-30-b6-r1/VCB/00398b608ac1b0d6d3aafe958e4d041ee8c1972812550a744c7fb2146c9c7481.json
- 22825411d862951025a282c946f4f8f92f14c425f85ec3f9ba391c06e365b538 · data/manual-extracted-pdf/supplements/2026-10-30-b6-r1/VCB/127fb0e539f92d148b8aab015b15ef76b26eae29906095d13e4051892cdf968c.json
- 7105e3f9c8132b941c9cf4ea29304176f86844afca9518ab6d2d89d39fc50a87 · data/manual-extracted-pdf/supplements/2026-10-30-b6-r1/VCB/207f516f60c4d03b76e17051d90a8ee1bb0269408af468673451ca6d84f45566.json
- 0c3dac776548d5633b3584e2e1a77e1a233b29376ce76e0dd1191f4f94de16ec · data/manual-extracted-pdf/supplements/2026-10-30-b6-r1/VCB/9287b20688a7b28fbd3b1ee5144aae62a961989b98326ec34f3b5dffc0f5c50b.json
- 89e6a0feda3b0cbb8be07a020b0d51d19d3ac819d8414cb64f369342c2752ec9 · data/manual-extracted-pdf/supplements/2026-10-30-b6-r1/VCB/be4de57a4e56ee970ed757e4375929c0d0ad334da5fe3ea0a735efaf7bd20a64.json
- 00398b608ac1b0d6d3aafe958e4d041ee8c1972812550a744c7fb2146c9c7481 · data/manual-download/VCB/2026-10-30-source-recovery/VCB_BaocaoTyleAnToanVon_6T_2026.pdf
- 64f16bd817f061631357867e274cc8093bacf2f8e6788a355e14e69831cb1228 · data/manual-download/VCB/events-2026-09-30_2026-11-30/VCB_20261103_APPROVAL.json
- c02f2bed725914a00c9a04a2d90bbffafea9aefea5cc3db7e738b6e1af4589e3 · data/manual-download/VCB/events-2026-09-30_2026-11-30/VCB_20261103_APPROVAL.pdf
- adf9f422165efa5a55afc9b2a345c18c49b09a23f7635a01820e71bbbb56c397 · data/manual-download/VCB/events-2026-09-30_2026-11-30/manifest-failed-20261221T145124091284Z.json
- 3feea71a0e1f0c41bb7f5e42ffa8d597065278079a70471e6954367452a02dcd · data/manual-download/VCB/events-2026-09-30_2026-11-30/manifest-failed-20261221T145133199531Z.json
- 079b85df0d82b02fe0842568fc60965be4a4959ebd6fee01039946d572770b15 · docs/maintenance/vcb-20261130/research/exec-531777fb479d96fa2354e7e0/five-final/FINAL_THREE_DIAGNOSTIC.json
- 979aa94f7b043f078b446ebf2517213e162fd2b95c9cde73ce100dfd54ca35f9 · docs/maintenance/vcb-20261130/research/exec-531777fb479d96fa2354e7e0/five-final/OWNER_PARTIAL_CLOSURE_ACCEPTANCE.json
- b4343434560a480e67141002e19f2becbd9da1ad95a38ca20153dde1290eeebf · docs/maintenance/vcb-20261130/research/exec-531777fb479d96fa2354e7e0/MARKET.json
- cd8618cc8655dc4ce8940d57b493f8b0dda4e2ab2cc441691faf8b540df8d5af · outputs/vn30-rollout/acceptance/vcb-2026-11-30/VCB_Q3_MAPPING_20261221.json
