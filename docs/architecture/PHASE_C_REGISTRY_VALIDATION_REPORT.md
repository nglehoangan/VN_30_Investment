# Phase C · Kiểm tra registry ngày 16/12/2026

Branch `agent-architecture-migration` tại `9e147aaa57ecfa111012b498d0a44c4fca505260` trước thay đổi. [Registry v2](../../config/vn30-agent-registry.json) phân biệt 12 function và 6 wrapper ngoại tuyến. Mỗi dòng ACTIVE_RUNTIME chỉ cho dispatch HANDOFF_ONLY qua [Handoff.run](../../skills/vn30-rollout-orchestrator/scripts/handoff.py) và `control.Rollout`. Callback do host tin cậy cung cấp. Không có adapter live nào được bật.

## Mapping đã kiểm chứng

| Function | Agent | Skill | Input → output | Gate do dịch vụ gốc kiểm tra |
|---|---|---|---|---|
| intake | vn30-intake-agent | vn30-rollout-orchestrator | ∅ → REQUEST | MEMBERSHIP |
| data_readiness | vn30-data-readiness-agent | vn30-market-price-corporate-actions | REQUEST → MARKET_REVIEW | SOURCE_ADMISSION |
| evidence | vn30-evidence-agent | vn30-evidence-coverage-closure | REQUEST → EVIDENCE_REVIEW | EVIDENCE_REVIEW |
| company_assessment | vn30-assessment-agent | equity-s1-s5-assessment | EVIDENCE_REVIEW → ASSESSMENT_REVIEW | INDEPENDENT_REVIEW |
| incremental_scoring | vn30-scoring-agent | vn30-incremental-scoring | ASSESSMENT_REVIEW + MARKET_REVIEW → DELTA_REVIEW | EXACT_SCORING_AUTHORITY |
| publication | vn30-publication-agent | vn30-scoring-publication-hygiene | DELTA_REVIEW → PUBLICATION_CHECK | SEPARATE_PUBLICATION_AUTHORITY |

data_readiness mới bao phủ S4. Tên market tiếp tục dùng chung execution ID. Sáu bản ghi giữ nguyên hợp đồng truyền dữ liệu v1 khi tính khóa sau khi kiểm tra đầy đủ metadata v2. Từng giao dịch cần một ticker, security, universe, sector và cutoff hợp lệ. Chỉ nhận input đã có receipt COMPLETED. Dùng lại checkpoint cuối đã kiểm chứng và retry idempotent. Handler có thể trả blocker và nextAction. Nội dung artifact là tham chiếu kèm hash. Việc xác minh nguồn và phê duyệt kinh tế vẫn ở các dịch vụ có thẩm quyền.

| Function PLANNED | Agent dự kiến | Hiện trạng |
|---|---|---|
| formal_scoring | vn30-scoring-agent | IMPLEMENTATION_PENDING |
| ranking | vn30-ranking-agent | IMPLEMENTATION_PENDING |
| decision | vn30-decision-agent | IMPLEMENTATION_PENDING |
| portfolio_review | vn30-portfolio-agent | IMPLEMENTATION_PENDING |
| dca_review | vn30-portfolio-agent | IMPLEMENTATION_PENDING |
| post_trade_reconciliation | vn30-portfolio-agent | IMPLEMENTATION_PENDING |

Các function trên chưa có cặp skill/harness cho giao diện agent. Registry để null và từ chối trước khi tạo queue. Việc tồn tại engine ở src/application/scoring, src/domain/ranking, src/application/decision hoặc src/domain/workflow không tự tạo adapter. Agent scoring chỉ nhận incremental_scoring trong phạm vi chuyển giao.

## Đối chiếu matrix

[Matrix FA01–FA05](../fundamental-data-engine/vn30-research-consolidation/fa01-fa05-v1.0/VN30_SKILL_RESPONSIBILITY_MATRIX.json) có bảy skill. Validator so sánh trực tiếp cả bảy trách nhiệm theo tên, path, input, output, upstream, downstream, authority, stop và errorHandling. Các chênh lệch về phạm vi và luồng được giữ rõ như sau.

- Hai skill trong matrix chưa có dispatch là vn30-external-research-evidence và vn30-structural-nr-remediation. Chúng chỉ có bản ghi tham chiếu. Không tự động thu thập hay xử lý N/R.
- vn30-market-price-corporate-actions thuộc S4 ngoài matrix. Đây là ngoại lệ duy nhất cho wrapper thị trường, chỉ tạo MARKET_REVIEW.
- Matrix mô tả orchestrator nhận incremental và chuyển sang hygiene. Intake của host khởi tạo REQUEST. Mọi callback đều đi qua Rollout. DELTA_REVIEW là input kiểm tra hygiene, chưa phải kết quả đã duyệt. Không suy diễn quyền xuất bản từ cạnh này.
- Evidence nhận REQUEST thay vì gọi tự động external research. Matrix mô tả quan hệ hai chiều evidence và external theo phạm vi được phép. Đường dẫn evidence → assessment được giữ. Assessment trả kết quả qua Rollout và làm input cho incremental. Incremental nhận thêm MARKET_REVIEW. Không dùng graph artifact để thay thế thứ tự phương pháp.
- Không có sai khác nội dung authority, stop hoặc errorHandling trong bảy bản ghi. Host chỉ kiểm tra hợp đồng, chuyển blocker và dừng theo kết quả adapter. Chưa xác minh thực thi các điều kiện nghiệp vụ trên dữ liệu thật. Không có căn cứ mở thêm quyền hoặc thay đổi methodology.

