# VN30 Token Efficiency & Execution Optimization v1.0

Ngày 29/12/2026 · macOS Codex · System Maintenance · công cụ đọc cục bộ, chưa kích hoạt thay đổi rollout

## Kết quả đo

[Benchmark](benchmark.json) chạy trên cùng byte đầu vào. Ba mã để kiểm thử hiển thị, không khởi động vòng chấm điểm. Token được đếm bằng tiktoken 0.14.0, o200k_base, trên chuỗi UTF-8 trả về. Số token chưa cache thực tế sau triển khai, chi phí và quota thuê bao chưa xác định.

| Đầu vào | Đọc đầy đủ | Gói analyst | Nội dung giữ nguyên |
|---|---:|---:|---|
| VCB | 31.318 | 2.011 | 42/100, 23 dòng provisional, 100%, CA-DIL và CA-PSV còn MATERIAL_REVIEW_PENDING |
| MBB | 2.685 | 826 | Replay 41 điểm, 23 cặp hash khớp, điểm 0 được giữ |
| HPG | 4.900 | 1.028 | Các trạng thái OPEN và phép so sánh năm. Không có điểm được duyệt |
| Tổng | 38.903 | 3.865 | Ít hơn 90,1% token nội dung |
| Báo cáo blocker riêng | 1.258 | 450 | 97 cặp mã và thao tác, 6 nhóm theo thao tác và nguyên nhân |

Ba lần đọc gộp bằng cat trả 147.896 byte trong 10,723 ms, năm lần đọc riêng mất 13,004 ms. Ba tiến trình Python với kiểm tra đầu vào và lưu gói trả 12.820 byte trong 159,519 ms. Ba lần đọc lại trả 717 byte, 327 token trong 155,906 ms. Các số đo CLI là một lượt cục bộ, không gồm thời gian mô hình. Cột medianMs riêng trong benchmark đo 9 lượt dựng nội dung trong bộ nhớ. Đọc trực tiếp nhanh hơn. Lợi ích chủ yếu là lượng dữ liệu gửi vào mô hình. Không coi số tiến trình là số lần gọi công cụ của mô hình.

[Ngân sách giai đoạn](stage-budgets.json) đo 24 tổ hợp mã, vai trò và giai đoạn. Giới hạn cứng theo byte gồm 2.048 cho resume, 4.096 cho annual và incremental, 8.192 cho review. Không có gói tràn trong mẫu này. Mức trần token an toàn với o200k_base là số byte tương ứng, không phải dự đoán token của mô hình. Nếu vượt giới hạn, trả con trỏ tới biên nhận thay vì cắt giữa bằng chứng.

## Kiểm kê và telemetry

[Inventory TSV](inventory.tsv) dùng agent_stack_inventory.files() và bản đồ tham chiếu có sẵn. 12.592 đường dẫn tại thời điểm chụp, gồm 11 SKILL.md trong kho, 19 dưới ~/.agents và 49 dưới ~/.codex. .agents/skills trong kho là liên kết tới skills. 2 AGENTS.md, 47 mục định nghĩa agent, 3 cấu hình provider, 23 mục điều phối, 188 CLI/script, 1.263 mục mã native, 36 mục schema theo tên, 1.429 tài liệu tham chiếu và 9.522 artifact khác. Phân loại đường dẫn loại trừ lẫn nhau. [Danh mục công cụ phiên](tool-index.json) ghi 238 tên và độ dài mô tả, không bao gồm schema ẩn của nhà cung cấp.

Cột activity kế thừa ảnh chụp tĩnh cũ, gồm 11 entry, 533 static import và 12.048 mục chưa kết luận. Có 1.459 tham chiếu lịch sử và 774 đường dẫn trùng định danh, gồm một SKILL.md trùng. Không có cơ sở để tự xóa mục chưa quan sát. git là object ID trong index, sha256 là hash byte khi đọc. Bỏ qua tệp bí mật, DB, symlink, dependency và tệp sinh ngoài phạm vi. Danh sách không phải kiểm kê hệ thống hoặc chứng nhận phiên bản đang chạy. Không lưu nội dung cấu hình cá nhân.

[Codex](codex.json) chốt 14:11:28 UTC. 31 phiên cùng cwd, gồm 28 phiên con. 2.336 cập nhật, bỏ qua 18 tổng lặp. Dùng mức tăng của bộ đếm tích lũy từng phiên, loại trùng sự kiện và call ID. Không cộng last_token_usage hoặc cộng reasoning lần nữa vào output.

