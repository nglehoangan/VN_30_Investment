# Capital allocation · System Maintenance · 2026-12-28

VCB · HOSE · BANK · 2026-11-30 · vn30-20260803-lifecycle-20261130. Research remains at 39 assessed points and 96% weight. The two genuine N/R and CA-DIL blocker are unchanged. No successor decision is submitted.

[Original audit](VCB_CA_CAPABILITY_AUDIT.md) · [Pre-existing goal work](VN30_CAPABILITY_INTEGRATION.md)

## All audited fields

After describes acquisition or remaining decision work. Integrated means evidence linked for review. None of these statuses authorizes scoring.

|#|Rubric|Field|Before|After|Verification or remaining dependency|
|---|---|---|---|---|---|
|1|CA-DIL|Security ID, ISIN, venue|AVAILABLE_BUT_NOT_INTEGRATED|INTEGRATED_REFERENCE|Integrated TCBS codeId 000193, issuerId 0000000193, VN000000VCB4 and venue 001 with pinned HOSE request. Retained observations only.|
|2|CA-DIL|Listed quantity|AVAILABLE_BUT_NOT_INTEGRATED|INTEGRATED_REFERENCE|11 Oct 20–29 snapshots all 8,355,675,094. No Nov observation. Do not equate listed with outstanding.|
|3|CA-DIL|Outstanding anchor|AVAILABLE_AND_REUSABLE|AVAILABLE_AND_REUSABLE|Sep 30 anchor 8,355,675,094. Documentary carry reproduced for reference, no zero movement claim.|
|4|CA-DIL|Capital changes and pro rata entitlement|AVAILABLE_AND_REUSABLE|AVAILABLE_AND_REUSABLE|Preserved 2022, 2023 and 2025 actions. Pro rata stock dividend remains distinct from external cash issuance.|
|5|CA-DIL|Calendar date, type, ID and attachment|RETRIEVABLE_VIA_EXISTING_API|INVOKED_BUT_INCOMPLETE|Invoked Oct 1–Nov 30. HTTP 200, zero body. No event population or pagination proof.|
|6|CA-DIL|Treasury transfers and buyback activity|RETRIEVABLE_VIA_EXISTING_API|INVOKED_BUT_INCOMPLETE|Invoked type 5. HTTP 200 returned [] without filtered total. No absence inference.|
|7|CA-DIL|Treasury share balances|AVAILABLE_BUT_NOT_INTEGRATED|INTEGRATED_REFERENCE|Integrated CDKT treasury row with raw hashes. FY22–25 ZERO remains explicit. Closing balances cannot certify monthly flows.|
|8|CA-DIL|Placement approval|AVAILABLE_AND_REUSABLE|AVAILABLE_AND_REUSABLE|Nov 3 approval PDF hash checked. No evidence of settlement inferred.|
|9|CA-DIL|Actual issue, effective date, cancellations and closing count|REQUIRES_ECONOMIC_ANALYSIS|REQUIRES_ECONOMIC_ANALYSIS|Requires completed issue or complete interval evidence including repurchases, cancellations and effective dates.|
|10|CA-DIL|Price, quantity, beneficiaries, rights and restrictions|REQUIRES_ECONOMIC_ANALYSIS|REQUIRES_ECONOMIC_ANALYSIS|Beneficiary rights, date and actual execution price remain conditional on confirmed settlement.|
|11|CA-DIL|Gross proceeds, costs, net proceeds or bounds|REQUIRES_ECONOMIC_ANALYSIS|REQUIRES_ECONOMIC_ANALYSIS|No verified costs or net proceeds. No numeric filling.|
|12|CA-DIL|Aligned value, offsets and shareholder protection|REQUIRES_ECONOMIC_ANALYSIS|REQUIRES_ECONOMIC_ANALYSIS|PX05 needs event economics or a qualified no-event interval. No band inferred.|
|13|CA-PSV|Reported EPS and revised numerator|AVAILABLE_AND_REUSABLE|AVAILABLE_AND_REUSABLE|Preserved revisions and pointers. FY22 5,821 vs 4,751 and FY24 5,571 vs 3,727. No latest-wins or double adjustment.|
|14|CA-PSV|Weighted shares and stock dividend factor|AVAILABLE_AND_REUSABLE|AVAILABLE_AND_REUSABLE|Weighted shares kept distinct from closing counts. Diagnostic denominator 8,355,675,094 only for replay.|
|15|CA-PSV|Parent equity, minority interest and year-end denominator|AVAILABLE_BUT_NOT_INTEGRATED|INTEGRATED_REVIEW_PENDING|FY22 audited p9 re-extracted. OCR label and 87.113 align with FY21 comparison. Visual review still needed.|
|16|CA-PSV|Audited page originals and revision matching|RETRIEVABLE_VIA_EXISTING_PDF_WORKFLOW|AVAILABLE_AND_REUSABLE|Verified every registered source hash and every linked original path. No altered revision adopted.|
|17|CA-PSV|Distribution and action history|AVAILABLE_BUT_NOT_INTEGRATED|INTEGRATED_PARTIAL|Notes, historical distributions, action classifier inputs and event receipts linked. Complete effective-date bridge remains pending.|
|18|CA-PSV|Inflation series|AVAILABLE_AND_REUSABLE|AVAILABLE_AND_REUSABLE|Existing inflation sensitivity retained. No new index or closing-date assumption.|
|19|CA-PSV|Real EPS and BVPS cross-check|REQUIRES_ECONOMIC_ANALYSIS|REQUIRES_ECONOMIC_ANALYSIS|FY21–25 adjusted series reproduced. Historical common denominator is a sensitivity, pending comparable cycle review.|
|20|CA-PSV|Scope change and credit cycle|REQUIRES_ECONOMIC_ANALYSIS|REQUIRES_ECONOMIC_ANALYSIS|Joined note pages for transfer and risk charges. Neo perimeter and sustainable credit-cost normalization require analysis.|
|21|CA-REINV|Retained earnings, fund transfers and distributions|AVAILABLE_AND_REUSABLE|AVAILABLE_AND_REUSABLE|Retained balance change +39,320,106 million VND. Reserve transfers and capitalizations affect it.|
|22|CA-REINV|Incremental profits and provision effect|AVAILABLE_AND_REUSABLE|AVAILABLE_AND_REUSABLE|Parent profit delta +13,181,062 million VND. Pre-provision +8,247,782 and expense reduction 8,286,012 million VND.|
|23|CA-REINV|Capex, disposal cash, investment receipts|AVAILABLE_AND_REUSABLE|AVAILABLE_AND_REUSABLE|Capex, disposal and investment-income locators extracted. Portfolio receipts cannot be attributed to a new cohort.|
|24|CA-REINV|Regulatory capital and RWA|AVAILABLE_BUT_NOT_INTEGRATED|INTEGRATED_REVIEW_PENDING|Five distinct CAR supplements joined by exact PDF identity. Regulatory and accounting scopes not silently combined.|
|25|CA-REINV|Commissioning, CWIP, disposals and outcomes|REQUIRES_ECONOMIC_ANALYSIS|REQUIRES_ECONOMIC_ANALYSIS|Commissioning and CWIP references indexed. No same-project capital and outcome pairing established.|
|26|CA-REINV|Neo transfer, JV and acquisition outcomes|REQUIRES_ECONOMIC_ANALYSIS|REQUIRES_ECONOMIC_ANALYSIS|Transfer and disposal candidates indexed. Need loss-sharing and observed cohort outcomes.|
|27|CA-REINV|BANK incremental capital productivity|REQUIRES_ECONOMIC_ANALYSIS|REQUIRES_ECONOMIC_ANALYSIS|BANK PX04 still needs attributable capital productivity. No aggregate growth proxy.|
|28|All three|Historical applicability and review|REQUIRES_ECONOMIC_ANALYSIS|REQUIRES_ECONOMIC_ANALYSIS|No qualified numeric prior for these three. Existing expiry and historical selectors remain binding.|
|29|All three|Formal source and scoring use|AUTHORITY_BLOCKED|AUTHORITY_BLOCKED|Maintenance alone supplies no admission, scoring, dispatch, publication or investment authority.|

