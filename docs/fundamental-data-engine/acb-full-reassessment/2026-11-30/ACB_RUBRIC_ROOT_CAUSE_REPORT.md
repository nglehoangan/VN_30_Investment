# ACB · Chẩn đoán nguyên nhân 23 tiêu chí

Đã đối chiếu 23 tiêu chí và đủ 100 trọng số. Prepare thực tế trả REFERENCE_DATE_COVERAGE_UNVERIFIED_NOT_MEMBERSHIP_EXIT. Candidate Company Assessment trả COMPANY_PILOT_SCOPE. Các validator từng rubric chưa chạy tại cutoff; hai lỗi chung không được cộng vào số khoảng trống kinh tế. Kho dữ liệu BANK trong SQLite chỉ có một dataset ACB với cutoff 30/10. [Ma trận nguyên nhân](ACB_RUBRIC_ROOT_CAUSE_MATRIX.json) · [Đối chiếu FPT](ACB_FPT_SOLUTION_TRANSFER_MATRIX.json)

V4 có 14/23 tiêu chí, 18 điểm trên 58 trọng số đã chấm, gồm năm điểm 0 hợp lệ. V12 có 19 kết luận nghiên cứu, gồm một band định tính VAL-RET. V12 dùng phạm vi cũ; các đề xuất của nó chưa phải Current hoặc Effective tại 30/11. Bốn ước lượng lịch sử trong hồ sơ chiến dịch là BQ-EQ 3, GQ-HIST 2, IC-IND 2 và CA-PSV 0. Cả bốn cần kiểm hiệu lực trước khi xét chuyển tiếp. [Hồ sơ chiến dịch](ACB_REASSESSMENT.json) · [V12](../../acb-scoring-readiness/2026-11-19/assessment/ACB_ASSESSMENT_REVIEW_DRAFT_V12.json)

## Chẩn đoán theo tiêu chí

### BQ-EQ · 8 điểm tối đa

V4 **3** · FY2025 nghiên cứu **3** · V12 nghiên cứu **3** · Current và Effective 30/11 chưa xác lập.

Cơ sở 3/8 dùng ROE chuẩn hóa cuối kỳ 14,84%; mức 14,72% trong thử nghiệm 9T cho chênh lệch nhỏ so với Ke 15%. Lợi nhuận và vốn trong repo; Ke là giả định, chưa có cơ sở cutoff đã review.

**ECONOMIC_JUDGMENT_REQUIRED**. Phần cần xác định tiếp là rOE chuẩn hóa trên vốn phổ thông bình quân; độ nhạy Ke và cầu nối vốn hữu hình nếu dùng ROTE.

Thiếu cầu nối vốn hoạt động/NOPAT do FTEL; FPT giữ 5 provisional theo review hiệu lực có ngày. Thay ROIC/NOPAT bằng spread ROE–Ke đúng phạm vi BANK; không lấy điểm FTEL.

**Xử lý tối thiểu.** Tái tính spread, đối chiếu average equity và kiểm sự kiện trước khi xét carry. Có thể khôi phục tối đa 8 trọng số nếu tiêu chí đủ điều kiện. Các phương án gồm A dùng bằng chứng lưu, B sửa mapping, metadata hoặc triển khai, D xét lịch sử theo điều kiện hiệu lực, F dùng giả định và độ nhạy có giải trình. Chưa cần quyết định riêng cho nghiên cứu; quyền kế nhiệm xử lý qua gate chung.

### BQ-MOAT · 6 điểm tối đa

V4 **—** · FY2025 nghiên cứu **—** · V12 nghiên cứu **3** · Current và Effective 30/11 chưa xác lập.

Số hóa, độ phủ sản phẩm và QR xuyên biên giới gợi ý khác biệt; chưa quan sát hành vi chọn lại hoặc gắn bó với cơ chế đó. Có số hóa/sản phẩm trong repo; chưa thấy chuỗi hành vi phù hợp trong bằng chứng đã review.

**ECONOMIC_JUDGMENT_REQUIRED**. Phần cần xác định tiếp là chuỗi hành vi lặp lại trên cùng phân khúc gắn với lợi thế; churn và unit cost chỉ cần nếu lập luận dựa trên chúng.

