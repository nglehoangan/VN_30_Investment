# ACB R1 · Kết quả xử lý blocker thực thi

**R1 còn mở.** Prepare tại cutoff **30/11/2026** dừng ở membership. Probe trên dữ liệu thật của **30/10/2026** đọc đúng BANK binding và đi qua 23 mục của validator chung, trong đó 14 có assessment. Không có điểm kế nhiệm, lần ghi production hoặc chiến dịch R2. ACB Investment Actionability vẫn BLOCKED.

## R1-A · Membership

Registry hiện kiểm tra cả khoảng hiệu lực nửa mở của từng mã và coverage đã xác minh của phiên bản universe. Khoảng hiệu lực mở của ACB không thay thế điều kiện coverage. Guard, native Prepare và successor Prepare đều trả `REFERENCE_DATE_COVERAGE_UNVERIFIED_NOT_MEMBERSHIP_EXIT` cho 30/11, guard gọi 0 worker. Không sửa profile, ngày hoặc pin hiện hành.

Thông báo thành phần VN30 tháng 7 của HOSE có ACB. Bản SSIAM VN30 ngày 16/11 liệt kê ACB trong rổ hoán đổi. Đã tìm được bản công bố rổ hoán đổi 30/11 của SSIAM; tài liệu quỹ có phạm vi rổ hoán đổi. Hồ sơ đủ để bổ sung corroboration cho lần duyệt, chưa xác minh được danh mục/thay đổi thành phần VN30 chính thức của HOSE qua cutoff theo điều kiện `CERTIFIED` và `historyComplete` của registry. Cần bản thông tin VN30 chính thức hiệu lực 16/11 và các thay đổi thành phần có hiệu lực đến 30/11, hoặc nguồn HOSE tương đương bao phủ khoảng này. Sau khi đối chiếu, cơ chế sẵn có cho phép thêm version có hiệu lực và coverage được chứng minh. [Danh mục HOSE tháng 7](https://staticfile.hsx.vn/Uploads/UploadDocuments/2479382/15072026%20CBTT%20-%20Danh%20muc%20thanh%20phan%20HOSE-Index%20thang%207.2026.pdf) · [SSIAM 16/11](https://static2.vietstock.vn/vietstock/2026/11/16/20261116___fuessv30___danh_muc_chung_khoan_co_cau_ngay_16_11_2026_signed.pdf#page=1) · [Công bố SSIAM 30/11](https://cafefnew.mediacdn.vn/download/301126/fuessv30-thong-bao-ve-danh-muc-chung-khoan-co-cau-hoan-doi-ngay-30-11-2026-0.pdf?v=1796006864482)

## R1-B · Định tuyến và binding

- Thêm entry point Prepare chỉ đọc. Nó dùng lại membership, security identity và phân ngành từ control plane hiện hành, chuyển FPT sang candidate đã đóng băng và nhận diện profile BANK. Thử thật với ACB V4 xác định ACB/HOSE/BANK, security ID `658fafbe-65b3-4176-999f-d4d32e1bd838` và dataset `current-bank-dataset:012ddaa99a1d0edd6a208e969a9d2811f01b848b44bf76d745e0dc8083056e8b`. [Successor Prepare](../../../../tools/scoring/vn30_company_assessment_prepare.py)
- BANK Prepare tại 30/10 đi đến `COMPANY_BANK_PURPOSE_BINDING_REQUIRED`. Adapter hiện hành nhận mục đích CURRENT_FORMAL_VALUATION và cutoff 30/10. SQLite có một dataset ACB ở 30/10 và không có dataset ACB ngày 30/11. Candidate BANK, methodology, review, executable và publication binding cho COMPANY_ASSESSMENT_ONLY vẫn chưa gắn. Phần triển khai Prepare không cấp quyền release ACB.
- Native V4 check trên Node 22.12.0 cần `--experimental-sqlite`. Sau khi bật cờ, worker vẫn trả `GOVERNED_WORKER_RUNTIME_FAILED`. Bản sao chẩn đoán tạm của cùng worker ghi rõ `SOURCE_HASH_MISMATCH:src/domain/current-scoring/scorecard.ts`. Hash được duyệt là `07a3199acf268356218d8ea5cd3b9cdb5f8487e4c053e18f657523bb1603e8b3`, khớp commit `1ddecfb8`; HEAD hiện có `2bfa9a95660e65c8ab757352284325e720d27ec91c60fdb72af58327138ed16a`. Đây là blocker replay executable V4 trên HEAD. Bản công bố lưu trong catalog vẫn đọc được.
- Sửa hai kiểm thử FPT. Rehearsal first-release dùng bản sao cô lập và dọn các hàng của đúng Company Assessment methodology trước khi thử receipt mới. Kiểm thử registry xác nhận publication thật đang có. Không thay đổi executable hoặc policy FPT.

## R1-C · Probe bằng dữ liệu ACB thật

Probe mở SQLite readonly, gọi adapter ACB V4, chạy `CurrentBankScoringConsumer.resolve` và đối chiếu hash kết quả với `V4_ASSESSMENT.json`. Sau đó gọi calculator chuẩn trực tiếp với input nguyên bản, ngoài bước preflight có thẩm quyền. Tái hiện 14 assessment, 18 điểm và 58 trọng số; tổng đầy đủ null. Chín dòng còn lại đi qua vòng xử lý rubric với trạng thái N/R của input V4 vì không có assessment. Chúng chưa bị validator bác vì chứng cứ kinh tế tại cutoff mới. Tại 30/11, toàn bộ 23 dòng bị chặn trước validator ở membership. [Probe đúng input lưu](../../../../tests/integration/acb-r1-rubric-replay.test.ts)

| Rubric | Probe 30/10 | Prepare 30/11 |
| --- | --- | --- |
| BQ-EQ | Validator chung xử lý, có assessment V4 | Chặn trước validator |
| BQ-MOAT | Đã xử lý, input V4 không có assessment | Chặn trước validator |
| BQ-CASH | Validator chung xử lý, có assessment V4 | Chặn trước validator |
| BQ-RES | Validator chung xử lý, có assessment V4 | Chặn trước validator |
| FH-BS | Validator chung xử lý, có assessment V4 | Chặn trước validator |
| FH-LIQ | Đã xử lý, input V4 không có assessment | Chặn trước validator |
| FH-STRESS | Đã xử lý, input V4 không có assessment | Chặn trước validator |
| GQ-HIST | Validator chung xử lý, có assessment V4 | Chặn trước validator |
| GQ-FWD | Đã xử lý, input V4 không có assessment | Chặn trước validator |
| GQ-INC | Validator chung xử lý, có assessment V4 | Chặn trước validator |
| IC-IND | Validator chung xử lý, có assessment V4 | Chặn trước validator |
| IC-POS | Đã xử lý, input V4 không có assessment | Chặn trước validator |
| IC-CYCLE | Validator chung xử lý, có assessment V4 | Chặn trước validator |
| VAL-PRIMARY | Đã xử lý, input V4 không có assessment | Chặn trước validator |
| VAL-RET | Validator chung xử lý, có assessment V4 | Chặn trước validator |
| VAL-MOS | Validator chung xử lý, có assessment V4 | Chặn trước validator |
| RG-GOV | Đã xử lý, input V4 không có assessment | Chặn trước validator |
| RG-RISK | Đã xử lý, input V4 không có assessment | Chặn trước validator |
| RG-UNC | Validator chung xử lý, có assessment V4 | Chặn trước validator |
| CA-REINV | Đã xử lý, input V4 không có assessment | Chặn trước validator |
| CA-DIST | Validator chung xử lý, có assessment V4 | Chặn trước validator |
| CA-DIL | Validator chung xử lý, có assessment V4 | Chặn trước validator |
| CA-PSV | Validator chung xử lý, có assessment V4 | Chặn trước validator |

## Kiểm thử và bảo toàn

- TypeScript **93/93**, gồm probe ACB thật, current-formal-scoring và scoring, với Node 22.12.0 và cờ SQLite. Python **11/11**, gồm 7 Company Assessment/release và 4 ACB Future Evidence.
- SQLite integrity `ok`, SHA-256 `6a704557f118b49204486aa1c4296f6bbba5c4298618d8656bd510ee0b45e9e7`. Đối chiếu V4 bundle `dabb1d9939ae0f126bcb591241779acdcd07db5343a4a13386b4078c673338ed` và publication `d7bf7095aa984decbf521df18290f841dd7e502521a7192d4833767226059c88` trực tiếp trong SQLite. Bản công bố FPT đọc qua release CLI đúng 47 và hash `1aa03435093bd9764d80fcb2b2ff83da63e66c96d9458a1136668449b021c733`. Tất cả 25 tệp FPT đóng băng và các code pin của executable payload khớp. Không mở lại FPT.
- Website V4 đã được xác minh trong pass trước. R1 xác minh bằng DB và native dataset readback, chưa làm mới HTTP readback. [Receipt pass trước](ACB_VALIDATION.json)

## Quyết định CIO

Hiện chưa có exact authority payload để ký. Gỡ blocker theo thứ tự membership provenance, BANK dataset đúng cutoff và binding cho COMPANY_ASSESSMENT_ONLY. Khi các đầu vào đã đủ, payload tối thiểu phải bind ACB/HOSE/BANK, security ID và cutoff 30/11, version và hash universe, dataset/acceptance ID và hash, methodology ID/version, hash executable, hash assessment/review cùng mục đích và đích lưu. Quyền công bố phải gắn riêng với artifact đã xác minh. Không dùng lại quyền FPT hoặc quyền V4 cho successor, và không cấp quyền đầu tư.