## Quyền và replay

ACTIVE_RUNTIME dùng cho điều phối, RESEARCH_ONLY cho bốn wrapper nghiên cứu, PUBLICATION_ONLY chỉ kiểm tra hygiene. TEST_ONLY và ARCHIVED không có dispatch. HISTORICAL_REPLAY dành riêng cho worker TCB `tools/scoring/vn30_score_worker.mjs` ở hash `09d1e5376a2e70850686aaa3f567d4aac557610e02c1e218f10505d338de8886`, KEEP_ACTIVE_REPLAY, dispatch false. Không dùng làm worker prospective. Không có quyền score, rank, allocate, publish hay trade. Hoàn tất nghiên cứu không cấp phép công bố. Công bố không tạo actionability. Điểm không cấp quyền giao dịch.

Đã đọc ba cấu hình agents/openai.yaml hiện có của rollout, equity và market. Giữ nguyên chúng. Registry nội bộ dùng callback nên không cần đăng ký thêm giao diện OpenAI. Không tạo config cho agent dự kiến.

## BOUNDARY_CHECK_MISSING_NONBLOCKING

Maintenance C-01 · `scripts/check-boundaries.mjs` thiếu tại HEAD và working tree. Không tìm thấy implementation thay thế hoặc workflow CI được theo dõi gọi trực tiếp script. Không thể kết luận về CI ngoài repo. Package vẫn gọi từ lint và test:boundaries. tests/architecture/boundaries.test.mjs import trực tiếp. Ba đường kiểm tra này bị ảnh hưởng. Runtime handoff và validator độc lập với script.

Commit `912673229af9b8ade624dc7c828377716c30d959` xóa root scripts theo yêu cầu Owner. Git giữ blob `fe900d4387fbab493d41ea36858f04615a379650` tại cha `2351de92abdad75d930de7e3e81efac70639b091`. Lệnh `git show 91267322^:scripts/check-boundaries.mjs | shasum -a 256` trả `59af31e46b7107006a106e2cb1a07f41504d283de9ee61be6f596493aa9317f3`. Có thể lấy lại đúng byte. Phân loại theo ảnh hưởng runtime hiện tại. Không phục hồi, thay thế hay sửa expectation trong Phase C. Bước bảo trì riêng là đối chiếu bản gốc với cấu trúc hiện tại và xác định đường dẫn được phép trước khi cập nhật package và test.

## Kết quả kiểm thử

**PHASE_C_REGISTRY_PASS** trong phạm vi registry và chuyển giao ngoại tuyến.

- Baseline trước sửa đạt 40/40 kiểm thử Python. Với Python 3.14.6, `python3 -B skills/vn30-rollout-orchestrator/scripts/handoff.py --validate-registry` xác nhận sáu wrapper và sáu function bị chặn. [Validator](../../skills/vn30-rollout-orchestrator/scripts/agent_registry.py) được gọi cả trước khi dispatch.
- `python3 -B -m unittest tests.unit.test_agent_registry tests.unit.test_agent_handoff tests.unit.test_single_ticker_rollout` đạt 48/48. Tám [kiểm thử mới](../../tests/unit/test_agent_registry.py) bao phủ schema, matrix, quyền, replay, planned dispatch, tính tương thích khóa cũ, alias và script bị thiếu. Bộ Phase B kiểm tra lại envelope, cô lập ticker, retry, checkpoint và tính bất biến.
- Node 22.23.2 chạy Vitest tests/unit/agent-handoff.test.ts đạt 2/2. TypeScript strict và ESLint phạm vi Phase B đạt. Không thấy regression trong phạm vi kiểm thử. Chưa xác nhận toàn bộ lint, build hoặc test của repository.
- SHA-256 data/vn30.sqlite trước và sau cùng là `f21dc38e9db7424ec39db51bb463de3d11cc60cd64fe4729321fbde323c40883`. Không chạy scoring, benchmark, cleanup, publish hoặc push. Không thay đổi scoring math, approval, receipt hay artifact lịch sử.

Không còn blocker cho Phase C. Bước tiếp theo khi mở Phase D là nối từng callback với dịch vụ gốc, bắt đầu từ điều kiện nguồn S4 và evidence, kiểm tra lại điều kiện dừng trên fixture cô lập. Giữ sáu function PLANNED bị chặn cho tới khi có adapter và kiểm thử riêng.