## Recovery and lineage

21 distinct statement revisions restored to 22 catalog paths. Four missing annual capital disclosures restored, and the June 2026 original retained. Total 26 unique hashes and 27 indexed paths. The existing Nov approval and Q3 evidence are separate. The 20 null notes identities remain unchanged. Hash joins supply original-byte linkage without creating metadata. No acquisition timestamp was backdated.

Local manifest under data/manual-download/VCB/CA_SOURCE_RECOVERY_20261228.json · SHA-256 8a03204d3a9ccfa5d205773b04ee87058301ed223bd42d4803b1c95d0178cf69. Acquisition dates are not issuer publication dates.

|Original SHA-256|Verified paths relative to data/manual-download/VCB/|
|---|---|
|00398b608ac1b0d6d3aafe958e4d041ee8c1972812550a744c7fb2146c9c7481|2026-10-30-source-recovery/VCB_BaocaoTyleAnToanVon_6T_2026.pdf|
|09ed944b5db70b6f20a8785fed2dc4866e4db8abec5960c2ca71ef086a08b5d5|VCB_Baocaotaichinh_2023_Kiemtoan_Hopnhat.pdf|
|127fb0e539f92d148b8aab015b15ef76b26eae29906095d13e4051892cdf968c|2026-10-30-source-recovery/VCB_BaocaoTyleAnToanVon_2022.pdf|
|1f71919eae463bd24e6978e4ebb89d54c5c53f5b0645adf0fd439e71bdb86aa8|VCB_Baocaotaichinh_Q4_2025_Hopnhat.pdf|
|207f516f60c4d03b76e17051d90a8ee1bb0269408af468673451ca6d84f45566|2026-10-30-source-recovery/VCB_BaocaoTyleAnToanVon_2025.pdf|
|264a1b1c4e76a45357dc4c0e229558d940113cf365ce715b48a15f097eb67f84|VCB_Baocaotaichinh_Q1_2025_Congtyme.pdf|
|295f397de287f84c26dafbfa06f668604aa696a013e236253149d8547d032d1f|VCB_Baocaotaichinh_2025_Kiemtoan_Hopnhat.pdf|
|3afd2b964267c9ec5882fbaec57dabbef2707b40cace4dc0ecdab5b0f52791e7|VCB_Baocaotaichinh_Q3_2025_Hopnhat.pdf|
|63498215e56d0d61a6c27c161913395cdbac45a027017b308301b771e27aa104|VCB_Baocaotaichinh_2024_Kiemtoan_Hopnhat.pdf|
|789948b37004bdfcb11e56c0efa153bc745e4ec2b79b4336d2a8413ac87f034a|VCB_Baocaotaichinh_Q2_2025_Hopnhat.pdf|
|7f04237ba1450c5fa4cf386f21358f57d920ba16cf56c9aa16257ddfa080f3d4|VCB_Baocaotaichinh_Q3_2025_Congtyme.pdf|
|8069fe2fd507c63b7307d0470cea3cfc1c05a28ea303610083c408a8152ef886|VCB_Baocaotaichinh_6T_2026_Soatxet_Hopnhat-source-d07e68ba71.pdf · VCB_Baocaotaichinh_6T_2026_Soatxet_Hopnhat.pdf|
|9287b20688a7b28fbd3b1ee5144aae62a961989b98326ec34f3b5dffc0f5c50b|2026-10-30-source-recovery/VCB_BaocaoTyleAnToanVon_2023.pdf|
|a2869ddae22b6c9f545b360c049862ded9a323b603546bbb993b743dc6c9f957|VCB_Baocaotaichinh_6T_2025_Soatxet_Hopnhat.pdf|
|b85c589b8b310a73e741742e27d8071d8d0fb1f7d12e6ff5d9ec87f43443a95e|VCB_Baocaotaichinh_6T_2026_Soatxet_Congtyme.pdf|
|be4de57a4e56ee970ed757e4375929c0d0ad334da5fe3ea0a735efaf7bd20a64|2026-10-30-source-recovery/VCB_BaocaoTyleAnToanVon_2024.pdf|
|c1193981d825825c68b3d80944a9d9aa1e4301c4f7b6cf654b300ade93014fa7|VCB_Baocaotaichinh_Q2_2025_Congtyme.pdf|
|c444d29a046d339e93c162a43e3a69d2713e562508015697dbd9c140bda7889c|VCB_Baocaotaichinh_2022_Kiemtoan_Hopnhat.pdf|
|d17e30762fbf291a67d34481a8a7634da88861c3ce2eaf9f8882047f4ecfd164|VCB_Baocaotaichinh_2025_Kiemtoan_Congtyme.pdf|
|ea321ee81be934520ca58e57f68d616d42eec0d79dc292642a539794e058d3e6|VCB_Baocaotaichinh_Q2_2026_Congtyme.pdf|
|f25bf036ad962541961817d80b49fba2119881d75cbf7abd5c98854a8fad5321|VCB_Baocaotaichinh_Q1_2025_Hopnhat.pdf|
|f496aad21f1a731525d2d2f0f59fb4864c2204ddbab1b512f2ea8948b59d4dd4|VCB_Baocaotaichinh_Q1_2026_Congtyme.pdf|
|f6fe1a06a5edc0b768f1824007e196a7e5bb76bacb23ff4a8c9d02758faf9d09|VCB_Baocaotaichinh_6T_2025_Soatxet_Congtyme.pdf|
|fb0bc8ebbad76c175e61f7c2a7b78ae67608623a8d715d5470a08dbac00ff223|VCB_Baocaotaichinh_Q2_2026_Hopnhat.pdf|
|fd4d634f10478caa9f5f1e0b2b85f3dbae86d1f619e20f2e797ffb6ede244879|VCB_Baocaotaichinh_Q1_2026_Hopnhat.pdf|
|fe91531d279a3b13332794e2a11fabcee94d7988347638a24c0de03fe41e0b1c|VCB_Baocaotaichinh_Q4_2025_Congtyme.pdf|

