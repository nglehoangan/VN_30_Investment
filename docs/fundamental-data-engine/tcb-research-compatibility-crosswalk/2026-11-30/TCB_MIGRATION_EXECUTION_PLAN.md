# Kế hoạch chuyển đổi nghiên cứu TCB

Đề xuất `incremental-research-assessment` cho TCB/BANK, cutoff 30/10/2026, `vn30-unified-research-methodology-v1.0`, universe `vn30-20260803-reviewed-20261115`. Ngày cuối được xác minh là 15/11/2026. Phạm vi chỉ dùng dữ liệu đã lưu và đầu ra nghiên cứu cô lập. [Phạm vi cụ thể](TCB_MINIMUM_REASSESSMENT_SCOPE.json)

## Điều kiện chạy

WR01 hiện yêu cầu predecessor nghiên cứu đã được chấp nhận, cùng phương pháp và cutoff sớm hơn. TCB có hồ sơ chính thức giới hạn cùng cutoff, với quyền chạy và manifest cô lập. Cần đầu vào chuyển đổi riêng cho exact TCB card và crosswalk được duyệt, giữ nguyên kiểm tra incremental hiện hành. Cơ chế tiếp nhận cần xác nhận năm dòng nhóm B theo Reviewer, giao đúng 16 dòng nhóm C, và lưu hai N/R nhóm D với lý do và review. Nếu qualification thay đổi premise trọng yếu, xin duyệt phạm vi mới. Chỉ mở lần chạy sau khi chủ sở hữu duyệt phạm vi, khóa bộ dữ liệu BANK đủ điều kiện và gắn Analyst cùng Reviewer độc lập. [WR01 readiness](../../vn30-research-consolidation/wr01-v1.0/VN30_ECONOMIC_WORKER_REGISTRATION_AND_EXECUTION_READINESS.md)

## Lệnh kiểm tra

```sh
tcb_wr01() {
  python3 -B tools/scoring/vn30_research_readiness.py \
    --ticker TCB --cutoff 2026-10-30 \
    --universe-version vn30-20260803-reviewed-20261115 \
    --methodology-version vn30-unified-research-methodology-v1.0 "$@"
}
tcb_wr01 --mode prepare-only
tcb_wr01 --mode plan-only
tcb_wr01 --mode dry-run
tcb_wr01 --mode readback --worker-registry
python3 -B -m unittest discover -s tests/unit -p 'test_vn30_research*.py'
```

Prepare, plan và dry-run đã xác nhận BANK. Fixture kiểm tra BANK full, Analyst/Reviewer, Effective Score và readback cô lập. Fixture incremental hiện hành dùng RETAIL cùng phương pháp. Chuyển đổi TCB cùng cutoff chưa thể chạy trên phiên bản hiện tại.

Giao diện WR01 sau khi đã tích hợp cơ chế tiếp nhận và có grant khớp:

```sh
store="$(mktemp -d)/tcb-research"
grant='REPLACE_WITH_REGISTERED_OWNER_GRANT_SHA256'
tcb_migration() {
  tcb_wr01 --mode incremental-research-assessment \
    --authorization "$grant" --store "$store" "$@"
}
tcb_migration
tcb_migration --analyst /path/to/tcb-analyst.json
tcb_migration --reviewer /path/to/tcb-review.json
tcb_migration --result-readback
```

Bảy skill hiện có phụ trách điều phối, qualification/freeze, chuẩn hóa BANK và phân tích, incremental, N/R, nguồn ngoài đã lưu và kiểm tra đầu ra. Reviewer giữ riêng điểm trực tiếp, điểm lịch sử, điều kiện áp dụng và confidence. Nộp đầu ra nghiên cứu cô lập để chủ sở hữu chấp nhận. [Phân công FA03](../../vn30-research-consolidation/fa01-fa05-v1.0/VN30_SKILL_RESPONSIBILITY_MATRIX.json)
