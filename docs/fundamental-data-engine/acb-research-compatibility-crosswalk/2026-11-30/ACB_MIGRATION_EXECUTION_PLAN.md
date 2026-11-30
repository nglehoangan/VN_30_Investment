# Kế hoạch chuyển đổi nghiên cứu ACB

Đề xuất `incremental-research-assessment` cho ACB, BANK, 30/10/2026, `vn30-unified-research-methodology-v1.0`, universe `vn30-20260803-reviewed-20261115`. Universe này xác minh đến 15/11/2026. Quyền đề xuất chỉ cho dữ liệu đã lưu và đầu ra nghiên cứu cô lập. [Phạm vi xin phê duyệt](ACB_MINIMUM_REASSESSMENT_SCOPE.json)

## Điều kiện chạy

WR01 có tuyến BANK cho full và incremental. Bộ kiểm tra incremental hiện yêu cầu predecessor nghiên cứu đã chấp nhận, cùng phương pháp và **cutoff sớm hơn**. V4 là hồ sơ chính thức cùng cutoff. Do đó, cần một cơ chế tiếp nhận riêng cho đúng ACB V4, cùng cutoff, đóng dấu hash của scorecard và crosswalk đã duyệt. Giữ nguyên bộ kiểm tra incremental hiện hành. Đầu vào chuyển đổi cần phân biệt 9 dòng có thể giữ sau qualification, 6 dòng yêu cầu Analyst/Reviewer đánh giá lại và 8 dòng N/R cần disposition riêng. Từng N/R khi đưa vào kết quả nghiên cứu cần lý do và review phù hợp. Scope mở rộng cần quyết định riêng nếu qualification làm thay đổi luận điểm trọng yếu.

Sau khi chủ sở hữu chấp nhận crosswalk, gắn cơ chế tiếp nhận vào lần chuyển đổi thực tế cho ACB, sau đó đóng băng bộ dữ liệu BANK và đăng ký grant đúng ticker, cutoff, mode, scope và hai vai trò. Dùng lại các bước WR01 cho Analyst, Reviewer độc lập, Effective Score và readback. Mỗi bước giữ riêng nguồn, ngày đánh giá, provenance và confidence. N/R giữ null. Điểm lịch sử chỉ có thể trở thành Effective Score khi áp dụng đúng điều kiện và có review. [WR01 readiness](../../vn30-research-consolidation/wr01-v1.0/VN30_ECONOMIC_WORKER_REGISTRATION_AND_EXECUTION_READINESS.md)

## Lệnh kiểm tra đã chạy

```sh
acb_wr01() {
  python3 -B tools/scoring/vn30_research_readiness.py \
    --ticker ACB --cutoff 2026-10-30 \
    --universe-version vn30-20260803-reviewed-20261115 \
    --methodology-version vn30-unified-research-methodology-v1.0 "$@"
}
acb_wr01 --mode prepare-only
acb_wr01 --mode plan-only
acb_wr01 --mode dry-run
acb_wr01 --mode readback --worker-registry
python3 -B -m unittest discover -s tests/unit -p 'test_vn30_research*.py'
```

Prepare, plan và dry-run xác nhận đúng BANK, không chạy worker kinh tế. Các fixture WR01 kiểm tra BANK full, quy trình nộp Analyst/Reviewer, kiểm tra Effective Score và readback cô lập. Fixture incremental hiện hành dùng RETAIL cùng phương pháp. Chuyển đổi từ ACB V4 cùng cutoff chưa có đường chạy.

Giao diện nộp hiện hành của WR01, dùng sau khi hoàn tất cơ chế tiếp nhận và có grant đã duyệt:

```sh
store="$(mktemp -d)/acb-research"
grant='REPLACE_WITH_REGISTERED_OWNER_GRANT_SHA256'
acb_migration() {
  acb_wr01 --mode incremental-research-assessment \
    --authorization "$grant" --store "$store" "$@"
}
acb_migration
acb_migration --analyst /path/to/acb-analyst.json
acb_migration --reviewer /path/to/acb-review.json
acb_migration --result-readback
```

Áp dụng bảy skill theo vai trò FA03 cho điều phối, coverage, chuẩn hóa BANK, incremental, phân loại N/R, nguồn ngoài đã lưu và kiểm soát đầu ra. Đệ trình kết quả nghiên cứu cô lập để chủ sở hữu quyết định. [FA03](../../vn30-research-consolidation/fa01-fa05-v1.0/VN30_SKILL_RESPONSIBILITY_MATRIX.json)