| Chỉ số | Đã đo |
|---|---:|
| Input | 289.404.925 |
| Cached input | 282.423.692 |
| Input trừ cached | 6.981.233 |
| Output | 719.923 |
| Reasoning được báo cáo | 47.997 |
| Lời gọi công cụ ngoài cùng | 2.112 |
| spawn_agent / followup_task | 16 / 8 |
| Kết quả có nội dung ghi nhận | 2.111 |
| Byte đầu ra lưu trong log | 31.169.018 |
| 48 kết quả lớn hơn 16 KiB | 25.434.608 byte, 81,6% |

Có 2.671 lượt tham chiếu tệp lặp trong lệnh có dấu hiệu đọc, 113 tham chiếu SKILL.md, 101 lặp và 464 lượt nhắc lại đích kiểm thử. Đây là tín hiệu từ văn bản lệnh, có cả mã kiểm thử và chuỗi lồng nhau. Không suy ra số lần OS đọc thành công hoặc số bài test đã chạy. Không thấy lệnh validation trùng toàn văn trong cùng phiên theo bộ lọc. vn30_goal.py xuất hiện 172 lần, runtime.py 101, annual_reassessment.py 85. Không trộn mức sử dụng với chi phí thuê bao.

Gắn nhãn thăm dò theo CLI gần nhất nhận diện VCB/close 781.102 input và VCB/report 138.204. Còn 288.485.619 input chưa gắn được. Nhãn không chứng minh phân bổ chi phí. Thiếu liên kết usage ID với operationKey, mã, stage và rubric hoàn tất. Không chia tổng token cho 23. Bộ đếm Copilot SDK cần events.jsonl có session.usage_record và usageId. Không tìm thấy stream này trong vùng truy cập, hai chatSessions của VS Code chỉ thể hiện giới hạn, session-store.db không có cwd khớp. Không gán số 0. Đã chạy kiểm thử tiện ích Copilot hiện hữu. Để có số thực, dùng python3 -B -m tools.maintenance.copilot_session_telemetry PATH --session-id ID --output OUTPUT trên stream đúng phiên. Chỉ lưu tổng đã khử trùng lặp.

## Thay đổi và giới hạn

[Hướng dẫn](../../../skills/vn30-rollout-orchestrator/references/retained-context.md) mô tả CLI, phân tách analyst/reviewer và tải dần. [Patch](orchestrator.patch) qua git apply --check, chưa áp dụng vào SKILL.md. Dùng python3 -B -m tools.maintenance.retained_context từ gốc kho. Công cụ dùng guard một mã, đọc lại hash, lưu bất biến theo stage, vai trò, rubric, scope và phụ thuộc. Đường dẫn HPG đại diện nhóm hồ sơ 24 mã tại cutoff cố định. Đọc lại vẫn kiểm tra dữ liệu gốc. Chưa tối ưu tải DB hoặc PDF trực tiếp. Tiếp tục dùng trường JSON, hash PDF và tính toán đã lưu của dịch vụ hiện có. Chưa thay đổi worker, trình thu thập hoặc cơ chế cấp quyền.

[Nhóm blocker](shared-blockers.json) chỉ dành cho báo cáo, tự đổi định danh nếu thay đổi queue. [Fixture đã lưu](prior-fixtures.json) tái sử dụng PHASE_E_BENCHMARK. Không thay đổi thì giữ 23/23, giá thay đổi thì tính lại 4, cổ phiếu thay đổi thì tính lại 7. Đó là fixture cũ. Đợt này kiểm tra cache bất biến, thay đổi một trường nguồn cách ly, thay đổi một pin bổ sung và thay đổi blocker. Chỉ xác nhận đầu ra đã lưu. Không khẳng định đã tính lại toàn bộ mô hình hoặc thực hiện review độc lập mới.

19 kiểm thử qua gồm 7 test_efficiency, 11 test_fr_execution_enforcement, 1 test_copilot_session_telemetry. SQLite quick_check chỉ đọc trả ok. Hash DB f21dc38e9db7424ec39db51bb463de3d11cc60cd64fe4729321fbde323c40883. Quy tắc /data/ vẫn tồn tại. data/vn30.sqlite đã được Git theo dõi từ trước, nên quy tắc ignore không bảo vệ riêng tệp này khỏi git add -u. Không thay đổi tracking hoặc dữ liệu.

Chưa có căn cứ phê duyệt rollout live. Cần review và release theo quy trình hiện hữu trước khi áp dụng patch thay đổi routing. Các bước xác minh quyền, tình trạng thu hồi, hạn dùng, phê duyệt công bố và review độc lập vẫn bắt buộc. UTO tiếp tục hoãn. Không có đề nghị Owner phải ký trong phiên này.
