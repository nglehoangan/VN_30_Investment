# ACB · Hồ sơ quyết định CIO

**Dừng chiến dịch theo ngưỡng đã giao.** Tại cutoff 30/11/2026, successor có 0/23 Effective Score và 0/100 trọng số đủ điều kiện. V4 vẫn có 14/23 và 58/100 trọng số, với 18 điểm trên phần đã chấm. Chênh lệch coverage successor so với V4 là −14 rubric và −58 trọng số. Tăng thêm đã xác minh bằng 0. Hai con số chênh lệch phản ánh trạng thái thực thi, không phải thay đổi sức khỏe kinh tế ACB. [Chẩn đoán từng tiêu chí](ACB_RUBRIC_ROOT_CAUSE_REPORT.md)

| Nhóm | Rubric | V4 | FY2025 ước lượng | Kết quả chẩn đoán tại cutoff |
| --- | --- | ---: | ---: | --- |
| BQ | BQ-EQ | 3 | 3 | Cần xác minh hiệu lực lịch sử và ROE/Ke |
| BQ | BQ-MOAT | N/R | — | V12 đề xuất 3; thử proxy hành vi được phép |
| BQ | BQ-CASH | 3 | — | Ghép thực thu, accrual, phí và dự phòng |
| BQ | BQ-RES | 2 | — | Chưa chạy cầu nối funding và credit qua chu kỳ |
| FH | FH-BS | 3 | — | Ánh xạ vốn và RWA theo scope và kỳ |
| FH | FH-LIQ | N/R | — | Có Method A; chưa chạy band |
| FH | FH-STRESS | N/R | — | Có reverse stress; chưa ghép funding và vốn |
| GQ | GQ-HIST | 2 | 2 | Xác minh hiệu lực lịch sử và quyền |
| GQ | GQ-FWD | N/R | — | V12 đề xuất 2; thiếu mô hình nhất quán; diễn giải BANK đang chờ |
| GQ | GQ-INC | 1 | — | Chưa chạy chuỗi tăng thêm đồng nhất |
| IC | IC-IND | 2 | 2 | Rà tính còn hiệu lực qua ngày chốt |
| IC | IC-POS | N/R | — | V12 đề xuất 2; cần chuẩn mẫu số hoặc capability |
| IC | IC-CYCLE | 1 | — | Chưa khóa cập nhật chu kỳ sau Q3 |
| VAL | VAL-PRIMARY | N/R | — | V12 đề xuất 2; dải hiện tại cắt band |
| VAL | VAL-RET | 0 | — | Kịch bản 4,73% và 10,28% cắt ngưỡng 8% |
| VAL | VAL-MOS | 0 | — | Cần qualify giá và giá trị bảo thủ |
| RG | RG-GOV | N/R | — | Thiếu trường thực thi kiểm soát giao dịch ACBI |
| RG | RG-RISK | N/R | — | Thiếu exposure/điều khoản/safeguard riêng ACBI |
| RG | RG-UNC | 0 | — | Đợi WP5 qualify và kiểm độ phân tán |
| CA | CA-REINV | N/R | — | V12 đề xuất 1; thử liên kết triển khai và outcome theo REJ |
| CA | CA-DIST | 0 | — | Ghép cash paid và vốn pháp định |
| CA | CA-DIL | 1 | — | Cần rà hành động hiệu lực qua cutoff |
| CA | CA-PSV | 0 | 0 | Xác minh lịch sử và quyền trước carry |

Current và Effective 30/11 đều chưa được xác lập cho mỗi dòng. Năm giá trị 0 của V4 là điểm hợp lệ. Chín N/R thuộc bản V4. Số genuine N/R của successor chưa xác lập. Mọi trường và nguồn có trong [ma trận 23 dòng](ACB_RUBRIC_ROOT_CAUSE_MATRIX.json).

## Phạm vi nhỏ nhất còn lại

1. **Chuẩn bị dữ liệu đúng ngày.** Xử lý membership continuity sau 15/11, pin raw close và cửa sổ cổ phần đến 30/11, chạy read-only replay trên BANK dataset phù hợp. Native Prepare từ chối ngày ngoài coverage. Adapter ACB hiện khóa 30/10 và SQLite chỉ có một dataset ACB đúng ngày đó. Đây là hạng mục kỹ thuật chưa giải quyết. [Kết quả chạy và vị trí mã](ACB_RUBRIC_ROOT_CAUSE_MATRIX.json)
2. **Tận dụng phần đã giải ở FPT.** Thử applicability có ngày cho bốn ước lượng lịch sử, tối đa 18 trọng số. Sau đó rà 10 rubric V4 còn lại, tối đa 40 trọng số. Trong chín mục ngoài coverage V4, BQ-MOAT, FH-LIQ, FH-STRESS, IC-POS và CA-REINV có tuyến nghiên cứu áp dụng được để thử, tối đa 21 trọng số. Đó là trần đầu vào có thể xét, với bằng chứng và band phải tự đủ điều kiện. GQ-FWD và VAL-PRIMARY cộng 13 trọng số cần giả định có kiểm định, và RG-GOV/RG-RISK cộng 8 trọng số phụ thuộc giới hạn chứng cứ ACBI. [Đối chiếu FPT](ACB_FPT_SOLUTION_TRANSFER_MATRIX.json) · [Danh mục trường thiếu](ACB_MISSING_DOCUMENT_REGISTER.md)
3. **Giới hạn quyết định phương pháp.** Hai diễn giải đang chờ là GQ-FWD với cầu nối tăng trưởng tín dụng, biên lãi, credit cost và vốn/RWA có kịch bản bất lợi, và VAL-PRIMARY với dải ROE/Ke được hỗ trợ, justified P/B và thử ranh giới band. Trình hai diễn giải cụ thể nếu band phụ thuộc chúng. Các tuyến nghiên cứu Method A hiện có, proxy và REJ được xem xét theo đúng phạm vi riêng của chúng. [Đề xuất diễn giải BANK](../../structural-nr-remediation/2026-11-23/STRUCTURAL_NR_AUDIT.md#owner-decisions-for-bank-structural-nr-interpretation-v01)
4. **Giới hạn quyền.** Candidate hiện chỉ nhận FPT/13-11. Release còn ghim chính sách formal REJ FPT cùng định danh cutoff. Cần binding và reviewer cho ACB để tạo exact payload trước khi xin quyết định chấm và công bố. Hồ sơ này chưa có hash đủ điều kiện để ký. Dữ liệu ACBI chỉ cần từ owner nếu đã có trích lục điều khoản/kiểm soát nêu ở D06. [Danh mục chứng cứ](ACB_MISSING_DOCUMENT_REGISTER.md)
5. **Bảo toàn.** SQLite integrity và hash đã kiểm trực tiếp. Khớp bundle và publication V4, FPT publication và 25 file đóng băng. Website cục bộ đã xác minh V4/FPT ở pass trước. FPT CLOSED. ACB M1 Risk Policy PENDING, Investment Actionability BLOCKED, Ranking INELIGIBLE, Allocation FALSE. Các kiểm thử của pass trước và giới hạn đã ghi trong receipt. [Receipt trước](ACB_VALIDATION.json)

Không có vòng remediation tự động tiếp theo. Việc trình hồ sơ CIO là bàn giao trong workspace. Quyền phát hành kế nhiệm vẫn chờ xác lập.
