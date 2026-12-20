# Kiểm kê kiến trúc agent ngày 15/12/2026

**PHASE_E_INCREMENTAL_SCORING_PASS** · 16/12/2026. Branch `agent-architecture-migration` tạo từ `338f9edb44b962af3412ace60f889e947e361043`. Đã kiểm tra runner nghiên cứu Phase E, chưa chuyển sang F–G, chưa commit hoặc push.

## Phụ thuộc TCB ngày 22/11/2026 đã xác minh

**VERIFIED_HISTORICAL_WORKER** · [Bằng chứng và lệnh kiểm tra](TCB_HISTORICAL_WORKER_IDENTITY_REPORT.md). Cả hai patch đã ghim trên bản nền Git tái lập cùng 11.295 byte với SHA-256 `09d1e5376a2e70850686aaa3f567d4aac557610e02c1e218f10505d338de8886`. Đã giải quyết blocker danh tính này. Chỉ replay byte, không chạy scoring. Giữ nguyên backlog theo đường dẫn cho các pin khác. Bản kiểm kê tĩnh ban đầu không nhận biết nguồn dạng patch. Khi tạo lại graph và manifest, cần giữ kết quả xác minh thủ công này.

Năm phiên bản worker khác tìm được theo SHA-256 trong lịch sử Git.

- tools/scoring/vn30_research_worker.py — 1007925104567a599e0ff1452c6d00317399d3141e1f6cd355d6e7ffe8857dff tại 2c5f308796e121994439f27b14957792dc5b3d8b
- tools/scoring/vn30_research_worker.py — 4603a06eb81640632dad6b264de81e5b8507531d5dd5cea88cab11372aadbc60 tại c068251313a62f8d662ce76b4e966edfd0b46cee
- tools/scoring/vn30_score_worker.mjs — 49e6b49d4c953ea99c87d4a17c0822becf301691b2f759171ec2295cfdeb4489 tại 1ddecfb82d1a57298ada12349ad54140db2ba98a
- tools/scoring/vn30_score_worker.mjs — 5e2015b649237daabfb9e184237f02ee2793a80426f2b16e5157625128386529 tại 6aa4cfda984d233cdc1b76304a96d5a63cd9eca9
- tools/scoring/vn30_score_worker.mjs — 76d679c4437bb440caf3ddc8b3e18f4af13032ef048d47a63c2ac2a03c05df43 tại f1fc30c17b8bbcf1cbdc1ac1aa11fa125da3fb8f

## Thay đổi và kiểm kê

Thêm [công cụ kiểm kê](../../tools/maintenance/agent_stack_inventory.py), [inventory](agent-stack-inventory.json), [đồ thị](agent-stack-reference-graph.json), [manifest](cleanup-manifest.json) và báo cáo này. Không sửa tệp có sẵn. Không merge, archive hoặc xóa. Không có thao tác cần rollback.

Chạy lại bằng `python3 -B tools/maintenance/agent_stack_inventory.py` từ thư mục gốc. Công cụ chỉ ghi ba JSON trên, bỏ qua chính các báo cáo. 11.393 tệp được quét, 3.235 thành phần được phân loại, gồm 3.126 KEEP_ACTIVE, 10 WRAP_ACTIVE dự kiến và 99 BLOCKED_UNCLEAR_REFERENCE. Danh sách backlog nằm trong manifest. 825 cặp đường dẫn và hash mã nguồn khác hiện trạng, gồm 658 cặp không có đường dẫn trong tập quét. Đây là tín hiệu cần phân loại theo thời điểm, không phải 825 lỗi.

385.586 cạnh tĩnh gồm import, đường dẫn, tên tệp duy nhất và hash trùng. Cạnh có thể trùng nội dung giữa nhiều bản sao. Dấu cờ lịch sử và phê duyệt dựa trên tên và liên kết trực tiếp. Không suy ra quyền, mức sử dụng thực tế hoặc an toàn xóa từ các cờ này. Tham chiếu động, dữ liệu nhúng và kho ngoài chưa được chứng minh đầy đủ.

Giữ nguyên cả 11 skill. Rollout là đầu mối hiện hữu. Mười skill còn lại mới được đề xuất wrap, chưa có adapter mới.

