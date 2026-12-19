# ACB · Kết quả 23 rubric tại cutoff 30/11/2026

**Scoring kế nhiệm chưa thực thi.** Membership và BANK dispatch đạt. Prepare bị chặn bởi dataset và Company Assessment binding. Không có Effective Score đủ điều kiện, genuine N/R chưa xác lập, tổng Company Assessment null. ACB V4 vẫn là bản công bố với 14/23 rubric, 18 điểm và 58 trọng số.

## Kết quả tính được với dữ liệu tháng 11

Giá gốc đã kiểm theo raw API là 19,600 VND. Kết hợp vốn hợp nhất Q3 và mẫu số cổ phần chuyển tiếp ứng viên cho BVPS 17,919.64 VND và P/B 1.0938×. Tỷ lệ thô dư nợ gộp/tiền gửi khách hàng là 128.39%; phép chia này không phải LDR pháp định. Dự phòng cho vay 8,153.076 tỷ VND khớp tổng dự phòng chung và cụ thể, loại dự phòng margin. CAR và CET1 giữ nguyên theo kỳ H1, lần lượt 11.8% và 11.5%. Đây là kiểm chứng operands và độ nhạy, chưa có band mới. [Bản kê ứng viên](ACB_SUCCESSOR_DATASET_MANIFEST.json)

Giá mới xác nhận input của phép thử định giá trong hồ sơ chẩn đoán. Dải IRR cơ sở/phản chứng 4,73%–10,28% vẫn cắt ngưỡng 8%; giá mới cũng nằm giữa hai đầu dải giá trị 14.191–20.205 VND. Điều đó chưa phân giải VAL-PRIMARY hay VAL-RET. Các điểm zero của V4 có trạng thái hợp lệ ở bản V4.

## Đối chiếu từng rubric

Ở 30/11 tất cả validator cấp rubric đều chưa được gọi vì blocker chung. Cột V4 cho biết kết quả được tái hiện khi chạy probe read-only 23 dòng với input 30/10. N/R ở V4 nghĩa là dòng đó thiếu assessment trong input lưu. Những dependency dưới đây giữ chi tiết từ hồ sơ CIO, gắn tài liệu và giải pháp FPT trong ma trận. Mục nào cần xác minh ý nghĩa band vẫn giữ độc lập với lý do kỹ thuật. [Chẩn đoán](ACB_RUBRIC_ROOT_CAUSE_MATRIX.json) · [Giải pháp FPT theo rubric](ACB_FPT_SOLUTION_TRANSFER_MATRIX.json) · [Trường tài liệu thiếu](ACB_MISSING_DOCUMENT_REGISTER.md)