FPT dùng hợp đồng lặp lại, dự án phức tạp và bằng chứng khách hàng tiếp tục chọn để xác nhận khác biệt dù chưa đo được retention toàn danh mục. Research BQ-MOAT cho phép proxy gắn với hành vi; BANK dùng usage, CASA bền hoặc khách hàng hoạt động cùng cohort.

**Xử lý tối thiểu.** Thử mức khác biệt quan sát được theo rubric hiện hành; kiểm phản chứng chi phí huy động và đối thủ. Có thể khôi phục tối đa 6 trọng số nếu tiêu chí đủ điều kiện. Các phương án gồm A dùng bằng chứng lưu, C thử proxy được duyệt, G lấy trường tài liệu cụ thể, I giữ N/R nếu không có band bảo vệ được. Chưa cần quyết định riêng cho nghiên cứu; quyền kế nhiệm xử lý qua gate chung.

### BQ-CASH · 6 điểm tối đa

V4 **3** · FY2025 nghiên cứu **—** · V12 nghiên cứu **3** · Current và Effective 30/11 chưa xác lập.

Thực thu lãi 95,98% đã dùng ở V4; bao phủ dự phòng giảm và nợ nhóm 2 tăng là phản chứng. BCTC và phép tính V4 trong repo; chuỗi annual/interim chưa tái tính.

**DATA_TRANSFORMATION_GAP**. Phần cần xác định tiếp là cầu nối lãi thực thu/lãi dồn tích và phí định kỳ cùng kỳ, cùng phạm vi; tách khoản thu hồi nợ một lần.

FPT giữ 3 provisional khi thiếu cầu nối CFO và working capital sau FTEL. Thay CFO conversion bằng thực thu lãi, chất lượng phí và dự phòng.

**Xử lý tối thiểu.** Ghép dòng lưu chuyển tiền và thuyết minh lãi theo phạm vi; kiểm suy giảm có làm mất hiệu lực trước khi carry. Có thể khôi phục tối đa 6 trọng số nếu tiêu chí đủ điều kiện. Các phương án gồm A dùng bằng chứng lưu, B sửa mapping, metadata hoặc triển khai, D xét lịch sử theo điều kiện hiệu lực. Chưa cần quyết định riêng cho nghiên cứu; quyền kế nhiệm xử lý qua gate chung.

### BQ-RES · 5 điểm tối đa

V4 **2** · FY2025 nghiên cứu **—** · V12 nghiên cứu **2** · Current và Effective 30/11 chưa xác lập.

V4 ghi nhận tăng PPOP nhưng chi phí vốn và nợ có vấn đề gia tăng. Chuỗi FY và Q3 trong repo; chưa lập cầu nối qua chu kỳ tại cutoff.

**DATA_TRANSFORMATION_GAP**. Phần cần xác định tiếp là stress window nối funding mix, NIM và di chuyển nhóm nợ với PPOP/chi phí tín dụng chuẩn hóa.

FPT giữ 3 provisional do chưa chứng minh độ nhạy khách hàng và pricing sau FTEL. BANK đo sức chịu sốc funding và credit; FH giữ riêng khả năng thanh khoản và vốn.

**Xử lý tối thiểu.** Dùng các cửa sổ funding/credit ngược chiều để challenge V4; review hiệu lực trước khi carry. Có thể khôi phục tối đa 5 trọng số nếu tiêu chí đủ điều kiện. Các phương án gồm A dùng bằng chứng lưu, B sửa mapping, metadata hoặc triển khai, D xét lịch sử theo điều kiện hiệu lực, F dùng giả định và độ nhạy có giải trình. Chưa cần quyết định riêng cho nghiên cứu; quyền kế nhiệm xử lý qua gate chung.

### FH-BS · 6 điểm tối đa

V4 **3** · FY2025 nghiên cứu **—** · V12 nghiên cứu **3** · Current và Effective 30/11 chưa xác lập.

CAR H1 riêng 10,50% và hợp nhất 11,87%; Q3 chất lượng tài sản xấu hơn. FY và H1 disclosures trong repo; chưa có Q3 CAR được ghép trên cùng cơ sở.

**DATA_MAPPING_GAP**. Phần cần xác định tiếp là cAR/Tier 1/CET1 và RWA cùng phạm vi cho kỳ so sánh; đối chiếu nợ nhóm 2, NPL và dự phòng Q3.

FPT giữ band trực tiếp nhờ tài sản, nợ và năng lực tài chính quan sát được; giới hạn nguồn bị hạn chế. BANK dùng vốn pháp định, RWA và chất lượng tín dụng.

