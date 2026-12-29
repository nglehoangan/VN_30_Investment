# VN30 · 30/11/2026 · kiểm tra công bố và S4

[Hàng đợi](../QUEUE_RESULTS.json) gồm 24 mã, 321 biên nhận và 326 phép tính đã lưu. [prepare.py](prepare.py) lập danh sách từ notes và manifest, chuyển dữ liệu chưa xác nhận vào financial_reporting_plan với complete=false. Các tệp TICKER.json chỉ là đầu vào tìm kiếm. Nhãn FILENAME_HINT_ONLY không thay thế danh tính. Không công bố chúng ở vị trí chỉ mục native. Chưa bao quát toàn bộ phụ lục, báo cáo trong ZIP, bản thay thế hay sự kiện trọng yếu.

## Trang công bố đã đọc

Tệp reviewed ghi đường dẫn bản PDF trùng SHA-256 gốc, mục chứng từ, ngày tải gốc, thời gian sửa tệp khi khôi phục, trang xác nhận của doanh nghiệp và biên ngày kế tiếp tại Việt Nam. Thời gian sửa tệp không phải biên nhận tải mới. Không suy diễn ngày ký hoặc giờ công bố. qualified chỉ xác nhận nội dung công bố cho nghiên cứu hồi cứu. Dùng d2ConservativeBoundary để tính biên, chưa chạy chấp thuận D2 hay AS_KNOWN. Ngày là năm 2026, dấu — là chưa xác minh trong đợt này.

| Mã | FY25 | Q1 | Q2 | H1 soát xét |
|---|---|---|---|---|
| [BID](BID.reviewed.json) |30/03|—|30/07|18/08|
| [MCH](MCH.reviewed.json) |02/03|24/04|27/07|07/08|
| [MSN](MSN.reviewed.json) |13/03|24/04|27/07|07/08|
| [GAS](GAS.reviewed.json) |04/03|—|—|—|
| [VJC](VJC.reviewed.json) |30/03|—|—|28/08|
| [SAB](SAB.reviewed.json) |26/03|—|—|28/08|
| [HPG](HPG.reviewed.json) |—|—|—|28/08|
| [VHM](VHM.reviewed.json) |—|—|—|29/08|

Các mã còn lại chưa có xác nhận trang công bố trong phạm vi kiểm tra. Cần liên kết báo cáo Q3, các phiên bản còn thiếu, thời điểm biết từng dữ liệu và các biến động trọng yếu đến ngày chốt. Chưa có chỉ mục hoàn chỉnh được chấp nhận. Không dùng kế hoạch một sự kiện để chứng nhận chuỗi đầy đủ.

## Thí điểm

[Phép tính](growth.mjs) GQ-HIST dùng pairedGrowth và scoreGrowth, báo cáo API 2022–2025. [BID](BID.growth.json) tăng trưởng lợi nhuận 18,21%/năm, EPS 6,49%. Chi phí dự phòng trên lợi nhuận trước dự phòng giảm từ 39,76% xuống 37,84%. [MCH](MCH.growth.json) tăng trưởng lợi nhuận 6,93%/năm trong khi EPS giảm 9,96%/năm. Biên gộp giảm từ 46,62% xuống 45,51%. Cả hai chưa đủ bằng chứng chuẩn hóa phạm vi, mẫu số và dữ liệu tại T1. Dữ liệu API cần chứng từ thời điểm riêng hoặc đối chiếu từng giá trị với báo cáo đúng kỳ. Không dùng hash của PDF để xác nhận dữ liệu API. Chưa có điểm, chưa chấm 22 tiêu chí khác, chưa xét kế thừa, chưa có review độc lập.

## VCB

[Đối chiếu S4](../VCB_S4_REPLAY.json) và [ràng buộc SQLite tạm](../VCB_S4_ISOLATED.json). Giá 49.700 VND và 8.355.675.094 cổ phiếu chỉ dùng cho phép thử cách ly. Cần chứng từ đầy đủ về hoàn tất phát hành, quyền, cổ phiếu quỹ, mua lại và hủy trong 01/10–30/11 trước khi chuyển tiếp tự động. Giữ giới hạn SG-01, WR01, xác thực host, kiểm tra thu hồi và các cổng phát hành. Không có đề nghị duyệt mới.