- equity-s1-s5-assessment
- fetch-cafef-price-history
- fetch-vietstock-dividend-pdfs
- read-pdf-json-first
- vn30-evidence-coverage-closure
- vn30-external-research-evidence
- vn30-incremental-scoring
- vn30-market-price-corporate-actions
- vn30-rollout-orchestrator
- vn30-scoring-publication-hygiene
- vn30-structural-nr-remediation

## Scoring và checkpoint trước Phase B

Trước và sau kiểm kê, [annual_reassessment.py](../../tools/scoring/annual_reassessment.py) dùng cùng bản đồ 23 rubric. Thay đổi price liên quan VAL-PRIMARY, VAL-RET, VAL-MOS và RG-UNC. Sau mốc đầu, vòng lặp FR giữ kết quả hiện tại của các rubric ngoài tập ảnh hưởng và kiểm tra lịch sử theo quy tắc hiện hữu. [run_financial_research](../../skills/vn30-rollout-orchestrator/scripts/runtime.py) đã dùng Rollout một ticker và ràng buộc hash disclosure index. Chưa đo tái sử dụng giữa các cutoff, số bước dùng artifact mới là 0. Không chạy chấm điểm thật hoặc đối chiếu đầu ra sau migration.

## Kiểm tra Phase A

- `python3 -B -m unittest tests.unit.test_annual_reassessment tests.unit.test_single_ticker_rollout` đạt 42/42 trên nền hiện có, bao gồm retry cùng operation key, resume sau gián đoạn, chặn tác động chưa đối soát và cô lập ticker.
- Đã đối chiếu hai chiều các cạnh của inventory với graph. 15/15 tham chiếu trong VN30_UNIFIED_RETAINED_EXECUTION_BINDINGS.json khớp SHA-256. Chưa chạy replay toàn trình hoặc website readback.
- SHA-256 data/vn30.sqlite trước và sau cùng là `f21dc38e9db7424ec39db51bb463de3d11cc60cd64fe4729321fbde323c40883`.
- Chưa chạy pnpm lint, typecheck, test, test:scoring, test:decision, test:workflow, test:current hoặc build do điều kiện dừng. Chưa xác nhận regression toàn hệ thống.

## Phase B · 16/12/2026

**PHASE_B_FOUNDATION_PASS** áp dụng cho chuyển giao artifact và checkpoint ngoại tuyến. Chưa chạy chấm điểm thật, chưa đo hiệu năng scoring hoặc mức giảm token.

### Tệp mới

- [Registry](../../config/vn30-agent-registry.json) mô tả sáu function, agent, skill, harness, input, output, điều kiện, cổng duyệt, quyền và chính sách retry/resume.
- [Handoff Python](../../skills/vn30-rollout-orchestrator/scripts/handoff.py) kiểm tra registry, chuẩn hóa envelope, đóng gói tham chiếu, lưu và xác minh artifact theo nội dung. Đây là điểm chạy trên host Python.
- Hợp đồng TypeScript tại `src/domain/{agent,artifact,checkpoint}/index.ts` và `src/ports/{agent-runtime,artifact-store,checkpoint-store}.ts`. [readHandoff](../../src/application/orchestrator/index.ts) đọc trạng thái qua port và chỉ trả output khớp execution, ticker, cutoff, universe và danh sách input. Chưa nối với website hoặc DB.
- [Kiểm thử host](../../tests/unit/test_agent_handoff.py) và [kiểm thử consumer](../../tests/unit/agent-handoff.test.ts).

### Tệp cập nhật và phạm vi lưu giữ

Cập nhật báo cáo này, [graph](agent-stack-reference-graph.json) và [manifest](cleanup-manifest.json). Chỉ hash TCB `09d1e5376a2e70850686aaa3f567d4aac557610e02c1e218f10505d338de8886` nhận `KEEP_ACTIVE_REPLAY`. Không thay đổi trạng thái chung của đường dẫn dùng nhiều phiên bản, inventory Phase A hoặc các mục backlog khác. Không có quyền xóa. Công cụ inventory Phase A chưa tự hợp nhất kết quả xác minh thủ công khi tái tạo JSON.

### Cách chạy và giới hạn

Host thêm `skills/vn30-rollout-orchestrator/scripts` vào đường dẫn import, tạo `Handoff(store, universe_version)` từ module `handoff` rồi gọi `run(function, symbol, cutoff, sector, inputs, adapter, *, parent=None, expected_id=None, source_hash=None)`. Dùng một store chung cho rollout. Khi retry, truyền lại request và execution ID cũ qua expected_id. Truyền source_hash khi nguồn thay đổi trong cùng cutoff. Dùng parent cho phiên bản kế tiếp cùng loại. Request thay đổi tạo execution ID mới và bị từ chối nếu yêu cầu resume ID cũ.

