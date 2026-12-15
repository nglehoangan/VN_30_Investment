---
name: equity-s1-s5-assessment
description: Đánh giá nghiên cứu cổ phiếu theo S1 lợi nhuận kinh tế, S2 thanh khoản, S3 vị thế cạnh tranh, S4 giá/corporate actions và S5 định giá; tái sử dụng bằng chứng hiện có, áp dụng hợp đồng M3/M4 theo ngành và xác định chính xác điều kiện đóng issue. Dùng cho đúng một mã mỗi lần gọi, không tự cấp điểm chính thức hay kích hoạt production.
---

# Đánh giá cổ phiếu S1–S5

For all prospective full scoring assessments apply the mandatory [FR01–FR12 financial reporting baseline and incremental scoring](../../docs/03%20SCORING/FINANCIAL_REPORTING_BASELINE_AND_INCREMENTAL_SCORING.md). Keep scoped diagnostics and exact retained replays under their existing contracts.


## Single-ticker execution — owner amendment

Bắt buộc đúng **một `ticker`** cho mỗi lần gọi; từ chối ALL, wildcard, danh sách, nhiều mã ghép chuỗi hoặc lặp tham số ticker. Chọn `universeVersion` đã pin và `referenceDate` liên quan; kiểm tra membership/security identity trước xử lý bằng [contract dùng chung](../vn30-rollout-orchestrator/references/single-ticker-contract.md).

```sh
python3 -B skills/vn30-rollout-orchestrator/scripts/runtime.py prepare \
  --skill equity-s1-s5-assessment --ticker VNM --reference-date 2026-10-30 \
  --purpose RETROSPECTIVE_RESEARCH --universe-version vn30-20260803-reviewed-20261115 --sector INDUSTRIAL
```

Ví dụ trên chỉ minh họa bộ tham số VNM. Lệnh này chỉ tạo context, không chạy worker. Dùng ticker/context đã kiểm tra khi thực hiện các bước dưới đây; worker/script cũ không phải lối bỏ qua guard. Output/evidence/checkpoint/blocker phải gắn executionId và đúng ticker. Không tái dùng authority, assessment, deployment hoặc publication permission của mã khác. Chỉ kiểm kê/readiness toàn universe mới được read-only nhiều mã; xử lý nhiều mã phải qua [orchestrator tuần tự](../vn30-rollout-orchestrator/SKILL.md), concurrency=1. Không tự cấp approval hoặc kích hoạt production.


Dùng trong repository VN_30_Investment. Các đường dẫn `docs/`, `src/`, `data/`, `skills/` dưới đây tính từ gốc repo. Skill là quy trình nghiên cứu và đối chiếu acceptance, không phải pipeline tự động bảo đảm đóng S1–S5 hoặc công cụ phát lệnh giao dịch.

## Đầu vào và hợp đồng

Nhận mã, sàn, cutoff, ngành, mục đích, phạm vi S1–S5 và vị trí bằng chứng đã có. Nếu chưa có ngành, xác định từ hoạt động kinh doanh và hợp đồng ngành trước khi chọn mô hình. Dùng cutoff được yêu cầu; không đổi ngày để bỏ nghĩa vụ hoặc tận dụng thông tin tương lai. Xem [hợp đồng đầu vào/đầu ra](references/contract.md) khi tạo hồ sơ.

- Đọc `AGENTS.md` và phiên bản áp dụng của `docs/01 SYSTEM/SCORING_MODEL_v1.0.md`, `docs/03 SCORING/METRIC_DEFINITIONS.md`, `docs/03 SCORING/SECTOR_NORMALIZATION.md`, `src/domain/scoring/methodology.ts` (RUBRICS), `src/domain/scoring/methodology/sectors.ts`. Đối với S5, đọc thêm `docs/04_DECISION_ENGINE/DECISION_ENGINE.md`, `DECISION_TEMPLATE.md`, `BUY_RULES.md` trong cùng thư mục. Ghi đường dẫn, section và hash thực tế; skill không thay thế policy.
- Đọc acceptance kế nhiệm mới nhất của đúng mã/ngày/phạm vi. Giữ phần đã đóng, chỉ xem lại khi có defect hoặc bằng chứng mâu thuẫn cụ thể. Không suy ra mọi acceptance có chữ CLOSED đều tương đương.
- Chọn phương pháp theo [hướng dẫn S1–S5 và ngành](references/methods.md). Đọc [bài học VNM](references/vnm-reference.md) khi cần ví dụ về xử lý giới hạn dữ liệu; các số liệu, haircut, thuế, payout, terminal growth và kết luận VNM không phải mặc định cho mã khác.

## Bằng chứng trước, bổ sung đúng phần thiếu