## Execution receipts

Local store outputs/ca-maintenance-20261228/executions. The online run exec-086b008706d8a9af539fcd83 captured the two incomplete Vietstock responses. The subsequent retained passes handled previously offline iCloud files and integration changes without repeating the network calls. Inventory COMPLETED describes the worker, not source sufficiency. Each retained financial column below counts candidate locators including variants, not unique admitted facts.

|Issuer|Retained execution|Notes documents|PDF rows|CafeF rows|TCBS 5.11|Exact historical PDF identities at indexed paths|
|---|---|---:|---:|---:|---:|---:|
|VCB|exec-9beaf7eb9f5ad07f05867ac2|26|669|156|11|26/26|
|ACB|exec-dedd8eb0170c5c46565408b4|12|295|702|11|12/12|
|TCB|exec-13fb9bef7f15883fc9a88626|13|712|663|11|0/13|
|MBB|exec-4402f380feafe1636ee46ee5|17|466|702|11|0/17|

TCB and MBB paths do not represent their complete retained corpus. Regression did not acquire other issuers’ missing files. Only VCB received live acquisition. TCBS and CafeF used retained captures. VCB financial normalization returned 240 candidate facts. Original long annual responses /168, /170, /172 and /174 remain schema failures. The shorter annual responses do not erase them. The existing financial gate still surfaces unresolved attempts.

