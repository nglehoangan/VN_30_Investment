---
name: read-pdf-json-first
description: Đọc PDF của đúng một mã VN30 mỗi execution bằng retained JSON trước; chỉ trích/tải phần thiếu. Inventory/readiness toàn universe là read-only qua orchestrator.
---

# Đọc PDF theo quy trình JSON trước

## Single-ticker execution — owner amendment

Bắt buộc đúng **một `ticker`** cho mỗi lần gọi; từ chối ALL, wildcard, danh sách, nhiều mã ghép chuỗi hoặc lặp tham số ticker. Chọn `universeVersion` đã pin và `referenceDate` liên quan; kiểm tra membership/security identity trước xử lý bằng [contract dùng chung](../vn30-rollout-orchestrator/references/single-ticker-contract.md).

```sh
python3 -B skills/vn30-rollout-orchestrator/scripts/runtime.py prepare \
  --skill read-pdf-json-first --ticker VNM --reference-date 2026-10-30 \
  --purpose RETROSPECTIVE_RESEARCH --universe-version vn30-20260803-reviewed-20261115
```

Lệnh này chỉ tạo context, không chạy worker. Dùng ticker/context đã kiểm tra khi thực hiện các bước dưới đây; worker/script cũ không phải lối bỏ qua guard. Output/evidence/checkpoint/blocker phải gắn executionId và đúng ticker. Không tái dùng authority, assessment, deployment hoặc publication permission của mã khác. Chỉ kiểm kê/readiness toàn universe mới được read-only nhiều mã; xử lý nhiều mã phải qua [orchestrator tuần tự](../vn30-rollout-orchestrator/SKILL.md), concurrency=1. Không tự cấp approval hoặc kích hoạt production.


Đường dẫn dưới đây tính từ gốc repo. Đọc `AGENTS.md` và `docs/fundamental-data-engine/REBUILT_DATA_WORKFLOW.md` khi dùng skill. Đây là skill của dự án, được gọi qua AGENTS.md hoặc trực tiếp bằng đường dẫn này.

## 1. Tìm và dùng dữ liệu đã có

- Xác định tài liệu, ticker, loại báo cáo, kỳ, phạm vi hợp nhất/riêng lẻ và phiên bản được yêu cầu. Dùng `rg --files` rồi kiểm tra nội dung và manifest; không chỉ khớp tên file.
- Tìm trong `data/manual-extracted-pdf/<TICKER>.json`, `data/manual-extracted-pdf/notes/<TICKER>.json`, `data/manual-extracted-pdf/supplements/` và `data/combine/<TICKER>.json`. Combined có cả reference API: phân biệt PDF và CafeF.
- Kiểm tra document/source identity, kỳ, scope, revision và coverage của nội dung cần đọc. Đối chiếu hash đã lưu nếu PDF nguồn còn trên đĩa.
- Khi JSON phù hợp đã đủ: đọc JSON, không tải lại hoặc OCR lại. Bảng dùng `reports → periods → variants → groups → rows`; thuyết minh/nội dung trang dùng notes. Trích dẫn JSON và PDF/page khi có.
- JSON còn hợp lệ vẫn có thể dùng khi PDF lịch sử đã xóa; nêu giới hạn kiểm tra nguồn, không tự tải lại chỉ vì thiếu file nguồn. Chỉ đọc/trích xuất thêm khi JSON thiếu nội dung, lỗi, khác phiên bản hoặc yêu cầu cần kiểm tra hình ảnh. Không dùng kỳ/scope khác thay thế.

## 2. Chỉ bổ sung phần thiếu

- Nếu thiếu JSON phù hợp, tìm PDF có sẵn trong `data/manual-download/<TICKER>/`, inventory `data/manual-download/manifest.json`, hoặc đường dẫn người dùng cung cấp. Có đúng PDF thì trích xuất tại chỗ; không tạo bản tải trùng.
- Chỉ tải khi thiếu PDF cần thiết. Báo cáo tài chính VN30 chỉ được khám phá/tải qua `finance.vietstock.vn` và `static2.vietstock.vn`; kiểm tra từng redirect trước request kế tiếp. Đọc `docs/fundamental-data-engine/VIETSTOCK_ONLY_SOURCE_POLICY.md` và cấu hình nguồn hiện hành. Không fallback issuer/exchange. File người dùng cung cấp không cần tải.
- Lưu PDF theo layout hiện tại và cập nhật inventory theo schema hiện hữu: URL/tham số, receipt time, HTTP status, SHA-256, path. Giữ lỗi tải rõ ràng, không coi là dữ liệu 0. Không chạy reset hoặc tải lại toàn corpus/API để đọc một PDF.

## 3. Lưu đúng quy trình hiện tại

- Output chính: `data/manual-extracted-pdf/<TICKER>.json`, notes tương ứng; supplementary variants theo cấu trúc hiện hữu khi phù hợp. Chỉ cập nhật combined khi tác vụ cần. Không ghi đè variant khác hoặc chọn latest-wins.
- Giữ decimal strings theo đơn vị gốc; phân biệt 0, dash, null, missing và OCR mơ hồ. Không đoán EPS scaling, kỳ, scope hoặc ngày chưa biết.
- Giữ nhãn/mã/thứ tự và lineage. Evidence trỏ PDF path, `#page=N`, normalized cell/caption boxes; hash chỉ là metadata. Không tạo pointer tới OCR readers đã xóa.
- PDF numeric đọc được, kể cả 0, ưu tiên. Chỉ dùng CafeF đã có làm reference gắn nhãn khi thiếu số PDF phù hợp; tuân thủ source-priority v2 và giữ xung đột rõ ràng. Không map concept theo số tiền bằng nhau.
- Kết quả tự động là presentation candidate chưa review; không tự admission/scoring, sửa sealed evidence hay database kế toán.
- Báo ngắn gọn đã tái sử dụng JSON hay tải/trích xuất mới, đường dẫn kết quả, nguồn/trang và nội dung còn thiếu. Khi chỉ tạo/chỉnh skill, không khởi động tải hay extraction.

## Capital allocation evidence · research only

Use the shared capital_inputs.py stage in skills/vn30-rollout-orchestrator/scripts once per eligible rollout. Reuse its RESULT.json. Do not re-fetch during individual rubric review.

Read each capability receipt even when the inventory completes. Keep conflicting revisions, unknown units, incomplete calendars, category-only treasury results and listing versus outstanding differences visible. Retained OCR and sensitivity replay cannot qualify an economic band or admission. Verify original pages and hashes.

For a missing label or unreadable cell after the JSON check, use reconcile.extract_page(root, ticker, source, expected, page_number) only with the prepared single-ticker envelope and the exact registered SHA-256. The page number starts at one. Use PyMuPDF and macOS clang with Apple Vision for scans. Preserve the returned words, normalized boxes, engine pins, context and review state in an exclusive separate file. Never replace a retained page or automatically assign a score. A page candidate for this worker uses data/manual-extracted-pdf/TICKER-REVISION-maintenance-DATE.json with context and review fields.