**Xử lý tối thiểu.** Ánh xạ vốn H1 và asset quality Q3 theo từng ngày; ghi rõ độ trễ CAR, tránh nội suy CAR Q3. Có thể khôi phục tối đa 6 trọng số nếu tiêu chí đủ điều kiện. Các phương án gồm A dùng bằng chứng lưu, B sửa mapping, metadata hoặc triển khai, G lấy trường tài liệu cụ thể. Chưa cần quyết định riêng cho nghiên cứu; quyền kế nhiệm xử lý qua gate chung.

### FH-LIQ · 4 điểm tối đa

V4 **—** · FY2025 nghiên cứu **—** · V12 nghiên cứu **—** · Current và Effective 30/11 chưa xác lập.

Tháng đầu hụt hợp đồng khoảng 183,1 nghìn tỷ; bảng H1 và thông báo hợp vốn cho phép thử độ nhạy. Bảng kỳ hạn, tài sản cầm cố và thông báo vốn có trong repo; hạn mức thực rút và hành vi trong stress chưa có.

**ECONOMIC_JUDGMENT_REQUIRED**. Phần cần xác định tiếp là method B/PX01 cần phần rút được, hiệu lực, haircut, trùng dòng và tái tục; Method A cần khoảng funding/rollover đủ ổn định band.

FPT WP2 v1.2 chọn band 2 theo Method A với rủi ro tái cấp vốn và năng lực tài chính dù thiếu chi tiết nguồn cam kết. Áp dụng thiết kế A/B cho BANK research; không áp công thức corporate cash/debt. PX01 không coi hạn mức là tiền sẵn có.

**Xử lý tối thiểu.** Thử Method A từ cấu trúc kỳ hạn và funding mix, kiểm thận trọng giá trị nguồn buộc phải loại. Có thể khôi phục tối đa 4 trọng số nếu tiêu chí đủ điều kiện. Các phương án gồm A dùng bằng chứng lưu, C thử proxy được duyệt, F dùng giả định và độ nhạy có giải trình, G lấy trường tài liệu cụ thể, I giữ N/R nếu không có band bảo vệ được. Chưa cần quyết định riêng cho nghiên cứu; quyền kế nhiệm xử lý qua gate chung.

### FH-STRESS · 5 điểm tối đa

V4 **—** · FY2025 nghiên cứu **—** · V12 nghiên cứu **—** · Current và Effective 30/11 chưa xác lập.

Phép thử H1 RWA +6% và lỗ 4.846 tỷ cho dư CAR riêng 916 tỷ dưới floor giả định; mất đệm ở mức quản trị. Reverse stress có trong repo; phản ứng nguồn vốn quan sát trong stress chưa xác lập.

**ANALYST_ASSUMPTION_REQUIRED**. Phần cần xác định tiếp là kịch bản tín dụng và funding đồng thời, chi phí thay thế vốn, haircut và RWA trên cùng cơ sở vốn.

FPT WP2 v1.2 dùng stress tính được và bằng chứng kinh tế để xác nhận band 2 theo Method A. BANK căng thẳng vốn pháp định, tín dụng, runoff và funding cost; không dùng industrial leverage.

**Xử lý tối thiểu.** Kết hợp D02/D03 trong khoảng stress cùng scope; kiểm có band nào đứng vững khi dịch floor và runoff. Có thể khôi phục tối đa 5 trọng số nếu tiêu chí đủ điều kiện. Các phương án gồm A dùng bằng chứng lưu, F dùng giả định và độ nhạy có giải trình, G lấy trường tài liệu cụ thể, I giữ N/R nếu không có band bảo vệ được. Chưa cần quyết định riêng cho nghiên cứu; quyền kế nhiệm xử lý qua gate chung.

### GQ-HIST · 5 điểm tối đa

V4 **2** · FY2025 nghiên cứu **2** · V12 nghiên cứu **2** · Current và Effective 30/11 chưa xác lập.

EPS chuẩn hóa trên cùng mẫu số 1.886/2.462/2.464/2.417 VND FY2022–25; FY2023–25 giảm. FY normalized bridge và Q3 có trong repo; chuỗi update chưa khóa.

**DATA_TRANSFORMATION_GAP**. Phần cần xác định tiếp là tử số 9T, cơ sở quỹ, dự phòng và cầu nối quyền cổ phần tương thích với chuỗi FY.

