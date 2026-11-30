# Đối chiếu chuyển đổi nghiên cứu TCB

**INCREMENTAL_MIGRATION_WITH_QUALIFICATION.** Đối chiếu đủ 23 tiêu chí của TCB/HOSE, tuyến BANK, ngày chốt 30/10/2026.

| Phân loại | Số tiêu chí |
|---|---:|
| A · Tái sử dụng nguyên trạng | 0 |
| B · Tái sử dụng sau khi xác nhận điều kiện | 5 |
| C · Cần đánh giá lại | 16 |
| D · Chưa đủ căn cứ tương thích, giữ N/R | 2 |

Nhóm B gồm BQ-EQ, GQ-HIST, IC-IND, RG-GOV và CA-PSV. Mỗi dòng chỉ được giữ band nếu dữ liệu đủ điều kiện tự nó hỗ trợ kết luận và Reviewer xác nhận. Nhóm C gồm 15 tiêu chí đã có điểm và CA-DIL đang N/R. Các nhóm chịu tác động gồm kinh tế ngân hàng, chất lượng vốn và thanh khoản, mô hình định giá và hai tiêu chí phân bổ vốn áp dụng phạm vi REJ. FH-STRESS và CA-DIST vẫn thuộc nhóm D. Việc xem xét CA-DIL có thể tiếp tục kết luận N/R. [Ma trận 23 tiêu chí](TCB_RUBRIC_COMPATIBILITY_MATRIX.json) · [Phạm vi đánh giá lại](TCB_MINIMUM_REASSESSMENT_SCOPE.json)

## Kết quả gốc đã xác minh

Bản `TCB-CONSOLIDATED-20261030-CANDIDATE`, execution `exec-0b19b7fa3d5a2c4db8eb53f6`, là kết quả **OFFICIAL_LIMITED** được phê duyệt và chạy cô lập. Bản này có **47 điểm trên 93 điểm trọng số đã chấm**, **20/23 tiêu chí có điểm**, **hai điểm 0** (VAL-MOS và RG-UNC) và **ba N/R** (FH-STRESS, CA-DIST, CA-DIL). Tổng điểm đầy đủ là null. Confidence chung LOW. Hash của tệp, card chuẩn hóa, bộ dữ liệu, phương pháp và review khớp hồ sơ chạy/công bố dự kiến. Kiểm tra SQLite chỉ đọc xác nhận không có bản điểm TCB hoặc mục công bố TCB trong catalog hiện tại. [Kết quả nguồn](../../tcb-scoring-readiness/2026-11-22/exec-c636021bde64b53de84eb66e/TCB_FINAL_SCORE_ARTIFACT.json) · [Biên nhận chạy](../../tcb-scoring-readiness/2026-11-22/exec-c636021bde64b53de84eb66e/TCB_SCORE_EXECUTION_RESULT.json)

Hồ sơ dùng `current-scoring-tcb-limited-v1` v1.0.0, thực thi `m64-clarification-1-ai-origin-v1`. As-of là 30/10 và known-at là `2026-11-22T14:20:53.054Z`. Hai lượt PREPARATION và CHALLENGE chính thức ghi CHATGPT. Đây là lineage của lần chạy được phê duyệt. Chuyển sang nghiên cứu cần Reviewer độc lập và quyền riêng. Hồ sơ công bố còn vướng khác biệt runtime pin với ACB và cơ chế materialization giữ đúng envelope. Quyền công bố thuộc quy trình riêng. [Quyền chạy đã duyệt](../../tcb-scoring-readiness/2026-11-22/exec-c636021bde64b53de84eb66e/TCB_SCORE_EXECUTION_OWNER_APPROVAL.json) · [Hồ sơ công bố đang chặn](../../tcb-scoring-readiness/2026-11-22/exec-c636021bde64b53de84eb66e/TCB_FINAL_SCORING_AUTHORIZATION_REPORT.md)

## Căn cứ giữ lại và lý do mở lại

- Hai tài liệu H1 hợp nhất trong catalog BANK (BCTC và vốn) có biên nhận 19/10, đối chiếu hash đạt. Catalog có 8 fact mappings. Chuỗi FY, tài liệu vận hành, bảng kỳ hạn và mô hình P/B/cổ tức là căn cứ tái sử dụng sau khi kiểm tra từng mốc sẵn có, mẫu số và phạm vi. Không áp một ngày nhận chung cho mọi số liệu Q3. [BANK source catalog](../../tcb-scoring-readiness/2026-11-22/exec-c636021bde64b53de84eb66e/TCB_BANK_SOURCE_CATALOG.json)
- Giá chốt **21.600 VND/cổ phiếu** và **10.629.355.539 cổ phiếu** thuộc hồ sơ định giá đã lưu. Đợt thưởng **3.543.115.125 cổ phiếu** hiệu lực 30/10, có hồ sơ công bố 10/11 và thu nhận 22/11. Đây là ba mốc riêng. Nếu WR01 cần dùng mẫu số sau quyền tại 30/10, phải có dữ liệu đã lưu đủ điều kiện chứng minh cùng cơ sở giá, số cổ phiếu và quyền nhận. Không suy mốc sẵn có từ ngày hiệu lực. Chuỗi ESOP tiếp tục được đánh giá theo điều khoản và tác động trên từng cổ phiếu. [Xác nhận thay đổi cổ phiếu](../../tcb-scoring-readiness/2026-11-22/exec-c636021bde64b53de84eb66e/TCB_VERIFIED_SHARE_CHANGE.json) · [Đối chiếu định giá](../../tcb-scoring-readiness/2026-11-22/exec-c636021bde64b53de84eb66e/TCB_VALUATION_CUTOFF_RECONCILIATION.json)
- CA-REINV ưu tiên detailed và PX04 trước REJ. CA-DIL ưu tiên detailed và PX05 trước REJ. Dữ liệu triển khai và đối chiếu kỳ vọng đủ để mở rà soát hai dòng, chưa cấp band mới. Giá trị chuyển giao trong kịch bản lợi ích bằng 0 chỉ là độ nhạy. Tỷ lệ nghỉ việc toàn ngân hàng chưa xác lập lợi ích ESOP. [Hồ sơ ESOP](../../tcb-scoring-readiness/2026-11-22/exec-c636021bde64b53de84eb66e/TCB_CA_DIL_ESOP_ECONOMIC_SENSITIVITY.json)

Phạm vi này có 0 lần chấm mới, thay đổi điểm, thu thập bằng chứng, sửa phương pháp/REJ/PX04/PX05/Risk Policy, thay đổi quyền chính thức hoặc công bố. [Kế hoạch chuyển đổi](TCB_MIGRATION_EXECUTION_PLAN.md)