Thông báo Owner sửa ngày 2026-12-07 áp dụng trong suốt Analyst research và đánh giá từng rubric. Khi gặp thiếu hụt có thể thay đổi kết luận, chủ động tìm, tải và thẩm định nguồn công khai theo policy hiện hành. Tùy rubric, kiểm tra BCTC năm và giữa niên độ, dữ liệu tài chính lịch sử, ngành và doanh nghiệp so sánh, giá và quyền, quản trị, vốn và rủi ro. Nếu nguồn chính thiếu, dùng nguồn thay thế đủ điều kiện hoặc phương pháp ước tính đã duyệt. Áp dụng [quy tắc bổ sung, cutoff và provenance](references/contract.md#bổ-sung-bằng-chứng-trong-quá-trình-đánh-giá).

1. **Dùng nguồn đã có trước.** File, JSON và observation API do chủ sở hữu cung cấp hoặc đã xác nhận là nguồn chính thống cho đánh giá trong phạm vi được cung cấp. Tái sử dụng canonical facts, nguồn đã giữ, receipts và quyết định có sẵn. Khi nguồn đã có đúng số liệu cần dùng, dừng tìm nguồn cho số đó. Bỏ qua xác minh lại xuất xứ, tải lại, xin xác nhận lại và đối chiếu chéo cùng số liệu với nguồn khác.
2. **Kiểm tra việc sử dụng số liệu.** Gắn đúng mã, kỳ, cutoff, phạm vi, phiên bản, đơn vị, trường và công thức. Lưu đường dẫn, trang hoặc JSON Pointer và hash đã có. Quy tắc này áp dụng cho việc chọn đúng số liệu và tránh tính trùng. Nếu hai bản đã lưu mâu thuẫn hoặc file có lỗi cụ thể, ghi rõ xung đột trước khi dùng trường bị ảnh hưởng. Với PDF, dùng JSON đúng document/period/scope/revision trước theo [skill đọc PDF](../read-pdf-json-first/SKILL.md).
3. **Chỉ tìm bên ngoài khi thiếu đúng số liệu.** Tìm trên website của đơn vị công bố hoặc kênh chính thức được phép cho loại tài liệu. Áp dụng Vietstock-only hiện hành khi tìm/tải BCTC VN30. Lưu và dùng trực tiếp công bố phù hợp với kỳ, phạm vi và chỉ tiêu, kể cả tài liệu chủ sở hữu bổ sung. Một nguồn chính thống phù hợp đủ cho số liệu đó, không cần tìm nguồn thứ hai để xác nhận. Nếu vẫn thiếu, nêu cho chủ sở hữu tên hoặc loại báo cáo, kỳ, phạm vi và mục/bảng hoặc trường cụ thể có thể cung cấp. Tiếp tục các phần đánh giá đã có dữ liệu.
4. **Lưu phần thiếu để lần chạy sau tìm lại.** Nếu chưa thấy trên các kênh đã tìm và chủ sở hữu chưa cung cấp được, ghi “chưa tìm thấy công bố”, kèm ticker, cutoff, rubric, trường cần bổ sung, nguồn đã rà, ngày rà và lần công bố hoặc tài liệu cần kiểm tra tiếp. Lưu cùng hồ sơ assessment hoặc blocker/checkpoint hiện có. Khi chạy lại, đọc hồ sơ này trước và kiểm tra công bố mới phù hợp với cutoff hoặc bằng chứng hồi cứu được phép.
5. **Giải quyết rubric bằng dữ liệu hiện có.** Chốt phần đủ căn cứ. Dùng phép thay thế được methodology cho phép, khoảng bảo thủ hoặc độ nhạy khi phù hợp, ghi confidence và điều kiện đổi band. Giữ N/R hoặc OPEN nếu phần thiếu có thể đổi band và chưa có cách thay thế được phép. Phân loại FACT, ESTIMATE, ASSUMPTION và ANALYST_JUDGMENT. Phát biểu của issuer được ghi theo đúng nội dung công bố. Giữ dữ liệu thiếu, null, dash và số 0 riêng biệt.

## Thực hiện trong phạm vi yêu cầu

| Issue | Kết quả cần đạt | Tài nguyên tái sử dụng |
| --- | --- | --- |
| S1 | Lợi nhuận chuẩn hóa, vốn nhất quán, mức sinh lời so chi phí vốn, độ bền và comparability | Financial facts/S1 đã đủ điều kiện; dùng phép thay thế ngành hiện hành |
| S2 | Nguồn thanh khoản/nghĩa vụ theo bucket, base/stress có căn cứ, distribution resilience | Financial notes, liquidityLadder, fundingSensitivity; không yêu cầu chi tiết hợp đồng không bắt buộc |
| S3 | Các topic IC-POS có evidence/counterevidence, định nghĩa thị phần nhất quán, confidence/invalidation | `RUBRICS`, issuer disclosures và own-history/absolute economics nếu policy cho phép |
| S4 | Raw close, cổ tức/capital actions, số cổ phiếu đúng cutoff và giới hạn purpose/time | `skills/vn30-market-price-corporate-actions/SKILL.md`; không nhân bản fetching/admission logic |
| S5 | Mô hình vốn chủ nhất quán, Bear/Base/Bull, sensitivity, MOS/5Y return hoặc N/R có lý do | Kết luận S1–S4 và hợp đồng M3/M4; chọn mô hình đúng ngành |

S4 là đầu vào cho S5 khi cần giá/cổ phiếu/cổ tức; không buộc phải chạy lại theo số thứ tự. Mỗi lần gọi chỉ nhận đúng một ticker đủ điều kiện theo phiên bản VN30/ngày tham chiếu. Yêu cầu nhiều mã phải được chuyển sang queue tuần tự của orchestrator, không truyền danh sách vào Skill. Nghiên cứu ngoài VN30 cần workflow/phạm vi khác được cho phép, không vượt guard của Skill này.

## Quy tắc đóng issue

- Đối chiếu từng yêu cầu bắt buộc với rule chính xác, bằng chứng, phép tính, giới hạn và materiality. Không thêm project-level attribution, lịch đáo hạn từng sổ, peer percentile hay chứng nhận mới nếu hợp đồng không yêu cầu.
- Ưu tiên principle-equivalent metric, khoảng bảo thủ có căn cứ, rồi N/R theo missing-data policy. Không tự cho 0, midpoint hoặc điểm tối đa. N/R được phép không tự biến thành CLOSED: kiểm tra liệu phần không biết có thể đảo ngược kết luận bắt buộc hay khiến category không thể chấm tin cậy.
- CLOSED chỉ khi kết luận nghiên cứu đủ bằng chứng, tái lập, không còn mâu thuẫn kinh tế vật chất và đáp ứng yêu cầu áp dụng. Test PASS là điều kiện kiểm tra, không phải bằng chứng kinh tế độc lập. BLOCKING phải nêu đúng missing input/decision, rule, ảnh hưởng, authority và hành động nhỏ nhất. NON_BLOCKING chỉ là disposition của thiếu hụt, không tự là một acceptance toàn stage.
- Khi phân loại lại stress/chi tiết tùy chọn, giữ kết quả bất lợi và lý do policy; không xóa nghĩa vụ, đổi cutoff hoặc chọn giả định để đạt CLOSED. Không tạo thêm milestone hay approval loop chung chung.

## Kiểm chứng và bàn giao

Lưu outputs theo [contract](references/contract.md). Replay cùng input/policy/model bytes phải cho cùng economic/acceptance outputs; không đưa thời gian chạy biến động vào payload deterministic. Kiểm thử công thức/phạm vi/units, double counting, thiếu/xung đột bằng chứng và case adverse liên quan. Chạy suite miền đã bị tác động; không chạy live ingestion để kiểm tra tài liệu. Hash-check dữ liệu và policy được bảo vệ trước/sau. Không tuyên bố test/corpus replay chưa thực hiện.

Bàn giao bảng S1–S5 và blocker hiện tại, giả định làm đổi kết quả, confidence, dữ liệu người dùng thật sự cần bổ sung (nếu có), cùng đường dẫn output. Đóng research không hoàn thành toàn bộ scoring, nguồn, executable trust, PIT hay M1/decision gates.

Standing Authority per Version hiện hành không cần xin lại từng fact/PDF; dùng route hiện có trong skill S4 khi admission được yêu cầu. Quy tắc nguồn chính thống ở trên áp dụng cho bằng chứng assessment. Admission, purpose/PIT, quyền scoring và các cổng quyết định vẫn theo hợp đồng có quản trị hiện hành. Không tự cấp approval, sửa manifests cho khớp, promote VNM17 pending, cho điểm chính thức, đổi M3/M4, portfolio/NAV hoặc production. Chỉ commit/push/triển khai khi có chỉ thị tương ứng; dừng ở phạm vi đánh giá được giao.

## Độ tin cậy 0–10 cho scoring nghiên cứu

Khi dữ liệu chưa đầy đủ, đọc [thang độ tin cậy bằng chứng](references/evidence-confidence.md). Tiếp tục đánh giá rubric có căn cứ theo mốc hiện hành, báo riêng điểm, độ tin cậy và độ phủ. Giữ N/R khi chưa đủ căn cứ áp dụng band. Ghi rõ dữ liệu cần rà lại ở kỳ công bố sau. Giữ nguyên các cổng M1 và quyền chấm điểm chính thức.

Khi rà soát readiness S5 hoặc bàn giao sang M6.5, dùng [hợp đồng Structural Evaluation Gaps](../../docs/03%20SCORING/STRUCTURAL_EVALUATION_GAPS_v1.0.md). Ghi riêng tình trạng mapping, đủ điều kiện PIT, assumptions và sensitivity. Dùng lại bằng chứng và review đã giữ, và lấy vị thế, NAV, cash thực thi từ projection M6.3 có thẩm quyền.

Khi FY là nền đánh giá hoặc có báo cáo kỳ mới, dùng phụ lục [SEGM v1.2](../../docs/fundamental-data-engine/structural-evaluation-gaps/2026-11-23/SEGM_V12_ANNUAL_REASSESSMENT.md) của Prepare. Giữ báo cáo FY cuối cùng đủ điều kiện và phân kỳ số liệu interim. Chuyển các nhánh định giá và quyết định bị ảnh hưởng sang bộ tính và người rà soát hiện có.

## Public-data assessment routes

Dùng route đúng ngành cho từng rubric. Tái sử dụng evidence đã admit, dựng đầu ra mô hình từ dữ liệu công khai và dừng truy tìm chỉ số gốc khi proxy hợp lệ đã đủ. Follow the [Approved Baseline v1.0 and stopping rules](../../docs/03%20SCORING/PUBLIC_DATA_PROXY_SPECIFICATION_23_RUBRICS.md#evidence-discovery-workflow-and-stopping-rule).

Khi chẩn đoán N/R, trước hết dựng hoặc tái dùng sản phẩm phân tích theo từng topic và kiểm band thấp có thể bảo vệ. Ghi riêng căn cứ kinh tế và kết quả binding hiện hành (dataset, assessment, runtime, authority). Thiếu assessment hoặc binding không phải thiếu công bố. Dừng ở blocker đã chứng minh và ghi điều kiện mở lại.

Với BQ-EQ, áp dụng [Approved Baseline v1.0](../../docs/03%20SCORING/BQ_EQ_EVIDENCE_SUFFICIENCY_v1.0.json) theo thứ tự lợi suất trực tiếp, chỉ tiêu tương đương ngành, khoảng bảo thủ, bằng chứng kinh tế kết hợp rồi N/R. Kiểm lợi suất, độ bền và chi phí vốn phù hợp. Ghi rõ khi biên lợi nhuận trở thành điều kiện và xử lý phản chứng trọng yếu. Cổng validation FPT chỉ thực thi nghiên cứu cô lập.

Với cập nhật BQ-EQ, dùng [Approved Baseline v1.1](../../docs/03%20SCORING/BQ_EQ_INCREMENTAL_ASSESSMENT_v1.1.json). Giữ phương pháp nền qua các kỳ, rà bằng chứng mới và tác động trọng yếu. Khi thiếu phép tính hiện hành, chỉ ghi `CARRIED_FORWARD` nếu bằng chứng xác nhận band cũ còn áp dụng và chưa đến mốc bắt buộc đánh giá lại. Lưu ngày đánh giá gốc, kỳ dữ liệu, ngày rà, độ tin cậy và trigger riêng. Khi không thể kế thừa, thực thi các route D1–D8 trước khi ghi N/R. ROIC lịch sử giữ đúng kỳ của nó.

Với [BQ-EQ v1.2](../../docs/03%20SCORING/BQ_EQ_INCREMENTAL_ASSESSMENT_v1.2.json), giữ bản đánh giá lịch sử hợp lệ mới nhất kể cả khi điểm hiện hành chưa xác nhận. Dùng `UPDATE_PENDING` khi thiếu bằng chứng cập nhật và `MATERIAL_REVIEW_PENDING` khi tác động trọng yếu chưa xác định. Dùng `INVALIDATED` khi review xác nhận tác động kinh tế làm điểm cũ mất hiệu lực cho kỳ hiện hành. Báo riêng điểm lịch sử, điểm hiện hành và điều kiện xếp hạng hay hành động.

Theo [phụ lục Effective Score D19–D23](../../docs/03%20SCORING/BQ_EQ_EFFECTIVE_SCORE_ADDENDUM_v1.2.json), điểm BQ-EQ lịch sử còn đủ điều kiện có thể đóng góp tạm tính cho nhóm BQ, độ phủ và phân tích nghiên cứu trong khi rà soát đang chờ. Báo riêng điểm tái đánh giá hiện hành và nguồn kỳ gốc của Effective Score. Giữ nguyên trọng số và tổng điểm rỗng nếu thiếu rubric. Điểm tạm tính không cấp quyền xếp hạng chính thức hay ra quyết định đầu tư.

Với [BQ-MOAT v1.0](../../docs/03%20SCORING/BQ_MOAT_EVIDENCE_SUFFICIENCY_v1.0.json), liên kết cơ chế cạnh tranh với hành vi khách hàng hoặc kết quả vận hành quan sát được. Chọn band theo độ bền tương ứng và nêu giới hạn của chỉ báo công khai về giữ chân, chi phí chuyển đổi hoặc định giá hợp đồng. Rà FTEL theo tác động lên cơ chế cạnh tranh. Kế thừa và tổng hợp Effective Score theo cùng quy tắc nghiên cứu đã duyệt cho BQ-EQ.

**BQ-MOAT cho BANK.** Gắn cơ chế phân phối số với giao dịch thực tế, khách hàng phát sinh giao dịch hoặc sử dụng sản phẩm tiền gửi qua cùng kênh. Gộp chỉ báo cùng cơ chế khi chọn band. CASA, chi phí vốn theo nhóm so sánh, dịch chuyển nhóm nợ và dự phòng dùng để kiểm tra luận điểm huy động hoặc thẩm định. Số dư tổng hợp và kế hoạch triển khai chưa xác nhận hành vi cùng kênh. Kiểm tra vai trò của chuyển dịch từ quầy sang app và ưu đãi. Band cao hơn cần bằng chứng độ bền tương ứng.

[Ví dụ ACB đã duyệt](../../docs/fundamental-data-engine/acb-bq-moat/2026-11-30/ACB_BQ_MOAT_APPROVED_RESEARCH_BASELINE_v1.0.json) dùng hoạt động ACB ONE để xác lập FY2025 3/6. Tại 30/11/2026 direct là N/R và Effective Score là 3/6 PROVISIONAL. Khi bàn giao Company Assessment, giữ nguồn gốc FY2025 và trạng thái direct. Vòng nghiên cứu đã đóng chỉ mở lại theo trigger có bằng chứng đủ điều kiện hoặc khi cơ chế bị ảnh hưởng trọng yếu.

Áp dụng [amendment BQ-CASH và BQ-RES](../../docs/03%20SCORING/BUSINESS_QUALITY_CASH_RES_AMENDMENTS_v1.0.json) khi hoàn tất Business Quality. BQ-CASH kiểm hiện thực hóa và ghi nhận lợi nhuận, mức trọng yếu của vốn lưu động và khoản bất thường, cùng phạm vi CFO/NPAT. Giữ tổng CAPEX nếu chưa đủ căn cứ tách. BQ-RES kiểm mức độ tập trung và tính chu kỳ, dùng bằng chứng giá và stress theo band. Giữ riêng Effective Score tạm tính, điểm hiện hành và quyền sử dụng chính thức.

## Governed category rollout

Category execution parameters use one ticker with `category`, `cutoff`, `methodologyVersion`, `priorAcceptedCategories` and `executionScope`. Resolve the cutoff and category from the approved candidate. Preserve prior accepted categories on identical inputs.

Apply the approved rubric classifications CORE, CONDITIONAL, SUPPORTING, BAND-DEPENDENT and MAXIMUM_ONLY. Select the actual defensible existing band before execution. For Financial Health qualify capital, asset quality, sector-equivalent leverage, timed obligations and accessible resources; use approved public proxies and reproducible analyst stress estimates with explicit funding and capital response. Incomplete supporting topics do not imply missing CORE evidence.

[Approved Financial Health baseline](../../docs/03%20SCORING/WP2_FINANCIAL_HEALTH_AMENDMENT_v1.0.json)

### Approved Financial Health A/B routes

For FH-LIQ and FH-STRESS, apply the [approved v1.2 amendment](../../docs/03%20SCORING/WP2_FINANCIAL_HEALTH_ANALYST_RISK_v1.2.json) to one ticker and the requested Financial Health periods. Method B retains the canonical direct bands and takes priority. For eligible detail gaps, Method A assesses a distinct public-data risk profile, capped at 3/4 for FH-LIQ and 4/5 for FH-STRESS. Reuse the qualified source-bound financial product and sector normalization, including bank and property conventions. Preserve observed facts, calculations, estimates and scenario assumptions separately. Avoid repeat discovery.

Record an explicit analyst band or N/R before validation, with evidence for the selected conclusion, adjacent-band rationale, counterevidence disposition and limitations. Review whether each unresolved dependency affects that band. Never infer points from a ratio or treat unverified resources or actions as certain. Record the five confidence dimensions independently of points, and enforce the existing freshness, invalidation and historical eligibility checks. Carry method and band semantics through research consumers with no formal gate credit or assumed cross-route cardinal equivalence. Keep genuine N/R distinct from outside scope.

[Historical v1.1 replay contract](../../docs/03%20SCORING/WP2_FINANCIAL_HEALTH_DUAL_ROUTE_v1.1.json)


### Approved Growth Quality research routes

For one ticker and an eligible cutoff, apply the [WP3 Growth Quality baseline](../../docs/03%20SCORING/WP3_GROWTH_QUALITY_AMENDMENT_v1.0.json). Use B first for History and Forward, and Direct → unchanged PX02 → Capital Productivity Profile for Incremental. Method A uses route-specific bands capped at 4/5, 4/5 and 3/5 respectively. Record proposals before validation and preserve sector normalization, confidence, counterevidence, method identity and research-only authority. Preserve the separate economic channels and mixed-route comparability limits.

Compare normalized history with a public growth profile. Chain EPS only within documented adjusted comparison pairs and assess M&A, dilution and base-effect materiality. Use a source-linked 3–5-year forward model or analyst outlook, with sector-equivalent measures and explicit funding, working capital and execution constraints. For incremental productivity, require aligned earnings and deployed-capital evidence across relevant windows.


### Approved Industry & Competitive Position research routes

Apply the [WP4 baseline](../../docs/03%20SCORING/WP4_INDUSTRY_COMPETITIVE_POSITION_AMENDMENT_v1.0.json) for one ticker, a pinned cutoff and sector. Use Direct before Public Industry Structure or Cycle Exposure. Competitive Position uses Direct → unchanged PX03 → Competitive Capability. Method A ceilings are 3/4, 3/4 and 1/2. Preserve canonical bands, sector normalization, source eligibility, counterevidence and confidence. Qualify evidence ownership against accepted BQ, FH and GQ. Keep shared observations distinct from independent corroboration and research separate from formal gates.

Define product, geographic, customer and segment scope before assessing. Industry structure needs external corroboration, capability needs actual wins and delivery, and cycle exposure needs distinct two-sided demand and vulnerability evidence.


### WP5 public information and forecast policy

Use the [five-stage VN30 lifecycle](../../docs/fundamental-data-engine/wp5-bank-v30-release/VN30_SCORING_LIFECYCLE_SIMPLIFICATION_v1.0.md) for the user-facing workflow, consolidated final approval and resume boundaries. Preserve exact historical pins.

For an explicitly enrolled local Mac, follow the [Personal Owner Mode procedure](../../docs/fundamental-data-engine/wp5-bank-v30-release/PERSONAL_OWNER_MODE.md). Use an exact Owner-attested substantive review only for the rubrics it actually covers.

**Choose the execution version once.** Historical replay uses its exact original executable pin. For prospective BANK research, use the [v3.0 forecast and parameter policy](../../docs/03%20SCORING/WP5_ANALYST_FORECAST_METHODOLOGY_v3.0.md) after the host validates its signed activation and effective date. The activated BANK route executes qualified Method B before Method A within v3.0, including zero. A v3.0 OPEN or an invalid registration must not trigger a retry under v2.2, v2.1, v2.0 or v1.2. Until signed activation, v3.0 is available only within exact isolated authority. Use the active approved registry for current governed execution and for non-BANK sectors. BANK mappings do not extend to non-BANK sectors. Retain original files and publication pins for replay.


**Resolve inputs and qualify evidence.** Start with retained qualified evidence, calculations, issuer routes and earlier failed attempts. Compare the new evidence, assumptions, reporting perimeter, price, shares and events with the previous assessment. Reuse matching work and reassess affected dependencies only. If information is still needed, proceed through eligible public historical facts, reproducible calculations, supported current proxies, evidence-based forecasts, then supported model assumptions for unobservable parameters. Record the exact gap only after applicable alternatives are exhausted. Require exact cutoff identity and raw price, outstanding-share basis and investor entitlement under the existing market and evidence contracts. Use the [external evidence intake skill](../vn30-external-research-evidence/SKILL.md) when acquiring external reports. An external forecast of the exact value is optional under RR08. Distinguish source publication and availability from scenario target dates, and keep retrospective verification separate from cutoff-public or formal PIT claims.

Record historical facts as `FACT`, reproducible metrics as `DERIVED`, and current proxies, forecasts and assumptions as the applicable existing estimate/assumption kind. In the v2 proposal use `ANALYST_ESTIMATE` for model inputs constructed by the Analyst, with purpose (current proxy, dated forecast or model assumption) stated in scope and rationale. Record unsupported inputs with their applicable unqualified, sensitivity or unsupported status. Preserve missing values as missing. Classification and qualification are separate. For each proposed operand or range, give dated references, reproducible derivation, units and period, issuer and sector scope, alternatives, material counterevidence, downside, interactions with other inputs, sensitivity, and limitations. Forward-looking estimates can qualify on this basis without an exact broker forecast. Sensitivity-only inputs cannot carry a scored conclusion. Preserve the five confidence dimensions and independent RV01–RV06 challenge, RB01–RB05 dispositions, and the existing single-revision and exact proposal lineage.

**Common forecast standards across sectors.** Use the following operating standards within the existing workpaper, proposal, uncertainty and reasonableness-review fields. They do not add approval gates.

- **JQ01–JQ02 · Evidence and arithmetic.** Bind cutoff-eligible anchors and reproducible calculations to each material operand. Check scope, periods, units, model equations and ownership. Reconcile per-share inputs and corporate actions on the same entitlement basis.
- **JQ03–JQ04 · Joint economics.** Test each path as a complete economic case: funding, operations, credit or reinvestment, retention, capital and exit must work together. Anchor assumptions in historical results, sector economics and observable constraints. Public proxies and Analyst forecasts can qualify without internal guidance, exact external forecasts or proof of future outcomes. Several plausible inputs chosen separately do not establish a plausible combined path.
- **JQ05–JQ06 · Conservative case and material risk.** Explain why the conservative path is economically supported, including adverse conditions that could change the conclusion. Consider funded capacity, permanent impairment, recovery, capital requirements and dilution together. Separate already booked losses, recurring provision and incremental loss. Credit capital proceeds and reflect the corresponding shareholder dilution once. Keep severe sensitivities visible when relevant. Explain immaterial precision gaps without promoting them into mandatory dependencies. A conservative case need not combine unrelated adverse extremes or bound every conceivable future.
- **JQ07 · Decision sufficiency.** State which economic conclusion the qualified evidence supports and what would move it to an adjacent band. Use a qualified range or independently supported conservative case where permitted. Cross-band dispersion alone does not block the conservative-case route. An unresolved material joint assumption can still prevent a band. Record the specific failure and why available alternatives do not resolve it.
- **JQ08 · Future reconciliation.** Bind the forecast date, scenario and evidence to its original assessment. Reconcile later actuals only in a subsequent eligible assessment under the lifecycle below.

Apply the sector procedures within that joint qualification:

- Normalize common-owner earnings and cash realization using the relevant filing series and matched share basis. Reconcile one-offs, credit losses and recoveries, taxes, minorities, cyclical margins, and working capital or reinvestment. Separate annualization, historical earnings-to-current-book proxies and forward profit on average book. For banks, bridge yields, funding costs, credit expenses, operating costs, tax and common equity before choosing sustainable ROE. For other sectors use the approved cash flow, asset valuation, unit economics or normalized earnings method, with matching reinvestment and cycle assumptions.
- Estimate the applicable equity hurdle or WACC with dated market inputs and disclosed proxy choices. Reconcile currency, risk-free yield, issuer or eligible sector beta, country premium and discount rate conventions. Avoid charging country risk twice. Keep investor hurdle, equity discount rate, enterprise WACC and modeled IRR distinct.
- Build funded growth from operating economics, retained capital and financing capacity. For banks separate deposit and wholesale funding, credit costs, common equity and regulatory capital/RWA. For other sectors use operating cash conversion, reinvestment, financing and the relevant capacity constraints. Calibrate terminal profitability toward evidence-supported economic spreads and choose terminal growth consistent with mature demand, productive reinvestment and distributions. Keep terminal growth below the applicable discount rate for perpetual-growth models. Verify payout capacity and entitlement before crediting dividends. Assess comparable fair multiples on normalized economics, provenance and sector scope. Use reverse valuation and approved cross-checks to test implied assumptions and identify common dependencies.
- Apply an economically defensible conservative scenario. For banks reconcile historical write-offs and recoveries, on-book and watchlist migration, allowance and collateral coverage, sector exposure and dated regulatory capital. Separate existing provisions and recurring forecast costs from incremental permanent impairment. Test recovery timing, retained earnings, RWA relief and external financing as distinct paths. Where recapitalization is modeled, reconcile loss, proceeds, issue price, entitlement and dilution in the same shareholder basis. Apply equivalent economic impairment and funding checks in other sectors. A conservative scenario does not require an absolute floor across all possible outcomes.

**Select a defensible band using SS01–SS08.** Compare materially plausible cases against normalized history, current operations, sector and macro conditions, joint economic feasibility and contrary evidence. Record the most defensible rubric-specific reference, why alternatives are less appropriate, and the supported band or exact OPEN dependency. A label such as central or conservative does not by itself make a scenario representative. Assign scenario probabilities only under an approved route with evidence for the weights. Independent review challenges the economic selection and band.

**Apply confirmed-first scoring.** Preserve the full Method B → A chain, including qualified zero. After it yields no qualified numeric result, consider provisional B before provisional A only where the essential evidence gates are met and the selected case affirmatively supports the proposed band despite explicitly managed forecast uncertainty. Separate confidence from points. Pending proposals remain outside accepted coverage. An independently accepted, unexpired provisional forecast is research-only and does not confer official score, ranking or actionability. Record approved expiry and early invalidation triggers. Apply this prospective route only under its separately authorized execution scope.

**Apply rubric-specific judgment under the selected version.** For an activated BANK v3.0 run, use the linked v3.0 rules for relative valuation, selected expected IRR and adverse asymmetry. The following legacy-specific model fields apply within their approved versions. For VAL-PRIMARY, consider qualified ranges, economic cross-checks, the price relationship and material counterevidence. Method A can use one supported sector model and a reasoned cross-check. Preserve the applicable detailed Method B standard. Explain why the adjacent bands are less appropriate. For VAL-RET, bind funded earnings, five-year investor entitlement, dilution, cash timing, exit value and material uncertainty. Use zero dividend credit where appropriate, no favorable rerating and a supported adverse contraction check. Use the scale-free route only on a qualified comparable foundation. Choose `QUALIFIED_RANGE` when the complete qualified range supports one band. For an independently supported conservative case use `CONSERVATIVE_CASE`, binding its economic dependencies, no-rerating comparison, contraction and material adverse mechanisms. Disclose plausible alternatives and explain exclusions. Unqualified unrelated boundaries are sensitivity context and do not select points. For VAL-MOS, bind an impairment-reviewed conservative value and the `impairmentAssessment` loss bridge, with eligible references. Document whether the loss is already reflected, has a separately estimated material increment, or leaves no material residual. Record material unmodeled exposure as OPEN. Show how booked, recurring and incremental losses transmit to per-share value without double counting. Missing evidence does not establish poor asymmetry. Do not stop at sensitivity tables when a supported band is available. When none is available, explain the exact economic dependency, contrary evidence, approved alternatives exhausted and the blocker class. Distinguish missing public fact, unsupported estimate, genuine economic uncertainty, Analyst interpretation, native implementation, methodology and authorization. Preserve distinctions among zero, open and genuine N/R.

**Version and learn in the existing assessment lifecycle.** Use the existing workpaper, freeze, evidence references and predecessor links. In the existing scope and rationale record forecast as-of date, target dates, observable evidence cutoff, model/version, assumptions and expected interval or scenario. When cutoff-eligible actuals arrive, bind their source and original disclosure date in the successor assessment, compare like-for-like with the original dated forecast, compute deviations where comparable and explain material causes. Update only affected inputs and forward estimates in the successor. Recalculate the band on a changed eligible raw price and requalify the model after a material financial or share change. Use the existing [incremental assessment and Future Evidence Register](../vn30-incremental-scoring/SKILL.md) for scheduling or reassessment triggers. Keep original forecasts, bands, eligibility decisions and receipts intact. Never put a subsequently disclosed actual into the earlier forecast freeze or recast its score. Keep retrospective, historical PIT and formal admission gates separate.

For reusable examples, consult the retained [VNM assessment](../../docs/fundamental-data-engine/vnm-final-s1-s5-scoring/2026-11-13/VNM_FINAL_SCORECARD.md), [ACB public-information research](../../docs/fundamental-data-engine/acb-wp5-wp6-wp7/2026-11-30/ACB_WP5_WP6_WP7_CONSOLIDATED_CIO_REVIEW.md), [FPT v2 valuation](../../docs/fundamental-data-engine/fpt-valuation-forward-return/v2.0/), and [TCB BANK valuation](../../docs/fundamental-data-engine/tcb-unified-bank-valuation/2026-12-04/). Reuse the calculation and review procedures, including the MBB funded-growth, reverse-valuation, no-rerating and historical loss calibration procedures summarized above. Re-establish facts, applicability, assumptions and economics for the current issuer and cutoff.

### WP6 Risk & Governance research

Use the [RG01–RG20 amendment](../../docs/03%20SCORING/WP6_RISK_GOVERNANCE_AMENDMENT_v1.0.json) for one ticker, eligible sector and cutoff. Record exact evidence versions used by each rubric. Preserve factual audit, governance, sanctions and veto evidence separately from judgments. Review public governance and distinct residual loss channels. Record the prior rubric owner and distinguish planned controls, implementation and demonstrated effectiveness at the assessment date. Recompute thesis sensitivities using eligible retained scenarios and record shared dependencies separately from score levels. Use RV01–RV06, RB01–RB05 and at most one revision. Apply Effective Score freshness and material-event rules. Preserve formal Stage 0, Hard Veto and Risk Policy status independently from research classifications.

### WP7 Capital Allocation Quality research

Use the [CA01–CA24 research amendment](../../docs/03%20SCORING/WP7_CAPITAL_ALLOCATION_AMENDMENT_v1.0.json) for one eligible ticker and sector. Bind the source versions used for factual decisions, deployed capital, commissioning and attributable outcomes. Reconcile parent cash retention, paid distributions and buyback applicability. Separate new issuance, treasury transfers and pro-rata entitlement changes. Calculate event-aligned transfer, ESOP break-even benefits and sequential per-share effects. Prioritize detailed, unchanged PX04/PX05 and then applicable bounded routes. Bind both comparative share basis and distinct cycle-adjusted support before awarding binary maxima. Preserve any N/R and provisional origins in the complete 23-rubric display. Aggregate complete research totals only when all Effective Scores qualify, with existing formal authority kept separate.

### WP7 v1.1 bounded economic closure

Apply [CA25–CA34](../../docs/03%20SCORING/WP7_CAPITAL_ALLOCATION_AMENDMENT_v1.1.json) for one eligible ticker and sector. Group capital decisions only where deployed resources and observed economic outcomes support attribution. Consider the latest eligible parent cash assessment with a dated subsequent-event review. Keep the original date and direct N/R visible when provisional research carry applies. Distinguish unresolved scope or materiality from proven invalidation. Use event-aligned analyst valuation and benefit materiality with dated facts, economic bounds and share-entitlement reconciliation. Unknown ESOP offsets remain unknown. PX04/PX05, canonical maxima and formal gates continue to apply. Finalize the bounded review with at most one analyst revision.

### Targeted capital-allocation evidence updates

Audit retained materials first and distinguish extracted, unextracted, derivable, unused, missing and nonrequired inputs. Pin the narrow evidence inventory and its availability window. Match project identities and classify outcomes as financial, operational or execution evidence. For ESOP, verify each cohort's terms, KPI, rights, event dates, eligible raw prices and actual gross versus net proceeds. Use human-capital indicators as scoped proxies, calculate reverse benefit thresholds and challenge overlap across annual programmes. Stop after the authorized pass and preserve unaffected Effective Scores, proxy behavior and formal authority.

### Proposed CA-DIL economic discipline pilot

The [scoped research pilot](../../docs/fundamental-data-engine/fpt-capital-allocation/ca-dil-discipline-pilot-v1.0/PILOT_METHODOLOGY.json) is pending owner acceptance. Keep the approved Detailed B and PX05 precedence and canonical semantics. For an explicitly authorized pilot, compare actual share and transfer economics, incentive alignment, substantive shareholder protection and observed economic outcomes as a single economic judgment. Distinguish event denominators from opening-share screens, new issuance from treasury transfers and pro-rata entitlements, and contractual controls from enforcement. Stress recurring economic transfer and preserve gross/net, pricing and shareholder-rights limitations. Give unknown causal benefits neither quantified credit nor a zero estimate. Use earnings, cash and workforce observations only as corroboration at a compatible scope. Record adverse evidence and public-data feasibility separately. Seek affirmative support for controlled exposure or material shareholder detriment and retain N/R where either conclusion could change. Preserve exact evidence versions, dated applicability, separate candidate identity and research-only authority.

### Reasoned Economic Judgment v1.0

The analyst owns the economic conclusion, reasoned assumptions, counterevidence and confidence. Portfolio deployment, implementation and observed operating results can support mixed reinvestment under REJ. Evaluate equity compensation against enterprise scale, recurrence, design and safeguards. Keep confidence independent of points and unknown causal benefit estimates unfilled. Only CA-REINV and CA-DIL have approved REJ research band semantics. See the [approved REJ baseline](../../docs/03%20SCORING/REASONED_ECONOMIC_JUDGMENT_v1.0.md).

### Unified research workflow reference

Resolve the approved sector and rubric route from the registry. Preserve distinct economic judgments, confidence, review limitations and maximum rules. [Unified methodology and precedence](../../docs/fundamental-data-engine/vn30-research-consolidation/fa01-fa05-v1.0/VN30_UNIFIED_RESEARCH_METHODOLOGY_v1.0.md) · [Skill responsibility matrix](../../docs/fundamental-data-engine/vn30-research-consolidation/fa01-fa05-v1.0/VN30_SKILL_RESPONSIBILITY_MATRIX.json)

## M1 reasoned risk assessment

For issuer M1, use the reasoned risk method below to formulate a distinct E4 judgment on each applicable policy gate. Keep Financial Health and research residual-risk points separate from issuer survivability and formal gate adoption. [Method and validator command](../../docs/fundamental-data-engine/fpt-m1-reasoned-risk-assessment/v1.0/M1_REASONED_RISK_ASSESSMENT_v1.0.md)

## Company Assessment purpose

An approved Company Assessment examines eligible economic rubric judgments independently of the adopted M1 investment-risk state. Keep the research score and the formal score in distinct fields; an unresolved veto remains visible. [Separation contract](../../docs/fundamental-data-engine/scoring-investment-eligibility-separation/v1.0/SCORING_INVESTMENT_ELIGIBILITY_SEPARATION_v1.0.md)

## Prospective reasoned risk and distribution research

For RG-RISK and CA-DIST, keep detailed and existing Method A results ahead of the isolated reasoned fallback. Preserve the full eligible predecessor result even when the fallback suggests more points. Bind the exact prospective research scope, dated evidence, separate proposal and review, materiality and historical applicability. Unknown exposure and missing disclosures cannot establish safety, harm or discipline. Keep genuine N/R if uncertainty could reverse the band. This candidate starts with isolated BANK validation. Preserve approved issuers and historical hashes, decline automatic rescoring, and escalate material correctness findings to CIO. Formal scoring and publication retain their separate authority requirements. [Methodology precedence v1.1](../../docs/fundamental-data-engine/vn30-research-consolidation/fa01-fa05-v1.0/VN30_METHODOLOGY_PRECEDENCE_AND_CONFLICT_REGISTER_v1.1.md)

## Targeted BANK evidence acquisition

For IC-POS, RG-RISK and CA-DIST, apply the [BANK evidence checklist](../../docs/fundamental-data-engine/acb-three-rubric-evidence/2026-11-30/BANK_TARGETED_EVIDENCE_CHECKLIST.md). Reuse retained documents and comparator definitions, retrieve only eligible missing sources, and resolve extraction gaps before evaluating the economics. Keep registered and outstanding shares separate and distinguish qualified no-event evidence from incomplete coverage. Execute eligible existing routes before using the authorized reasoned research fallback or retaining N/R.

## Public Information Financial Analyst Standard

Apply [PA01–PA05](../../docs/03%20SCORING/PUBLIC_INFORMATION_FINANCIAL_ANALYST_STANDARD_v1.0.json) inside the exact isolated research scope. Use latest eligible public statements and subsequent-event review. For treasury, use the separate documented treasury transfer category with disclosure and cancellation cross-checks. Evaluate whether a remaining gap can reverse the economic band. Keep observable emerging risk separate from actual loss. Preserve detailed, existing Method A and reasoned route priority, confidence, eligible zero and versioned historical carry. Keep formal and publication authority separate.

## BANK RG-RISK freshness-only research carry

Keep the new branch inactive until exact executable registration and a separate ticker-scoped execution grant are in effect. Then use the [RG19a–h implementation and eligibility reference](../../docs/fundamental-data-engine/bank-rg-risk-freshness-amendment/2026-12-04/BANK_RG_RISK_IMPLEMENTATION_REPORT.md). Run existing direct routes first. Preserve CA-DIST and CA-DIL under their existing WP7 routes.

## Annual retention planning

Consult the [existing 23-rubric dependency map](../../docs/fundamental-data-engine/annual-baseline-continuity/2026-12-04/VN30_ANNUAL_BASELINE_CONTINUITY_REPORT.md) before commissioning a full reassessment. For a BANK RG-RISK retention-only packet, require affirmative enterprise comparability, material control implementation and scoped counterevidence. Document specific band-reversing mechanisms and preserve unresolved uncertainty. Keep the new executor inactive until separately registered and authorized.


## RG-RISK WP6 successor pilot

For the explicitly authorized isolated RG-RISK cycle, use the existing rollout Prepare for one ticker. Set `parameters.rubric` to `RG-RISK` and `parameters.validationMode` to `ISOLATED_CANDIDATE`. Prepare selects the candidate and sector mapping from the versioned research registry and binds the registry hash into the operation identity. Preserve exact source and independent review authority at execution. Existing RG-RISK route references above apply to their historical lineage during the pilot. PA and REA remain available for their separately governed rubric uses. The candidate has no prospective active selection until final CIO acceptance. Keep historical continuity downstream of direct assessment and route formal escalation through Risk Policy.

### Unified rubric resolution candidate planning

Use the existing one-ticker assessment Prepare with parameters `validationMode: UNIFIED_RESOLUTION_PLAN` and one canonical `rubric`. The returned scope binds the candidate catalog digest and grants no executable authority. Preserve native family selectors as compound operations. Resolve each prospective execution against exact method, version, source/review proof, sector and incoming-gap conditions. Keep the isolated WP6 v2.0.0 scoring candidate outside this chain.

For shared sector evidence, record sector, population, reporting period, availability, units and exact locator once, then reuse the qualified observation for compatible issuers. Make issuer-level conclusions from issuer evidence. Keep ordinary public research additive throughout assessment. See the market-price and corporate-actions contract for historical close, benchmark and effective-share qualification.

For approved current-cutoff snapshot work, follow the [Current Snapshot Scoring policy](../../docs/fundamental-data-engine/wp5-bank-v30-release/VN30_CURRENT_SNAPSHOT_SCORING.md). Preserve direct and inherited rubric provenance and retain actual evidence and acceptance timestamps.

For a Current Snapshot issuer, freeze the qualified cutoff evidence and native results and consolidate the actual independent CIO dispositions with their limitations. The rollout orchestrator uses those pins to prepare one exact issuer-level production subject under the existing enrolled verifier. Preserve the selected sector methods and record unresolved evidence separately from a genuine N/R.

When BANK preparation reports catalog pin drift, retain the source inventory and per-rubric mapping candidates. Keep affected native execution blocked pending exact prospective pins. Separate retrospective authorization, closed publication replay, genuine N/R and economic evidence qualification. The [blocker prevention audit](../../docs/maintenance/MBB_BLOCKER_PREVENTION_AUDIT.md) records verified resolution paths and unresolved dependencies.