| Function | Skill | Input → output |
|---|---|---|
| intake | vn30-rollout-orchestrator | Không có → REQUEST |
| market | vn30-market-price-corporate-actions | REQUEST → MARKET_REVIEW |
| evidence | vn30-evidence-coverage-closure | REQUEST → EVIDENCE_REVIEW |
| company_assessment | equity-s1-s5-assessment | EVIDENCE_REVIEW → ASSESSMENT_REVIEW |
| incremental_scoring | vn30-incremental-scoring | ASSESSMENT_REVIEW và MARKET_REVIEW → DELTA_REVIEW |
| publication | vn30-scoring-publication-hygiene | DELTA_REVIEW → PUBLICATION_CHECK |

Tái sử dụng Universe, prepare, Rollout, Worker, khóa đơn, checkpoint, retry, cached receipt và atomic_json/digest_json. Giữ nguyên control.py. Bốn skill ngoài danh sách native dùng guard equity-s1-s5-assessment làm lớp vận chuyển với sector bắt buộc. Function, skill thực tế, hash SKILL.md, cấu hình, phiên bản nguồn, input và parent được ràng buộc trong request. Không gọi worker scoring. Mỗi callback do host tin cậy cung cấp phải chỉ đọc và idempotent. Callback nhận envelope tách biệt và trả ticker, executionId cùng body gồm reference và sha256, hoặc status, blockers và nextAction. Không chuyển hội thoại.

ID bao phủ nội dung và liên kết. bodyHash xác minh gói tham chiếu. Host chuyên trách vẫn phải xác minh bytes nguồn, tính hợp lệ kinh tế, FR01–FR12 và quyền thực thi ở dịch vụ gốc. Không lấy hash làm chứng nhận phê duyệt. Chỉ nhận prerequisite có receipt COMPLETED khớp. REVIEW_REQUIRED và APPROVAL_REQUIRED giữ nguyên blocker khi resume. COMPLETED chỉ kết thúc chuyển giao. Tất cả quyền score, rank, publish, allocate và trade đều false.

### Kiểm thử và giới hạn còn lại

- Baseline Python 3.14.6 trước thay đổi đạt 26/26 test_single_ticker_rollout. Sau thay đổi, `python3 -B -m unittest tests.unit.test_agent_handoff tests.unit.test_single_ticker_rollout` đạt 40/40 gồm 14 test mới. Đã sửa lỗi schema từ chối mã WORKER_FAILED_OSError phát hiện ở lần chạy đầu.
- Với Node 22.23.2 của dự án, `vitest run tests/unit/agent-handoff.test.ts` đạt 2/2. TypeScript strict và ESLint trên các tệp mới đạt. Không có regression trong phạm vi này. Chưa chạy toàn bộ suite. Lệnh kiểm tra ranh giới module riêng không chạy được do `scripts/check-boundaries.mjs` đã thiếu trong HEAD trước thay đổi.
- Fixture mô phỏng lỗi sau phân tích và hai lỗi đọc lại liên tiếp qua lần khởi tạo host mới. Mỗi kịch bản chỉ gọi adapter phân tích một lần. Kiểm tra cache, bất biến, đầu vào chưa hoàn thành, sai ticker, dữ liệu tương lai, sửa artifact, thay request, blocker, quyền và sáu wrapper đều đạt.
- Đã chạy lại lệnh replay byte trong báo cáo TCB. Cả hai patch cho đúng 11.295 byte và SHA-256 đã ghim. Không chạy scoring TCB. Không thay đổi scoring math, approval, receipt, artifact lịch sử hoặc dữ liệu cá nhân. Git diff HEAD trống cho tệp đã theo dõi. SQLite trước và sau cùng SHA-256 `f21dc38e9db7424ec39db51bb463de3d11cc60cd64fe4729321fbde323c40883`.

Không còn blocker cho foundation đã kiểm thử. Chưa đăng ký adapter live, chưa triển khai Decision, Ranking hoặc DCA. Dừng ở Phase B, giữ nguyên các cổng duyệt và quyền thủ công. Không cleanup, commit, publish hoặc push.

## Phase C · 16/12/2026