FPT dùng lịch sử và tín hiệu hiện tại tách kỳ, không chain EPS qua FTEL. BANK chuẩn hóa credit cost và quyền cổ phần; giữ CAGR FY riêng với 9T.

**Xử lý tối thiểu.** Tính chuỗi 9T so sánh cùng cơ sở, rồi review hiệu lực lịch sử 2/5. Có thể khôi phục tối đa 5 trọng số nếu tiêu chí đủ điều kiện. Các phương án gồm A dùng bằng chứng lưu, B sửa mapping, metadata hoặc triển khai, D xét lịch sử theo điều kiện hiệu lực. Chưa cần quyết định riêng cho nghiên cứu; quyền kế nhiệm xử lý qua gate chung.

### GQ-FWD · 5 điểm tối đa

V4 **—** · FY2025 nghiên cứu **—** · V12 nghiên cứu **2** · Current và Effective 30/11 chưa xác lập.

Tín dụng +11,5% và NIM Q3 3,08%; nợ nhóm 2 và bao phủ yếu hơn. Các mốc Q3 trong repo; chưa có mô hình liên kết được challenge.

**ANALYST_ASSUMPTION_REQUIRED**. Phần cần xác định tiếp là kịch bản cơ sở và bất lợi kết nối tăng dư nợ, NIM, phí, credit cost, RWA và vốn giữ lại.

FPT WP3 dùng các động lực triển khai/cầu và phản chứng về CFO, cạnh tranh và chi phí để chọn triển vọng có giới hạn. BANK dùng cầu nối lợi nhuận-vốn. Route nghiên cứu hiện hành thử được; diễn giải BANK đang chờ duyệt nếu cần dùng.

**Xử lý tối thiểu.** Lập hai kịch bản đồng nhất, thử band hiện hành trước; trình đúng diễn giải nếu cần. Có thể khôi phục tối đa 5 trọng số nếu tiêu chí đủ điều kiện. Các phương án gồm A dùng bằng chứng lưu, F dùng giả định và độ nhạy có giải trình, H xin duyệt diễn giải BANK có giới hạn, I giữ N/R nếu không có band bảo vệ được. Chỉ khi cần dùng diễn giải BANK đang chờ duyệt; quyền phát hành kế nhiệm xử lý qua gate chung.

### GQ-INC · 5 điểm tối đa

V4 **1** · FY2025 nghiên cứu **—** · V12 nghiên cứu **1** · Current và Effective 30/11 chưa xác lập.

Suất sinh lời tăng thêm đổi dấu khi đổi mốc từ FY2022 sang FY2023. Operands FY có trong repo; chưa ghép cùng chu kỳ và chưa validate PX02.

**DATA_TRANSFORMATION_GAP**. Phần cần xác định tiếp là tăng lợi nhuận đã chuẩn hóa credit cost trên mức tăng common equity/RWA cùng cửa sổ và thay đổi scope.

FPT không qualify incremental current do FTEL, giữ 2 provisional trên baseline hợp lệ. BANK dùng lợi nhuận trên vốn/RWA tăng thêm; không chuyển EBIT/invested capital.

**Xử lý tối thiểu.** Thử direct rồi PX02 hoặc BANK profile; kiểm mốc thay thế trước khi carry. Có thể khôi phục tối đa 5 trọng số nếu tiêu chí đủ điều kiện. Các phương án gồm A dùng bằng chứng lưu, B sửa mapping, metadata hoặc triển khai, C thử proxy được duyệt, D xét lịch sử theo điều kiện hiệu lực, F dùng giả định và độ nhạy có giải trình. Chưa cần quyết định riêng cho nghiên cứu; quyền kế nhiệm xử lý qua gate chung.

### IC-IND · 4 điểm tối đa

V4 **2** · FY2025 nghiên cứu **2** · V12 nghiên cứu **2** · Current và Effective 30/11 chưa xác lập.

Rào cản cấp phép và vốn hỗ trợ incumbents; cạnh tranh nguồn vốn hạn chế pricing power. Luận điểm và so sánh được lưu; chưa có cutoff review sealed.

**NO_BLOCKER**. Phần cần xác định tiếp là xác nhận thông tin ngành và sự kiện pháp lý qua cutoff; chưa xác định thiếu tài liệu kinh tế quyết định.