| Rubric | V4 | FY2025 nghiên cứu | Current / Effective 30/11 | Điều kiện kinh tế cần kiểm |
| --- | ---: | ---: | --- | --- |
| BQ-EQ | 3 | 3 | Chưa chạy | ROE chuẩn hóa trên vốn phổ thông bình quân; độ nhạy Ke và cầu nối vốn hữu hình nếu dùng ROTE. |
| BQ-MOAT | N/R | — | Chưa chạy | Chuỗi hành vi lặp lại trên cùng phân khúc gắn với lợi thế; churn và unit cost chỉ cần nếu lập luận dựa trên chúng. |
| BQ-CASH | 3 | — | Chưa chạy | Cầu nối lãi thực thu/lãi dồn tích và phí định kỳ cùng kỳ, cùng phạm vi; tách khoản thu hồi nợ một lần. |
| BQ-RES | 2 | — | Chưa chạy | Stress window nối funding mix, NIM và di chuyển nhóm nợ với PPOP/chi phí tín dụng chuẩn hóa. |
| FH-BS | 3 | — | Chưa chạy | CAR/Tier 1/CET1 và RWA cùng phạm vi cho kỳ so sánh; đối chiếu nợ nhóm 2, NPL và dự phòng Q3. |
| FH-LIQ | N/R | — | Chưa chạy | Method B/PX01 cần phần rút được, hiệu lực, haircut, trùng dòng và tái tục; Method A cần khoảng funding/rollover đủ ổn định band. |
| FH-STRESS | N/R | — | Chưa chạy | Kịch bản tín dụng và funding đồng thời, chi phí thay thế vốn, haircut và RWA trên cùng cơ sở vốn. |
| GQ-HIST | 2 | 2 | Chưa chạy | Tử số 9T, cơ sở quỹ, dự phòng và cầu nối quyền cổ phần tương thích với chuỗi FY. |
| GQ-FWD | N/R | — | Chưa chạy | Kịch bản cơ sở và bất lợi kết nối tăng dư nợ, NIM, phí, credit cost, RWA và vốn giữ lại. |
| GQ-INC | 1 | — | Chưa chạy | Tăng lợi nhuận đã chuẩn hóa credit cost trên mức tăng common equity/RWA cùng cửa sổ và thay đổi scope. |
| IC-IND | 2 | 2 | Chưa chạy | Xác nhận thông tin ngành và sự kiện pháp lý qua cutoff; chưa xác định thiếu tài liệu kinh tế quyết định. |
| IC-POS | N/R | — | Chưa chạy | Mẫu số xác định phân khúc, kỳ và quy mô phân phối/usage có thể so sánh, hoặc kết quả capability độc lập. |
| IC-CYCLE | 1 | — | Chưa chạy | Bằng chứng bất đối xứng forward của chu kỳ đã cập nhật tới cutoff; rà sự kiện funding tháng 11. |
| VAL-PRIMARY | N/R | — | Chưa chạy | ROE bền vững và Ke có biên chứng minh; pin raw close, cổ phần, tài sản thuần; cross-check P/E/ROTE phù hợp. |
| VAL-RET | 0 | — | Chưa chạy | Dòng cổ tức phù hợp vốn pháp định, quyền và horizon, ROE cuối kỳ/exit, raw close và kịch bản đồng nhất. |
| VAL-MOS | 0 | — | Chưa chạy | Giá raw chính xác tại cutoff và giá trị bảo thủ độc lập có downside capital/credit đã challenge. |
| RG-GOV | N/R | — | Chưa chạy | Bằng chứng tương đương về công bố xung đột, recusal, định giá hoặc giám sát độc lập cho giao dịch cụ thể. |
| RG-RISK | N/R | — | Chưa chạy | Exposure gộp/ròng, điều khoản kinh tế và hiệu lực safeguard cho kênh ACBI. |
| RG-UNC | 0 | — | Chưa chạy | Biến thiên của WP5 đã qualify và kênh bất định độc lập, với scenario có lineage. |
| CA-REINV | N/R | — | Chưa chạy | Dấu nối tiền thực triển khai, hoạt động đã vận hành và kết quả quan sát cho danh mục, đúng phạm vi ACBA/ACBS. |
| CA-DIST | 0 | — | Chưa chạy | Chi tiền công ty mẹ theo ngày hiệu lực và CAR/CET1/RWA đồng kỳ sau chi, riêng/hợp nhất. |
| CA-DIL | 1 | — | Chưa chạy | Inventory effective-date qua 30/11 cho issuance/rights/treasury, terms và cơ sở giá nếu có non-pro-rata. |
| CA-PSV | 0 | 0 | Chưa chạy | Xác minh cửa sổ quyền/tiền và subsequent-event review của historical zero; nguồn FY2026 dùng khi phát hành. |

## Bảo toàn và quyền

Giữ Investment Actionability BLOCKED, xếp hạng INELIGIBLE, allocation FALSE. Không sửa điểm issuer nào trong SQLite. Bản công bố FPT và tất cả file đóng băng được đối chiếu hash. Không có payload hợp lệ để xin chữ ký cho bản kế nhiệm, do data bridge và scoring binding chưa tạo được. Dừng tại đây theo quy tắc một chiến dịch. [Kết quả binding](ACB_COMPANY_ASSESSMENT_BINDING_REPORT.md)

## Kiểm thử thực tế

Python 32/32 qua các nhóm lifecycle, single-ticker rollout, Company Assessment/release và ACB Future Evidence. TypeScript 93/93 qua probe ACB V4 trên SQLite thật, current-formal-scoring và scoring. Probe xác minh BANK consumer trả đúng dataset 30/10 và từ chối dùng nguyên reference đó tại 30/11 với BANK_DATASET_IDENTITY. SQLite integrity trả ok. SHA-256 live DB giữ nguyên. Khớp catalog publication ACB V4 và FPT, 25 file lifecycle đóng băng và toàn bộ code pin trong executable payload FPT.