[Đối chiếu registry, matrix, lịch sử script và kết quả kiểm thử](PHASE_C_REGISTRY_VALIDATION_REPORT.md). Đã cập nhật config/vn30-agent-registry.json và handoff.py, thêm agent_registry.py cùng tests/unit/test_agent_registry.py. Registry v2 cho phép sáu wrapper HANDOFF_ONLY gồm intake, data_readiness (alias market, chỉ S4), evidence, company_assessment, incremental_scoring và publication. Sáu function formal_scoring, ranking, decision, portfolio_review, dca_review và post_trade_reconciliation là PLANNED, IMPLEMENTATION_PENDING và không thể dispatch.

Bảy trách nhiệm matrix khớp. Hai skill chỉ tham chiếu và một wrapper S4 ngoài matrix được ghi rõ trong báo cáo. Không cấp quyền nghiệp vụ. Giữ TCB KEEP_ACTIVE_REPLAY và toàn bộ danh tính vận chuyển Phase B.

Baseline Python đạt 40/40. Sau thay đổi đạt 48/48 Python và 2/2 Vitest. TypeScript strict và ESLint trong phạm vi đạt. C-01 ghi BOUNDARY_CHECK_MISSING_NONBLOCKING cho runtime, các lệnh phụ thuộc script vẫn bị ảnh hưởng. SQLite giữ nguyên SHA-256 như Phase B. Không sửa scoring, approval hoặc receipt. Dừng tại Phase C. Khi mở Phase D, ưu tiên kiểm thử callback S4 và evidence với nguồn đã ghim.

## Phase D · 16/12/2026

[Chi tiết 10 wrapper, schema, gate, checkpoint và phép thử](PHASE_D_SKILL_WRAPPER_REPORT.md). Đã bổ sung skillWrappers trong registry, mở rộng agent_registry.py, handoff.py và src/domain/agent/index.ts. Thêm tests/unit/test_skill_wrappers.py, cập nhật graph và manifest theo từng skill. Dùng lại năm route cũ và thêm năm wrapper phụ trên cùng Rollout. Không có function PLANNED nào được mở. Giữ nguyên TCB KEEP_ACTIVE_REPLAY và danh tính queue Phase B.

171/171 kiểm thử Python và 2/2 Vitest đạt. TypeScript strict và ESLint phạm vi liên quan đạt. Không có regression trong các test đã chạy. BLOCKED_BY_C01 vẫn áp dụng cho full validation. Chưa chạy callback nghiệp vụ thật. Không thay đổi SQLite, scoring, approval hoặc receipt. Không chuyển sang Phase E.

## Phase E · 16/12/2026

[Báo cáo và graph 23 rubric](PHASE_E_INCREMENTAL_SCORING_REPORT.md) · [Benchmark và context manifest](PHASE_E_BENCHMARK.json). Thêm incremental.py, test_incremental_successor.py và benchmark_incremental_successor.py. Cập nhật config/vn30-agent-registry.json, agent_registry.py và agent-stack-reference-graph.json. Tái sử dụng annual_reassessment, registry, Handoff và Rollout. Không sửa worker scoring.

Fixture ngoại tuyến gọi 23 rubric lần đầu, 0 khi dữ liệu không đổi, 4 khi đổi giá, 7 khi đổi số cổ phiếu và 1 khi đổi asset_quality. Thay phương pháp chung mở lại 23. Byte context được đo trực tiếp, token Codex chưa đo. Không sử dụng dữ liệu production. 217/217 Python và 2/2 Vitest đạt. C-01 vẫn chặn full validation. Chưa kết nối adapter phê duyệt thật. Dừng ở Phase E.

## Phase F · 16/12/2026

[Báo cáo function và blocker chính xác](PHASE_F_INVESTMENT_FUNCTIONS_REPORT.md). Đã ràng buộc sáu function PLANNED tới application/domain service hiện hữu trong registry và graph; không tạo workflow scoring/decision song song. Adapter snapshot retained read-only đã được triển khai và kiểm thử với ACB closure chain; registry ghi `approvedSnapshotAdapter=IMPLEMENTED_VALIDATED_READ_ONLY`. Cả sáu function giữ `PLANNED — IMPLEMENTATION_PENDING`, `dispatch=false`, `authorityScope=NONE`. Validator từ chối nâng status hoặc tạo adapter fixture.

