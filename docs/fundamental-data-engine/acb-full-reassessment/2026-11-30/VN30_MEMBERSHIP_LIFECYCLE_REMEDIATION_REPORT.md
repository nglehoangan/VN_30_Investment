# VN30 · Kết quả triển khai vòng đời membership

**ACB membership tại 30/11/2026 đã xác minh.** Inventory trả 30/30 eligible từ cùng version `vn30-20260803-lifecycle-20261130`. ACB là HOSE, BANK, security ID `658fafbe-65b3-4176-999f-d4d32e1bd838`. Thành viên có hiệu lực từ 03/08/2026, chưa có ngày kết thúc đã xác minh. Profile bổ sung review coverage 16–30/11 trên cùng khoảng thành viên, giữ nguyên version lịch sử 03/08–15/11.

## Bằng chứng và sự kiện

- Đối chiếu bảng chính 30 mã VN30 trang 1 của tệp HOSE kỳ tháng 10 với bảng tháng 7. Hai tập mã trùng nhau. Ngày chốt dữ liệu 30/09, công bố 02/11, hiệu lực 16/11. Thông báo hoàn tất HOSE 2514460 chỉ thay đổi khối lượng tính chỉ số của các mã được nêu và xác nhận các thông tin khác giữ nguyên. [Bảng chính HOSE](https://staticfile.hsx.vn/Uploads/UploadDocuments/2510691/II.2.%2020261102%20QUY%20MO%20VNAllshare%20ky%2010.2026.pdf) · [Thông báo 16/11](https://api.hsx.vn/n/api/v1/1/news/2514460)
- Tái sử dụng lịch thông báo HOSE đã giữ đến 15/11. Thu 2/2 trang, 1.707 bản ghi riêng biệt từ 16–30/11, đối chiếu số lượng với paging. Các mục theo dõi gồm cập nhật tham số, chỉ số khác và báo cáo nhìn lại. Không xác định sự kiện thay đổi VN30 có hiệu lực tới 30/11 trong kênh được rà. Capture và verification thực hiện 01/12, được ghi riêng với ngày hiệu lực. [Hồ sơ và pin nguồn](../../vn30-membership-lifecycle/2026-12-01/OFFICIAL_EVENT_REVIEW.json)
- Quyết định 736 §4.1 và 739 §2.4 tách lịch review, công bố và hiệu lực. Xét bán niên kỳ 1/7. Kỳ 4/10 có cập nhật tham số và điều kiện loại mã có free float chưa làm tròn dưới 10% đồng thời vốn hóa free-float dưới 2.000 tỷ. Xử lý ngoại lệ theo effective date. Ngày 15/02/2027 chỉ là dự kiến từ quy tắc lịch, chưa có xác nhận chính thức cho kỳ tiếp theo. [Quyết định HOSE đăng qua VNX](https://www.vnx.vn/vi/thong-tin-tu-sgdck/VNX_QLHD/10005642)

## Triển khai

Một registry hiện hữu, một event register trong đó. Selector `--universe-version effective` của rollout inventory/Prepare, native scoring Prepare và Company Assessment Prepare xác định version đã qualify theo ngày. Mỗi job pin version cụ thể. Các bước replay giữ nguyên pin. Lookup đọc dữ liệu cục bộ, dùng chung cho mọi mã và có phạm vi membership-only. Event trọng yếu đang pending chặn selector từ ngày hiệu lực. EffectiveTo thật được thực thi bởi validator hiện hữu. Phạm vi vượt qua bằng chứng chung vẫn được phân biệt với ngày ra rổ. [VN30 Master](../../../02%20DATABASE/VN30_MASTER.md)

Chạy thử 30/30 mã tại hai cutoff 16/11 và 30/11, dùng cùng pin. Kiểm thử dùng sự kiện loại giả lập cho boundary test, từ chối kỳ tương lai chưa qualify, và xác nhận đúng pin lịch sử của FPT. Native ACB Prepare tại 30/11 qua membership/BANK identity và tới dataset/candidate gates. Không chạy chấm điểm cho 29 mã khác.