FPT đối chiếu rào cản, sức ép từ khách hàng/nhân lực và nguồn cạnh tranh độc lập. Cùng cấu trúc đánh giá; operands là quy định, vốn và biên BANK.

**Xử lý tối thiểu.** Tái xác nhận phạm vi ngành, điều kiện cạnh tranh và không đếm lại với BQ. Có thể khôi phục tối đa 4 trọng số nếu tiêu chí đủ điều kiện. Các phương án gồm A dùng bằng chứng lưu, D xét lịch sử theo điều kiện hiệu lực. Chưa cần quyết định riêng cho nghiên cứu; quyền kế nhiệm xử lý qua gate chung.

### IC-POS · 4 điểm tối đa

V4 **—** · FY2025 nghiên cứu **—** · V12 nghiên cứu **2** · Current và Effective 30/11 chưa xác lập.

So sánh chi phí vốn ACB/TCB/VIB cho thứ hạng mẫu; thiếu mẫu số thị phần hoặc hiệu quả kênh. Số minh họa có trong repo; bộ mẫu số chung chưa ghép.

**DATA_MAPPING_GAP**. Phần cần xác định tiếp là mẫu số xác định phân khúc, kỳ và quy mô phân phối/usage có thể so sánh, hoặc kết quả capability độc lập.

FPT dùng evidence vị thế và tiếp cận khách hàng có giới hạn; comparator CMC không tự xác định market share. Áp Direct → PX03 → capability có giới hạn; kiểm riêng từ moat.

**Xử lý tối thiểu.** Ghép một nhóm peer/segment đồng nhất; nếu PX03 không đạt, thử capability theo WP4. Có thể khôi phục tối đa 4 trọng số nếu tiêu chí đủ điều kiện. Các phương án gồm A dùng bằng chứng lưu, B sửa mapping, metadata hoặc triển khai, C thử proxy được duyệt, G lấy trường tài liệu cụ thể, I giữ N/R nếu không có band bảo vệ được. Chưa cần quyết định riêng cho nghiên cứu; quyền kế nhiệm xử lý qua gate chung.

### IC-CYCLE · 2 điểm tối đa

V4 **1** · FY2025 nghiên cứu **—** · V12 nghiên cứu **1** · Current và Effective 30/11 chưa xác lập.

PPOP tăng cùng NIM Q3 tốt hơn, nhưng nợ vấn đề và funding xấu đi. Có dữ liệu Q3 và nhận định V4; không thấy xác nhận cập nhật đủ cutoff.

**TEMPORAL_ELIGIBILITY_GAP**. Phần cần xác định tiếp là bằng chứng bất đối xứng forward của chu kỳ đã cập nhật tới cutoff; rà sự kiện funding tháng 11.

FPT đánh giá mixed cycle có phản chứng và giữ bất định về chu kỳ rộng. Cùng nguyên tắc; ACB dùng NIM, credit migration và funding.

**Xử lý tối thiểu.** Rà diễn biến sau Q3, challenge tác động quý tới; tránh carry profile chu kỳ đã cũ. Có thể khôi phục tối đa 2 trọng số nếu tiêu chí đủ điều kiện. Các phương án gồm A dùng bằng chứng lưu, B sửa mapping, metadata hoặc triển khai, F dùng giả định và độ nhạy có giải trình. Chưa cần quyết định riêng cho nghiên cứu; quyền kế nhiệm xử lý qua gate chung.

### VAL-PRIMARY · 8 điểm tối đa

V4 **—** · FY2025 nghiên cứu **—** · V12 nghiên cứu **2** · Current và Effective 30/11 chưa xác lập.

Giá tham chiếu 19.600 nằm trong dải 14.191–20.205, justified P/B trung tâm xấp xỉ 17.502. Mô hình và equity Q3 trong repo; close cutoff chỉ đối chiếu công khai trong pass trước.

**ANALYST_ASSUMPTION_REQUIRED**. Phần cần xác định tiếp là rOE bền vững và Ke có biên chứng minh; pin raw close, cổ phần, tài sản thuần; cross-check P/E/ROTE phù hợp.

FPT WP5 v2.0 đóng băng dữ liệu và challenge mô hình do analyst lập, chọn 4 sau review. BANK thay DCF công nghiệp bằng residual income/justified P/B. Diễn giải BANK về chọn representative band chưa duyệt nếu cần.