Service targets đã xác định: scoring/scorecard, whole-universe ranking, M4 decision, portfolio review workflow, monthly DCA allocation và ledger/reconciliation. Các phép tính/approval hiện hữu không bị sửa. Exact blockers gồm artifact reader và verifier theo artifact ID/body hash, ticker/cutoff/universe/methodology/sector/source lineage, approval scope; đủ 30 disposition cho ranking; current portfolio + M4 authority cho decision; approved review context cho portfolio/DCA; và actual broker fill + human approval + ledger/reconciliation evidence cho hậu kiểm.

Đã thêm retained ACB snapshot adapter và native POSIX/Windows locking. 9 Python Phase F2 tests đạt; 344 Vitest tests tập trung đạt. C-01 script đã được khôi phục theo đúng Git blob SHA-256 `59af31e46b7107006a106e2cb1a07f41504d283de9ee61be6f596493aa9317f3`. Boundary baseline comparison: migration baseline 103 violations, checkout hiện tại 49, 47 exact remaining, 56 resolved và 2 exact audit entries. Không weaken rule hoặc refactor legacy lớn.

Phase F2 pilot ACB đã được xác minh read-only: closure/subject/profile/provenance hash pass, purpose `COMPANY_ASSESSMENT_ONLY`, formal scoring not authorized, ranking ineligible, investment actionability blocked. Real retained benchmark đo 1 closure/adapters read, 6 provenance files, 1958 context bytes, 21.455 ms, 0 rubric calls/service/dispatch/checkpoints. Đây không phải formal scoring/decision benchmark.

## Phase F3 · 16/12/2026

Windows end-to-end bridge passed: Handoff/registry/create immutable artifact/checkpoint completed, then Vitest invoked existing TypeScript scoring/ranking/incremental services in isolation. Final run recorded 157.897 ms orchestration and 4088.107 ms bridge; 23 initial rubric calls, 23 unchanged reuse and 30 synthetic ranking entries.

47 relevant Python tests and 276 core/F2/F3 Vitest tests passed. Prisma and TypeScript typecheck passed after the ACB legacy Clock type correction. Atomic immutable writes gained bounded Windows replacement retry. UTF-8 and CRLF/LF verification are preserved.

Production SQLite is unavailable. Runtime dispatch remains gated. Boundary checker retains 49 baseline violations; exact migration baseline comparison remains 47 exact remaining, 56 resolved and 2 audit entries. No production database, publication or trade was performed.

## Final runtime safety closure · 17/12/2026

Atomic JSON publication now uses one authoritative implementation: same-directory temporary file, UTF-8 write, flush, fsync, `os.replace`, 50 bounded retries for sharing/filesystem OSError, immutable conflict protection and temp cleanup. Direct target writes and copy/unlink fallbacks were removed.

Windows minimal same-directory replace and nested goal receipt replace pass. Fault injection covers interrupted replace, failed replacement, immutable conflict, partial success reconciliation, identical retry and temp cleanup. Canonical LF normalization is explicit and contract-gated; exact-byte and binary artifacts remain exact-only.

Normal lifecycle status for ACB was read-only CLOSED; delegation auto had no operator store and no authority escalation. Production SQLite remains absent.

## Phase G · 16/12/2026

The standalone runtime entrypoint now runs independently of Vitest. All six Phase F functions passed isolated execution through `runtime_entrypoint.py → runtime_bridge.mjs → tsx → existing TypeScript engines`.

Final regression: 47 relevant Python tests and 276 core/F2/F3 Vitest tests passed; TypeScript typecheck passed. Incremental resume/idempotency and 47-test suite passed on Windows.

Owner-authorized bounded cleanup removed only the obsolete Vitest-dependent `tools/phase-f3/runtime_acceptance.py`. The two exact boundary audit entries are verified as pre-existing baseline violations, not migration-introduced defects. The 49-entry boundary result remains a maintenance dependency, not a weakened rule.

## Phase H · 16/12/2026

Normal standalone runtime entrypoint and scenario matrix passed. Six functions and initial/unchanged/price/financial/methodology/evidence-expiry/resume/retry scenarios completed through the executable bridge. The 47-test Python incremental suite passed.

Final status: `PHASE_H_TECHNICAL_ACCEPTANCE_PASS_RUNTIME_GATED`. Full acceptance remains unavailable until production SQLite and actual approved snapshot/authority evidence exist. No production database, publication or trade was performed.

