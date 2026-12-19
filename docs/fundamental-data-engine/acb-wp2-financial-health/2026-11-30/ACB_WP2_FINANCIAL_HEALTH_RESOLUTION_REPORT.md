# ACB WP2 · Financial Health tại 30/11/2026

**7/15 điểm nghiên cứu, 3/3 CONFIRMED_CURRENT, 0 PROVISIONAL và 0 genuine N/R.** Tổng WP2 đủ coverage trong phạm vi nghiên cứu. Hai điểm Method A đánh giá hồ sơ rủi ro theo v1.2, với semantics riêng so với Method B. Tổng chấm chính thức vẫn null. [Input](ACB_WP2_FINANCIAL_HEALTH_INPUT.json) · [Kết quả validator](ACB_WP2_FINANCIAL_HEALTH_RESULT.json)

| Rubric | V4 | FY2025 | Direct 30/11 | Latest valid | Effective | Route | Confidence hiện tại |
| --- | ---: | ---: | ---: | ---: | ---: | --- | ---: |
| FH-BS | 3/6 | 3/6 | 3/6 | 3/6 | 3/6 | BANK direct v1.0 | 7/10 |
| FH-LIQ | N/R | 2/4 | 2/4 | 2/4 | 2/4 | A_ANALYST_RISK v1.2 | 6/10 |
| FH-STRESS | N/R | 2/5 | 2/5 | 2/5 | 2/5 | A_ANALYST_RISK v1.2 | 6/10 |

Dùng membership đã lưu cho đúng một mã, M3/M4 nguồn đã xác nhận và JSON thuyết minh trước. Mốc thông tin FY2025 dùng 19/10/2026 theo ngày thu giữ bảo thủ của cả hai tài liệu gốc. Latest financial observation là Q3/2026, với vốn pháp định H1/2026 và ngày đọc lại 01/12. Cửa sổ thông tin giữ cutoff 30/11. Các báo cáo FY trước là bối cảnh chu kỳ; các phép tính FY2025 dùng đúng mẫu số FY2025. [Sổ chứng cứ](ACB_WP2_FINANCIAL_HEALTH_EVIDENCE_REGISTER.json)

## FH-BS · Adequate