**Xử lý tối thiểu.** Hoàn tất D05 và thử dải ROE/Ke tránh chọn điểm tùy ý; trình diễn giải nếu kết luận phụ thuộc nó. Có thể khôi phục tối đa 8 trọng số nếu tiêu chí đủ điều kiện. Các phương án gồm A dùng bằng chứng lưu, B sửa mapping, metadata hoặc triển khai, F dùng giả định và độ nhạy có giải trình, H xin duyệt diễn giải BANK có giới hạn, I giữ N/R nếu không có band bảo vệ được. Chỉ khi cần dùng diễn giải BANK đang chờ duyệt; quyền phát hành kế nhiệm xử lý qua gate chung.

### VAL-RET · 8 điểm tối đa

V4 **0** · FY2025 nghiên cứu **—** · V12 nghiên cứu **Below 8%** · Current và Effective 30/11 chưa xác lập.

V4 zero dưới 8%; giá tham chiếu mới cho IRR cơ sở 4,73% và phản chứng 10,28%. IRR và operands giả định có trong repo; chưa xác minh entitlement và capital payout cutoff.

**ANALYST_ASSUMPTION_REQUIRED**. Phần cần xác định tiếp là dòng cổ tức phù hợp vốn pháp định, quyền và horizon, ROE cuối kỳ/exit, raw close và kịch bản đồng nhất.

FPT xác nhận zero dưới ngưỡng bằng shareholder-return route và challenge, không suy từ N/R. BANK dùng khả năng chia và terminal P/B; kiểm contraction và no-rerating.

**Xử lý tối thiểu.** Qualify giá và cả tập kịch bản; chỉ chọn zero nếu conclusion đứng vững. Có thể khôi phục tối đa 8 trọng số nếu tiêu chí đủ điều kiện. Các phương án gồm A dùng bằng chứng lưu, B sửa mapping, metadata hoặc triển khai, F dùng giả định và độ nhạy có giải trình, I giữ N/R nếu không có band bảo vệ được. Chưa cần quyết định riêng cho nghiên cứu; quyền kế nhiệm xử lý qua gate chung.

### VAL-MOS · 4 điểm tối đa

V4 **0** · FY2025 nghiên cứu **—** · V12 nghiên cứu **0** · Current và Effective 30/11 chưa xác lập.

V4 zero; độ nhạy dùng VND 14.191 cho MOS bảo thủ −38,1%. Có V4 valuation và bảng giá công khai đối chiếu; chưa pin cutoff/action và conservative scope.

**EVIDENCE_ADMISSION_GAP**. Phần cần xác định tiếp là giá raw chính xác tại cutoff và giá trị bảo thủ độc lập có downside capital/credit đã challenge.

FPT WP5 dùng valuation bảo thủ và impairment độc lập; giữ tách khỏi IRR. BANK thử shocks tài sản, vốn và tăng vốn pha loãng.

**Xử lý tối thiểu.** Xác nhận D05 rồi lập conservative value độc lập; nếu robust xét lại band zero. Có thể khôi phục tối đa 4 trọng số nếu tiêu chí đủ điều kiện. Các phương án gồm A dùng bằng chứng lưu, B sửa mapping, metadata hoặc triển khai, F dùng giả định và độ nhạy có giải trình. Chưa cần quyết định riêng cho nghiên cứu; quyền kế nhiệm xử lý qua gate chung.

### RG-GOV · 4 điểm tối đa

V4 **—** · FY2025 nghiên cứu **—** · V12 nghiên cứu **—** · Current và Effective 30/11 chưa xác lập.

Nghị quyết 4490 xác lập tuyến phê duyệt; minh chứng tổng quát không xác nhận thực thi kiểm soát của giao dịch ACBI. Nghị quyết và báo cáo H1 có trong repo; nội dung thực thi chưa xác định là công khai.

**GENUINE_EVIDENCE_GAP**. Phần cần xác định tiếp là bằng chứng tương đương về công bố xung đột, recusal, định giá hoặc giám sát độc lập cho giao dịch cụ thể.

FPT WP6 Method A chấm bằng chứng quản trị công khai có giới hạn và tránh khẳng định fair terms. BANK có cùng route nghiên cứu; nút thắt ACBI cụ thể vẫn có thể đổi band.

