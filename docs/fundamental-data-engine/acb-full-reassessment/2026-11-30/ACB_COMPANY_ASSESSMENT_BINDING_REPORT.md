# ACB · Company Assessment binding 30/11/2026

**Membership, định danh và BANK dispatch đã qua.** Native Prepare xác nhận version kế nhiệm và trả `NO_ADMITTED_CURRENT_DATASET_AT_CUTOFF` cùng các pin candidate/review còn thiếu. Company Assessment Prepare đi đến BINDING và trả thêm `COMPANY_BANK_PURPOSE_BINDING_REQUIRED`. SQLite đã có đúng dataset BANK 30/10 và bản kê rà delta giữ 14 fact đúng hash. Bản kê không có hiệu lực làm successor dataset.

Native V4 executable được duyệt với hash của `scorecard.ts` tại commit `1ddecfb8`, khác HEAD sau thay đổi FPT. R1 probe dùng input gốc và BANK consumer chỉ đọc với calculator hiện tại. Đó là đối chiếu 14 điểm có đánh giá theo bản V4, không thay thế preflight được duyệt hay cấp phép chuyển thời điểm. Giữ nguyên hashes lịch sử. [Điều tra R1](ACB_R1_STRUCTURAL_RESOLUTION_REPORT.md)

Owner đã cấp phạm vi thực hiện chiến dịch chấm ACB. Validator yêu cầu thêm artifact binding được tạo từ các đầu vào thật, gồm dataset và market/share eligibility ở cutoff mới, phương pháp BANK dùng cho COMPANY_ASSESSMENT_ONLY, exact assessment/review và executable scope. Chưa có exact hash hợp lệ để ký. Mọi tuyên bố production materialization hay publication phụ thuộc artifact được đọc lại và quyền công bố riêng. FPT vẫn CLOSED, ACB V4 vẫn là bản công bố hiện hành.
