# Đối chiếu khả năng chuyển đổi ACB sang phương pháp nghiên cứu

**INCREMENTAL_MIGRATION_WITH_QUALIFICATION.** Đối chiếu đủ **23 tiêu chí ACB** theo tuyến **BANK**, ngày chốt **30/10/2026**. Kết quả này xác định phạm vi đề xuất để chủ sở hữu duyệt.

| Phân loại | Số tiêu chí |
|---|---:|
| A · Có thể dùng nguyên trạng | 0 |
| B · Có thể tái sử dụng sau khi xác nhận nguồn, thời điểm, phạm vi và hồ sơ review | 9 |
| C · Cần đánh giá lại có giới hạn | 6 |
| D · Chưa đủ căn cứ xác nhận tương thích, giữ N/R | 8 |

Sáu tiêu chí nhóm C gồm **FH-BS, GQ-INC, VAL-RET, VAL-MOS, CA-REINV và CA-DIL**. Năm tiêu chí đã có điểm chính thức. CA-REINV đang N/R và được đưa vào phạm vi đề xuất vì REJ cho phép đánh giá theo bằng chứng danh mục đầu tư. Kết quả đánh giá sau này vẫn có thể là N/R. Tám tiêu chí nhóm D giữ nguyên khoảng trống, kèm lý do và điều kiện mở lại. [Ma trận 23 tiêu chí](ACB_RUBRIC_COMPATIBILITY_MATRIX.json) · [Phạm vi đánh giá lại](ACB_MINIMUM_REASSESSMENT_SCOPE.json)

## Hồ sơ chính thức đã xác minh

- Bản V4 `acb-official-limited-v4-20261030-60771d30b8aa` có **14/23 tiêu chí có điểm**, **18 điểm trên trọng số đã chấm 58/100**, **9 N/R**, tổng điểm đầy đủ là `null`. Năm trong 14 tiêu chí có điểm 0. V3 vẫn được lưu riêng. Đã đối chiếu hash của scorecard, gói lưu và mục công bố V4 trực tiếp trong SQLite ở chế độ chỉ đọc. Mục công bố cục bộ khớp biên nhận. [Đọc lại V4](../../acb-scoring-readiness/2026-11-22-v4/V4_SCORE_READBACK.json) · [Biên nhận công bố](../../acb-scoring-readiness/2026-11-22-v4/V4_PUBLICATION_RESULT.json)
- V4 sử dụng phương pháp chính thức `current-scoring-acb-official-limited-v3` v1.0.0, thực thi `m64-clarification-1-ai-origin-v1` và phạm vi phê duyệt chính xác của V4. Economic cutoff, thời điểm BANK binding biết dữ liệu (19/11) và `knownAt` của hồ sơ V4 (22/11) là mốc riêng. Confidence chung LOW. Một số tiêu chí có confidence riêng trong hồ sơ V4. Hai lượt PREPARATION và CHALLENGE do CHATGPT thực hiện theo quy trình chính thức đã duyệt. WR01 yêu cầu Reviewer nghiên cứu độc lập. [Đánh giá V4](../../acb-scoring-readiness/2026-11-22-v4/V4_ASSESSMENT.json) · [Phê duyệt V4](../../acb-scoring-readiness/2026-11-22-v4/V4_SCORE_OWNER_APPROVAL.json)

## Căn cứ BANK và giới hạn sử dụng

Đã kiểm hash 20 tệp chứng cứ riêng trong hồ sơ 23 tiêu chí và hai tài liệu trong catalog BANK có 13 fact mappings. Báo cáo Q3 và tài liệu vốn trong catalog có biên nhận tải ngày 02/11. Khi dùng cho cutoff 30/10, cần chứng minh mốc sẵn có phù hợp cho từng nguồn. Ưu tiên các chuỗi đã lưu đủ điều kiện. Điểm chốt giá là **21.000 VND/cổ phiếu**, theo raw close. Số **5.804.421.957 cổ phiếu** là số cuối kỳ Q3 được chuyển tiếp đến cutoff theo rà soát tháng 10 có giới hạn. Cầu nối cổ tức bằng cổ phiếu theo tỷ lệ phải giữ riêng với phát hành ngoài tỷ lệ và ảnh hưởng làm tròn. [BANK source catalog](../../acb-scoring-readiness/2026-11-19/bank-admission/ACB_SOURCE_CATALOG.json) · [S4 ACB](../../acb-scoring-readiness/2026-11-19/bank-admission/S4_ACB.json)

Nhóm B chỉ được giữ band sau khi Reviewer xác nhận nguồn đủ điều kiện, ý nghĩa band, phạm vi BANK và phản chứng. GQ-FWD và VAL-PRIMARY có đề xuất diễn giải đang chờ phê duyệt trong hồ sơ structural audit. Các đề xuất này chưa cấp quyền chọn band. Không cần thu thập thêm tài liệu để hoàn tất đối chiếu. [Structural audit](../../structural-evaluation-gaps/2026-11-23/STRUCTURAL_EVALUATION_GAP_AUDIT.md)

Phạm vi thực hiện chỉ gồm bốn hồ sơ đối chiếu. Số lần chấm mới, sửa điểm chính thức, thu thập dữ liệu, sửa phương pháp/REJ/PX04/PX05/Risk Policy, cấp quyền và công bố mới đều bằng 0. [Kế hoạch thực hiện](ACB_MIGRATION_EXECUTION_PLAN.md)