## Final normal workflow remediation · 16/12/2026

Normal `runtime.py execute-runtime` is connected to the existing standalone executable bridge without Vitest. Six isolated functions pass. The exact goal test suite and canonical hash verification pass.

Final status: `NORMAL_WORKFLOW_TECHNICAL_PASS_RUNTIME_GATED`. Production replay remains blocked by absent production SQLite; MBB inventory remains blocked by missing successor review packet; ACB remains closed and untouched.

## Atomic-write closure · 17/12/2026

The unsafe direct target-write Windows branch and copy/fallback branches were removed. The authoritative writer now creates a same-directory temporary file, fsyncs it, then calls `os.replace`; Permission and generic OSError sharing violations are bounded to 50 retries. Immutable targets reject mismatch and identical retry succeeds. Partial success is reconciled only when the target bytes exactly match the prepared content.

## Real pilot acceptance · 17/12/2026

Source at `a3fe6de6c072f57081bd7463e88dac8b54b5e990` is synchronized and the production SQLite exists and passes integrity. Operator/delegation configuration is absent.

Pilot MBB 2026-11-30 was selected and the normal lifecycle reached inventory, but the successor review packet is missing. ACB and FPT replay remain blocked by source scope/artifact and database route checks. No live scoring, publication or trade occurred.

Final status: `REAL_WORKFLOW_PILOT_ACCEPTANCE_BLOCKED_BY_EXTERNAL_DATA_AND_AUTHORITY`.

Minimal Windows same-directory replace and nested goal receipt tests pass. Interrupted replacement, failed replacement, immutable conflict and partial success are tested with mocks. Current external blockers are absent MBB successor evidence and operator/delegation authority, not absent production SQLite.

Không dùng fixture làm formal input. Preflight read-only ngày 17/12/2026 xác nhận `data/vn30.sqlite` hiện có, integrity `ok`, 63 bảng và SHA-256 trước/sau cùng `f21dc38e9db7424ec39db51bb463de3d11cc60cd64fe4729321fbde323c40883`. Các ghi nhận DB absent phía trên là trạng thái môi trường lịch sử. Không chạy lại ACB/FPT replay hoặc MBB goal trong preflight này; không thay đổi scoring math, receipt, TCB historical replay hoặc publication/trading authority.

## Production readiness · 17/12/2026