**Xử lý tối thiểu.** Thử kết luận thủ tục có giới hạn trước; giữ N/R nếu chưa phân biệt band sau challenge. Có thể khôi phục tối đa 4 trọng số nếu tiêu chí đủ điều kiện. Các phương án gồm A dùng bằng chứng lưu, G lấy trường tài liệu cụ thể, I giữ N/R nếu không có band bảo vệ được. Chưa cần quyết định riêng cho nghiên cứu; quyền kế nhiệm xử lý qua gate chung.

### RG-RISK · 4 điểm tối đa

V4 **—** · FY2025 nghiên cứu **—** · V12 nghiên cứu **—** · Current và Effective 30/11 chưa xác lập.

ACBI là kênh riêng; vốn, funding và credit đã thuộc FH. Có nhận diện trong repo; quy mô/biện pháp thực thi chưa có trong bằng chứng đã review.

**GENUINE_EVIDENCE_GAP**. Phần cần xác định tiếp là exposure gộp/ròng, điều khoản kinh tế và hiệu lực safeguard cho kênh ACBI.

FPT WP6 loại credit kiểm soát cũ và hạ current residual từ 2 xuống 1 sau challenge. Giống nguyên tắc residual; không suy exposure hoặc formal Risk Policy từ band nghiên cứu.

**Xử lý tối thiểu.** Dùng D06 xác định biên rủi ro độc lập; giữ N/R khi quy mô đủ đổi band. Có thể khôi phục tối đa 4 trọng số nếu tiêu chí đủ điều kiện. Các phương án gồm A dùng bằng chứng lưu, G lấy trường tài liệu cụ thể, I giữ N/R nếu không có band bảo vệ được. Chưa cần quyết định riêng cho nghiên cứu; quyền kế nhiệm xử lý qua gate chung.

### RG-UNC · 2 điểm tối đa

V4 **0** · FY2025 nghiên cứu **—** · V12 nghiên cứu **0** · Current và Effective 30/11 chưa xác lập.

V4 zero vì độ nhạy vốn và terminal assumption; screen hiện tại vẫn nhạy. Có tình huống V4/sensitivity hiện tại; chưa có WP5 đủ điều kiện.

**DATA_TRANSFORMATION_GAP**. Phần cần xác định tiếp là biến thiên của WP5 đã qualify và kênh bất định độc lập, với scenario có lineage.

FPT xác nhận zero qua độ phân tán giá trị và cash conversion với lineage WP5. BANK dùng phân tán ROE/Ke, credit cost và payout.

**Xử lý tối thiểu.** Reconcile một lần sau WP5; zero phải dựa trên độ phân tán có căn cứ. Có thể khôi phục tối đa 2 trọng số nếu tiêu chí đủ điều kiện. Các phương án gồm A dùng bằng chứng lưu, B sửa mapping, metadata hoặc triển khai, F dùng giả định và độ nhạy có giải trình. Chưa cần quyết định riêng cho nghiên cứu; quyền kế nhiệm xử lý qua gate chung.

### CA-REINV · 2 điểm tối đa

V4 **—** · FY2025 nghiên cứu **—** · V12 nghiên cứu **1** · Current và Effective 30/11 chưa xác lập.

ACBA có hoạt động mới FY2025 và vốn sổ sách tăng; ACBS 9T LNST giảm 13,8%. Hồ sơ follow-up nêu 1 nghiên cứu. Có số vốn, PBT ACBA và LNST ACBS trong repo; timing/kết quả phần tăng vốn chưa tách.

**ECONOMIC_JUDGMENT_REQUIRED**. Phần cần xác định tiếp là dấu nối tiền thực triển khai, hoạt động đã vận hành và kết quả quan sát cho danh mục, đúng phạm vi ACBA/ACBS.

FPT REJ chấp nhận portfolio outcome có giới hạn, giữ 1 provisional theo FY2025 khi current trực tiếp N/R. REJ nghiên cứu áp dụng theo scope; exact subsidiary IRR hoặc LNST đủ mọi đơn vị không phải điều kiện cứng của band 1.

**Xử lý tối thiểu.** Tách FY2025 và 2026; challenge liên kết vốn–triển khai–outcome trước khi xét band 1 hoặc provisional. Có thể khôi phục tối đa 2 trọng số nếu tiêu chí đủ điều kiện. Các phương án gồm A dùng bằng chứng lưu, C thử proxy được duyệt, D xét lịch sử theo điều kiện hiệu lực, E thử REJ được duyệt, G lấy trường tài liệu cụ thể, I giữ N/R nếu không có band bảo vệ được. Chưa cần quyết định riêng cho nghiên cứu; quyền kế nhiệm xử lý qua gate chung.