CAR tính từ vốn pháp định và tổng RWA FY2025 khoảng **12,46% hợp nhất và 11,05% riêng lẻ**. H1/2026 tương ứng **11,87% và 10,50%**. CET1 và Tier 1 là hai dòng có số bằng nhau trong bảng đã đọc; H1 tương ứng khoảng **11,53% và 10,10%** theo phạm vi. Ước tính CAR gần 12% trong họp IR Q3 giữ riêng. Tại Q3, nợ nhóm 3–5 trên dư nợ gộp tăng từ 0,97% lên 1,19%, nhóm 2 tăng từ 2.493 lên 7.094 tỷ đồng; bao phủ theo chuỗi lưu giữ giảm từ 114,29% xuống 90,94%. Chi phí vốn proxy tăng từ 3,83% lên 5,16%. Dư địa vốn quan sát được hỗ trợ điểm thấp của Adequate, còn áp lực chất lượng tài sản và funding hạn chế điểm cao hơn. [ACB IR 9T](https://acb.com.vn/acbwebsite/files/ACB%20AM%20RECAP%20-%209%20M%2026%20%28%20VN%20%29.pdf)

## FH-LIQ · Material refinancing risk with financial capacity

Method B thất bại ở cả hai kỳ với `LIQUIDITY`, `MATCHED_TIMING_UNRESOLVED` và `COVENANT_DISPOSITION_UNRESOLVED`. PX01 cần nguồn thực dùng được, khớp thời điểm, disposition điều khoản và loại trùng. Có bảng nghĩa vụ và tài sản đến hạn, nhưng thiếu phần nguồn tăng thêm sau haircut, điều kiện rút, value date và dòng đã nằm trong bảng kỳ hạn. Hạn mức hợp vốn USD 500 triệu và tài sản H1 ngoài danh sách cầm cố nhận **0 credit bổ sung**. Tiền gửi tăng là số dư quan sát. Rate retention là giả định.

Method A chấp nhận **2/4**. Tài sản theo lịch đáo hạn, hoạt động tạo thu nhập và nền tiền gửi hỗ trợ năng lực tài chính. Thiếu hụt hợp đồng tháng đầu FY2025 **219.113 tỷ**, Q3 **183.105 tỷ** trước hành vi tái tục; nguồn ngoài tiền gửi khách hàng và mức giá vốn cho thấy rủi ro tái cấp vốn. Bằng chứng hỗ trợ band 2 thay vì một hồ sơ thanh khoản lành mạnh hoặc tình trạng căng thẳng đã xác nhận. [BCTC Q3, bảng kỳ hạn](https://acb.com.vn/acbwebsite/files/ACB%20BCTC%20HOP%20NHAT%20Q3-2026_ban%20tra%20cuu.pdf#page=34) · [Công bố 9T](https://acb.com.vn/ve-chung-toi/kqkd-acb-9-thang-2026-tin-dung-tang-115-fitchratings-nang-xep-hang-tin-nhiem-len-bb-trien-vong-on-dinh)

## FH-STRESS · Material stress vulnerability

Method B thất bại ở cả hai kỳ với `FUNDING_RESPONSE` và `CAPITAL_CONCLUSION_UNRESOLVED`. Không đủ dữ liệu nguồn bù trong stress và vốn/RWA sau phản ứng theo cùng mốc, phạm vi. Method A chấp nhận **2/5** vì sức chịu đựng còn đáng kể ở hợp nhất nhưng ở kịch bản nghiêm trọng, bộ đệm riêng lẻ có thể xuống dưới ngưỡng tham chiếu. Tổn thất và thanh khoản được mô phỏng riêng.

| Kịch bản | Giữ tiền gửi / tái tục wholesale | Lỗ tín dụng / giảm cấu phần thu nhập | Premium năm / RWA tăng |
| --- | --- | --- | --- |
| Vừa | 85% / 50% | 0,3% / 5% | 2% / 3% |
| Nghiêm trọng | 60% / 25% | 0,6% / 10% | 4% / 6% |
| Độ nhạy đuôi | 50% / 0% | 1% / 15% | 5% / 9% |

Áp tỷ lệ lên bucket tháng đầu. Kịch bản nghiêm trọng dùng 60% giữ tiền gửi từ dải sensitivity đã lưu và 25% wholesale để thử suy giảm đồng thời. Cú sốc tín dụng Q3 0,6% khoảng **4.594 tỷ**, gần hai lần mức tăng nợ nhóm 3–5 quan sát **2.423 tỷ**. Premium 4 điểm phần trăm là đầu bất lợi của dải đã rà. Đây là calibration cho sensitivity, chưa ước tính xác suất. Thu nhập bị stress theo PPOP xấp xỉ FY2025 và NII 9T2026, hai cơ sở riêng. Không annualize NII hay đưa lợi nhuận chưa xác nhận vào vốn. Premium chỉ tính trên gap dương theo 30/365 khi giả định tìm được vốn, không cấp khoản vốn đó. Toàn bộ cú sốc hợp nhất áp vào vốn riêng như một overlay bảo thủ, nên số riêng lẻ là độ nhạy tập trung tổn thất chứ không phải dự báo pháp nhân. Ngưỡng CAR 9,25% và 10,25% là tham chiếu mô hình. Không cộng gap thanh khoản vào lỗ vốn.

| Kỳ / kịch bản | Gap tháng đầu sau tái tục | Cú sốc vốn | Dư CAR 9,25% riêng | Dư CAR 9,25% hợp nhất |
| --- | ---: | ---: | ---: | ---: |
| FY2025 vừa | −92.967 | 3.204 | 8.071 | 19.165 |
| FY2025 nghiêm trọng | +10.844 | 6.444 | 2.770 | 13.808 |
| FY2025 đuôi | +69.887 | 10.586 | −3.433 | 7.549 |
| Q3/H1 vừa | −80.005 | 3.445 | 4.609 | 16.330 |
| Q3/H1 nghiêm trọng | +12.076 | 6.930 | −1.168 | 10.498 |
| Q3/H1 đuôi | +70.321 | 11.391 | −7.921 | 3.691 |

Đơn vị tỷ đồng, số dương ở cột gap là thiếu. Đối với FY2025, giấy tờ có giá vẫn nằm trong nghĩa vụ tổng; phần tái tục của giấy tờ nhận zero credit do chưa đủ chắc chắn về cột OCR. Có kết quả Tier 1/CET1 và ngưỡng 10,25% trong JSON. Capital date của ba kịch bản Q3/H1 là **30/06/2026**; số dư thanh khoản và dư nợ là Q3.

## Kiểm thử, trigger và thẩm quyền

Direct và incremental engines đã chạy trên cả ba rubric, cả hai kỳ; kết quả replay bằng nhau. Method A chỉ được đánh giá sau B và giữ trần 3/4, 4/5. Nhóm test FH research, dual route, analyst risk và incremental **50/50 đạt**. Confidence FY2025 lần lượt 7/10, 6/10 và 6/10. Hash ACB BQ-MOAT đã duyệt, catalog V4, FPT publication, frozen files và code pins đã kiểm; SQLite integrity đạt.

Điều kiện đánh giá lại gồm báo cáo vốn của ACB với CAR, CET1, Tier 1, tổng RWA cùng ngày và phạm vi; bảng kỳ hạn có phần tài sản rảnh sau haircut và trùng lặp; công bố giải ngân hoặc thanh toán trái phiếu với số tiền và value date xác định. Nếu các trường hỗ trợ Method B trở nên đủ điều kiện, B được ưu tiên. Chưa cần quyết định phương pháp BANK mới để dùng kết quả nghiên cứu.

Hồ sơ trình CIO. Formal liquidity adequacy và stress survivability đều NOT_ASSESSED, formal score chờ BANK dataset và Company Assessment binding đúng cutoff, M1 PENDING và Investment Actionability BLOCKED. ACB BQ-MOAT và FPT giữ CLOSED, ACB V4 vẫn là bản công bố. Phạm vi chạy chỉ gồm WP2.