Production readiness manifest: [PHASE_G_CLEANUP_REPORT.md](PHASE_G_CLEANUP_REPORT.md#production-readiness-manifest--17122026).

Current verified input:

- production SQLite at `D:\Working\VN_30_Investment\data\vn30.sqlite` passes read-only integrity and unchanged-hash checks; no restore is currently required.

Remaining external inputs:

- delegated operator store and executor, with owner public key and signed revocation records;
- MBB successor review packet `MBB_WR01_SUCCESSOR_REVIEW_PACKET.json` with SHA-256 `e670bd3160e8b94e9ed10cce6ad21f29e5801eba5e80f2b04823c413dec0996a`;
- separate formal/ranking/investment/post-trade authority where applicable.

Recommended first pilot: MBB 2026-11-30, currently blocked by missing successor evidence and formal authority. ACB and FPT remain closed; VNM/TCB remain historical replay scope. No production database or operator store was recreated.

## Mac readiness recheck on 2026-12-20

Base commit `b2758388`. The six fixture entrypoints passed on Node 22.23.2. Python ran 244 tests with 243 passes and one platform skip. The Phase F2, F3, handoff and VCB Vitest suites passed 15/15. TypeScript passed with incremental compilation disabled. The VCB replay test reconstructs the original CRLF bytes on LF checkouts and checks all four original Windows hashes. This verifies source equivalence under that conversion only.

Run the read-only readiness check with
`python3 -B skills/vn30-rollout-orchestrator/scripts/runtime.py execute-runtime --function formal_scoring --ticker ACB --cutoff 2026-11-30`.
A blocked request exits 1 and writes JSON to stderr. The registry and retained ACB adapter verify the registered pilot. The response reports required inputs and next action without granting execution. All six requests invoked zero workers. Five gates returned BLOCKED_BY_AUTHORITY and post_trade_reconciliation returned BLOCKED_BY_DATA. Other scopes cannot inherit ACB evidence. Live dispatch remains disabled.

The MBB successor packet listed above is present and matches the expected hash. Its WR01 disposition rejects that execution. The separate 15 December record
`outputs/vn30-rollout/acceptance/mbb-2026-11-30/WP5_HISTORICAL_NORMALIZED_CANDIDATE/MBB_PORT_3000_READ_ONLY_CLOSURE.json`
records PRODUCTION_CLOSED with ACCEPT_WITH_LIMITATIONS and 41/100 across 23 rubrics. Historical PIT and investment actionability remain blocked. Do not reopen MBB based on the older pilot recommendation. Delegation auto status on this Mac is OPERATOR_STORE_NOT_CONFIGURED. Personal Owner directories do not establish a delegated executor or grant.

C-01 now runs from `tools/maintenance/check-boundaries.mjs` with the original SHA-256 `59af31e46b7107006a106e2cb1a07f41504d283de9ee61be6f596493aa9317f3`. The graph still reports 49 diagnostics, including eight local parameter references named window. The CafeF policy test flags two direct raw field reads on line 44 of cafef-standing-v2.ts. Five legacy architecture suites cannot import transcription-draft, reference-candidates, 08b-governance-boundary, 08b-mapping-closure-classification and fundamental-initialization-preflight from the removed scripts tree. The full architecture gate remains red. Preserve historical source pins during remediation.

No scoring, publication, approval or database writes were performed. SQLite SHA-256 remained `f21dc38e9db7424ec39db51bb463de3d11cc60cd64fe4729321fbde323c40883`.

## Final technical maintenance, 20 December 2026

Base `913708c7b8f54073242207e406fd6f1a10d68c79` on main.
**TECHNICAL_MAINTENANCE_BLOCKED_WITH_EXACT_DEPENDENCIES**. The strict source graph test remains red. No runtime authority was changed.

### Findings and disposition

- CafeF had two reported accesses in one transport guard. Both are numeric checks in the registered V2 adapter, whose SHA-256 is `9f7bd30c8927ddd5bd1815dec22c78c9e3bcabe2d0a4ddbcaf77d0e1b3d866bf`. The policy test verifies the decision, payload, owner statement, file hash and both AST expressions. It still rejects adjusted-price reads and any other raw-price reads outside the normalizer. The original row already flows through `normalizeCafefRawClose` and `selectCafefRawCloseValue`. Moving the checks would invalidate the approved V2 payload `24df33f6b064d92b5b350a6b53279f9a33b0df2866ed5f9d27921603a376112f`. A literal source relocation requires separate version qualification and registration. No such authority was inferred.
- The historical ACB profile requires two older skill files. The integration test takes only those files from Git commit `f8224bb28f19ea058d5b72f9f9872e565deaf66b`, verifies every profile pin in a temporary directory and executes the current admission candidate builder. The test verifies 19,600 VND, the row pointer, source and response hashes, unchanged predecessor observations, no adjusted fallback and duplicate rejection. This does not qualify current skill bytes for historical authority.
- All five legacy entrypoints were intentionally retired with the root scripts tree in `91267322`. The outstanding defect was the dangling imports. No equivalent current exports were found. The suites now import test-only copies of the last implementations from `2351de92abdad75d930de7e3e81efac70639b091`. The four former lib files are byte-identical. Only the repository-relative root changes for initialization preflight. No production CLI was restored.

| Suite | Retained implementation in tests/fixtures | Coverage |
|---|---|---|
| 08b-review | transcription-draft.mjs | Draft versus qualified statement and research readiness |
| di123-candidates | reference-candidates.mjs | Membership, identities, sector and candidate gates |
| fundamentals-governance-boundary | 08b-governance-boundary.mjs | Approval chronology and downstream admission |
| fundamentals-mapping-closure | 08b-mapping-closure-classification.mjs | Mapping diagnostics and qualification limits |
| initialization-preflight | fundamental-initialization-preflight.mjs | Read-only planning, redaction and source validation |

### Boundary classification

The checker resolves local arrow parameters through TypeScript. All 8 FALSE_POSITIVE diagnostics were confined to gq-research.ts lines 105–106. Global access remains forbidden. The 41 remaining diagnostics exactly match the other baseline findings. All 13 affected files are unchanged from `9e147aaa57ecfa111012b498d0a44c4fca505260`. There are 0 MIGRATION_REGRESSION and 0 ACTIVE_RUNTIME_BLOCKER findings in that graph. All 41 are EXISTING_TECHNICAL_DEBT. They block a clean architecture gate.

| Count | Rule |
|---:|---|
| 27 | Disallowed external dependencies in server modules and the TCB page |
| 6 | Server imports UI types or modules |
| 4 | Missing server-only markers in acb-evidence, acb-published-score, scoring-market-data and vnm-scoring-history |
| 2 | Infrastructure imports application lifecycle or external ACB adapter |
| 2 | TCB page imports infrastructure and an external historical artifact |

Run `node tools/maintenance/check-boundaries.mjs` for every file and line. No baseline exclusions were added.

### Operator configuration on the Mac

Both variables are unset. Supply the existing operator-controlled absolute directory and the exact executor identifier from the matching signed delegation through the trusted host environment. In zsh, the following prompts keep the values out of shell history. Use only an already provisioned store.

```zsh
read -r 'VN30_OPERATOR_STORE?Existing absolute operator directory: '
read -r 'VN30_DELEGATION_EXECUTOR?Approved executor identifier: '
export VN30_OPERATOR_STORE VN30_DELEGATION_EXECUTOR
python3 -B -m tools.scoring.vn30_lifecycle --mode status --ticker MBB --cutoff 2026-11-30 --delegation auto
```

The directory and regular non-symlink `owner-public.pem` must not be group/world writable. Preserve existing signed `<id>.delegation.json` and applicable `<id>.revocation.json` files. Never substitute a Personal Owner directory or a fixture, or supply a private key as an executor. The current probe returns READ_ONLY and OPERATOR_STORE_NOT_CONFIGURED. AWAITING_QUALIFIED_STAGE_SUBJECT only confirms configuration discovery. Selection requires a unique active least-privilege grant matching ticker, sector, pinned universe and security, cutoff, purpose, environment, executor, methodology, acceptance criteria, operations, expiry, revocation and any checkpoint hash. Configuration alone grants no execution.

### Regression and live gates

Node 22.23.2. TypeScript passed with incremental compilation disabled. Python ran 269 tests with 268 passes and one Windows-only skip using `PYTHONPATH=tests/unit`. This includes canonical hash verification, atomic JSON persistence, delegation and nine company-release tests including rollback and resume on a temporary SQLite clone. Vitest ran 163 tests across 16 files with 162 passes and one failure in the strict real graph assertion. All five migrated suites, CafeF checks, VCB replay and Phase F business tests passed.

All six isolated fixtures passed. Read-only ACB checks at 2026-11-30 invoked zero workers. Registry dispatch remains disabled. The first five functions are BLOCKED_BY_AUTHORITY. Reconciliation is BLOCKED_BY_DATA.

| Function | Inputs and gates still required |
|---|---|
| formal_scoring | Approved assessment, evidence freeze, snapshot, methodology, sector normalization and matching dataset authorization |
| ranking | All 30 pinned identities with approved scorecards or explicit non-scorable dispositions, methodology and sector normalization |
| decision | Persisted approved scorecard, ranking, valuation, risk, portfolio, ownership, methodology and M4 approvals |
| portfolio_review | Approved reconciled M6.3 portfolio, cost basis, decisions, ranking, thesis and review evidence |
| dca_review | Posted contribution and cash, portfolio, scorecards, ranking, decisions, risk and opportunity checks, 100-share lot and human confirmation |
| post_trade_reconciliation | Approved recommendation, human approval, actual broker fill, ledger transaction, quantity, cash, fee, tax and reconciliation evidence |

MBB remains PRODUCTION_CLOSED at 41/100 across 23 rubrics with ACCEPT_WITH_LIMITATIONS. Historical PIT and actionability remain blocked. No lifecycle was reopened. Production SQLite passed immutable read-only integrity checking. Its unchanged SHA-256 is `f21dc38e9db7424ec39db51bb463de3d11cc60cd64fe4729321fbde323c40883`.

### Owner-accepted source checkpoint

The Owner accepted the validated maintenance scope and deferred all 41 findings to [System Maintenance](../maintenance/SYSTEM_MAINTENANCE_BACKLOG.json) under `VN30-ARCHITECTURE-BOUNDARIES-20261220`. The graph regression still fails. All architecture rules and mandatory release gates remain in force. Architecture implementation remains frozen.

The checkpoint covers 15 maintenance files, this report and the backlog. The next activity is real workflow pilot acceptance in the existing approved operating environment. This checkpoint grants no execution authority.