The diagnostic EPS series in VND/share is 2357.37, 3178.02, 3645.10, 3726.63, 3853.89. Parent BVPS is 13056.91, 16223.43, 19737.33, 23470.62, 26866.44. These reproduce retained numerators in million VND times 1,000,000 divided by the shared denominator. They are not five independently verified statutory share counts. Real growth and historical score eligibility were not recomputed.

## Integration and limits

- tools/scoring/vn30_goal.py and vn30_goal_sources.py extend the existing prospective goal graph. The capital_inputs operation runs under the existing lease and emits a content-addressed receipt. Existing corporate_actions handles the calendars separately. The MBB resume exception remains. No new economic selector or permission.
- skills/vn30-rollout-orchestrator/scripts/capital_inputs.py handles one scoped maintenance job. It reads local TCBS, PDF and CafeF evidence, flags unresolved EPS comparisons, validates retained market inputs and replays a matching diagnostic when available. It does not construct a new diagnostic for another issuer.
- skills/read-pdf-json-first/reconcile.py checks issuer folders and approved source pins, uses existing transport and exclusive installation, and offers targeted page extraction. Legacy scripts/lib/manual_display.py, vision-ocr.m and vietstock_source_policy.py were recovered byte-for-byte from 89e6a2bd14df807f39d1b08c2246245fa3b5ca33. PyMuPDF 2.3 was installed in a temporary directory only. Apple Vision returned 112 observations and two candidate columns. The separate page artifact is data/manual-extracted-pdf/VCB-FY22-p9-maintenance-20261228.json. Re-extraction requires a working PyMuPDF and macOS Vision environment.
- Updated orchestrator, PDF-first, Vietstock dividend and market-action skills plus REBUILT_DATA_WORKFLOW.md and VIETSTOCK_ONLY_SOURCE_POLICY.md. Retired full corpus rebuild, dynamic discovery, supplement builder and full database verifier are not restored or required by this scoped path. Exact known routes only. No live acceptance of a new source policy.
- tests/unit/test_ca_acquisition.py covers exclusive installation, conflicts, scope, treasury pagination, zero handling, retained data and goal receipts. Targeted suite: 9 capital acquisition tests, 5 goal-source tests and 2 treasury tests passed. The ACB acquire regression uses an isolated store without an online window. It checks dispatch and denial of source promotion, not production completion.