### CA-DIST · 1 điểm tối đa

V4 **0** · FY2025 nghiên cứu **—** · V12 nghiên cứu **0** · Current và Effective 30/11 chưa xác lập.

V4 zero theo giới hạn capital headroom. Cash distribution và khả năng chi là hai phép kiểm. Có cổ tức/VSDC và H1 vốn trong repo; bridge cash/paid kỳ mới chưa đủ.

**DATA_MAPPING_GAP**. Phần cần xác định tiếp là chi tiền công ty mẹ theo ngày hiệu lực và CAR/CET1/RWA đồng kỳ sau chi, riêng/hợp nhất.

FPT giữ 1 provisional từ H1 parent cash với dated subsequent-event review. BANK cần đệm phân phối và vốn pháp định, tách chi tiền khỏi cổ tức cổ phiếu.

**Xử lý tối thiểu.** Rà sự kiện sau H1 và ghép cash/capital scope, chỉ carry khi đủ điều kiện. Có thể khôi phục tối đa 1 trọng số nếu tiêu chí đủ điều kiện. Các phương án gồm A dùng bằng chứng lưu, B sửa mapping, metadata hoặc triển khai, D xét lịch sử theo điều kiện hiệu lực, F dùng giả định và độ nhạy có giải trình. Chưa cần quyết định riêng cho nghiên cứu; quyền kế nhiệm xử lý qua gate chung.

### CA-DIL · 1 điểm tối đa

V4 **1** · FY2025 nghiên cứu **—** · V12 nghiên cứu **1** · Current và Effective 30/11 chưa xác lập.

V4 maximum cho neutral/accretive; cổ tức pro-rata đã có cầu nối. V4 S4 có cửa sổ tháng 10; tháng 11 chưa qualify.

**TEMPORAL_ELIGIBILITY_GAP**. Phần cần xác định tiếp là inventory effective-date qua 30/11 cho issuance/rights/treasury, terms và cơ sở giá nếu có non-pro-rata.

FPT REJ dùng economics, safeguards, recurrence và scale; 1 REJ có nghĩa riêng. Ưu tiên detailed/PX05; REJ nghiên cứu không tương đương V4 maximum.

**Xử lý tối thiểu.** Rà cửa sổ tháng 11 và chỉ dựng transfer nếu có non-pro-rata, giữ riêng semantics. Có thể khôi phục tối đa 1 trọng số nếu tiêu chí đủ điều kiện. Các phương án gồm A dùng bằng chứng lưu, B sửa mapping, metadata hoặc triển khai, C thử proxy được duyệt, E thử REJ được duyệt, G lấy trường tài liệu cụ thể. Chưa cần quyết định riêng cho nghiên cứu; quyền kế nhiệm xử lý qua gate chung.

### CA-PSV · 1 điểm tối đa

V4 **0** · FY2025 nghiên cứu **0** · V12 nghiên cứu **0** · Current và Effective 30/11 chưa xác lập.

FY2023–25 EPS chuẩn hóa giảm; giá trị mô hình cộng cổ tức biến thiên −1,60% đến +1,44%. Chuỗi FY và cash bridge trong repo; không có FY2026 audited tại cutoff.

**NO_BLOCKER**. Phần cần xác định tiếp là xác minh cửa sổ quyền/tiền và subsequent-event review của historical zero; nguồn FY2026 dùng khi phát hành.

FPT giữ 1 provisional FY2025 với phân tích trên cơ sở quyền và giới hạn cập nhật. BANK đánh giá per-share value qua EPS, BVPS, ROE, phí tín dụng và phân phối.

**Xử lý tối thiểu.** Challenge mốc FY2022 và credit cycle trước khi xét giữ zero lịch sử. Có thể khôi phục tối đa 1 trọng số nếu tiêu chí đủ điều kiện. Các phương án gồm A dùng bằng chứng lưu, B sửa mapping, metadata hoặc triển khai, D xét lịch sử theo điều kiện hiệu lực. Chưa cần quyết định riêng cho nghiên cứu; quyền kế nhiệm xử lý qua gate chung.

