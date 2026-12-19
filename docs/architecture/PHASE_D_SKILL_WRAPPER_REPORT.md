# Phase D · Hợp đồng chuyển giao của 10 skill

**PHASE_D_SKILL_WRAPPERS_PASS** · 16/12/2026 · branch `agent-architecture-migration`

Đã kiểm tra chuyển giao tham chiếu bằng callback ngoại tuyến trong store tạm. Kết quả chỉ xác nhận hợp đồng wrapper. Không đánh giá chất lượng phân tích hay kích hoạt worker live.

## Hợp đồng chung cho từng dòng

- Đường dẫn wrapper của cả mười skill là [skills/vn30-rollout-orchestrator/scripts/handoff.py](../../skills/vn30-rollout-orchestrator/scripts/handoff.py), phương thức `Handoff.prepare_skill` và `Handoff.wrap`. [Registry](../../config/vn30-agent-registry.json) ghi một mục skillWrappers cho từng dòng. [Validator](../../skills/vn30-rollout-orchestrator/scripts/agent_registry.py) so sánh mapping, schema, checkpoint và quyền trước khi lập queue.
- Input `src/domain/agent/index.ts#SkillRequest` mang execution ID, agent, skill, ticker, cutoff, universeVersion, sector, purpose, các input ID và tùy chọn sourceHash, parentArtifactId, resumeCheckpoint. Chỉ nhận RETROSPECTIVE_RESEARCH. Sector được ràng buộc đồng nhất với REQUEST của Phase B. Dùng chuỗi JSON gốc ở biên để phát hiện khóa lặp trước khi parser khác có thể ghi đè.
- Output [SkillResult](../../src/domain/agent/index.ts) kế thừa ExecutionEnvelope và thêm handoffType, bodyHash, reusedArtifactIds, newlyCreatedArtifactIds. Body chỉ chứa reference và sha256. bodyHash xác minh gói tham chiếu theo canonical JSON. Hash nguồn cần được dịch vụ gốc kiểm tra với bytes thực. ID mới chỉ được trả cho output đã đọc lại thành công. Retry cùng execution trả output cũ trong reusedArtifactIds. Blocked hoặc failed không cung cấp output có thể dùng.
- Các checkpoint chung đi từ REQUEST_VALIDATED → IDENTITY_BOUND → INPUTS_VALIDATED → ANALYSIS_COMPLETED → ARTIFACT_PERSISTED → READBACK_VERIFIED → CLOSED. REVIEW_REQUIRED và APPROVAL_REQUIRED lưu blocker cùng nextAction. Checkpoint do người gọi cung cấp phải khớp pointer đã xác minh. Rollout tự lấy trạng thái lưu gần nhất nếu bỏ trống. Input thông thường phải khớp cutoff. Parent cùng loại được phép có cutoff sớm hơn và không thay thế prerequisite hiện tại.
- Quyền chung HANDOFF_ONLY. R = RESEARCH_HANDOFF, A = ASSESSMENT_HANDOFF, I = INCREMENTAL_SUCCESSOR_HANDOFF, P = PUBLICATION_HANDOFF. HISTORICAL_REPLAY_HANDOFF dành riêng cho replay, TEST_ONLY_HANDOFF không được dispatch qua mười wrapper. Mọi quyền score, rank, publish, allocate và trade đều false. Kết quả chuyển giao không tạo quyền công bố, tính đủ điều kiện đầu tư hay quyền giao dịch.

| Skill | Agent | Loại | Artifact vào → ra | Gate dịch vụ gốc | Lớp test | Giới hạn nghiệp vụ |
|---|---|---|---|---|---|---|
| vn30-evidence-coverage-closure | vn30-evidence-agent | R | REQUEST → EVIDENCE_REVIEW | EVIDENCE_REVIEW | Test_evidence · 12/12 | Giữ nguyên quy tắc một vòng cải thiện bằng chứng. Việc thẩm định nguồn còn ở dịch vụ evidence. |
| equity-s1-s5-assessment | vn30-assessment-agent | A | EVIDENCE_REVIEW → ASSESSMENT_REVIEW | INDEPENDENT_REVIEW | Test_company_assessment · 12/12 | Cần dữ liệu đã đóng băng, chuẩn hóa ngành và review ở dịch vụ S1–S5. |
| vn30-incremental-scoring | vn30-scoring-agent | I | ASSESSMENT_REVIEW, MARKET_REVIEW → DELTA_REVIEW | EXACT_SCORING_AUTHORITY | Test_incremental_scoring · 12/12 | FR01–FR12, baseline và tính áp dụng từng rubric do dịch vụ gốc xác minh. Không tính lại điểm. |
| vn30-market-price-corporate-actions | vn30-data-readiness-agent | R | REQUEST → MARKET_REVIEW | SOURCE_ADMISSION | Test_data_readiness · 12/12 | Chưa xác minh raw close, số cổ phiếu hay sự kiện doanh nghiệp trong lượt này. |
| vn30-scoring-publication-hygiene | vn30-publication-agent | P | DELTA_REVIEW → PUBLICATION_CHECK | SEPARATE_PUBLICATION_AUTHORITY | Test_publication · 12/12 | Chỉ đưa ra tham chiếu kiểm tra. Muốn công bố cần quyền riêng và readback thực tế. |
| vn30-external-research-evidence | vn30-evidence-agent | R | EVIDENCE_REVIEW → EXTERNAL_REVIEW | DIRECTED_SOURCE_SCOPE | Test_external · 12/12 | Cần danh sách nguồn được chỉ định và phạm vi cho phép từ host trước khi tiếp nhận. |
| vn30-structural-nr-remediation | vn30-assessment-agent | R | ASSESSMENT_REVIEW → NR_DIAGNOSTIC | PERSISTED_GAP_REVIEW | Test_structural · 12/12 | Cần gap đã lưu, trace và review. Không tự suy điểm cho N/R. |
| read-pdf-json-first | vn30-evidence-agent | R | REQUEST → PDF_REFERENCE | RETAINED_JSON_FIRST | Test_pdf · 12/12 | Ưu tiên JSON giữ lại. Không tải hay trích xuất PDF. |
| fetch-cafef-price-history | vn30-data-readiness-agent | R | REQUEST → RAW_CLOSE_REFERENCE | RAW_ONLY | Test_cafef · 12/12 | Chỉ tham chiếu dữ liệu thô. Không sử dụng giá điều chỉnh. |
| fetch-vietstock-dividend-pdfs | vn30-data-readiness-agent | R | REQUEST → ACTION_REFERENCE | DOCUMENT_SCOPE | Test_vietstock · 12/12 | Chỉ tham chiếu tài liệu. Không tải PDF hoặc tự xác nhận ngày hiệu lực. |

## Thành phần tái sử dụng và cách gọi

Năm dòng đầu dùng lại route Phase B/C tương ứng. Năm dòng sau dùng cùng host với khai báo AUXILIARY. Hai skill external và structural vẫn thuộc referenceOnly ở lớp function Phase C, nay có wrapper offline riêng. Không thêm business function. Giữ nguyên alias market của data_readiness và khóa execution cũ. Không mở formal_scoring, ranking, decision, portfolio_review, dca_review hoặc post_trade_reconciliation.

Dùng Universe, prepare, Rollout, Worker, state và atomic_json hiện có. Với skill native, host dùng đúng token trong control.SKILLS. Với evidence, incremental, hygiene và external, host dùng guard equity-s1-s5-assessment làm lớp vận chuyển. Request ghim tên, hash skill thật, scope và ID đầu vào. Không thay control.py, không tạo thêm queue, retry hoặc lock. Không có callback nào được cấp grant bởi wrapper.

Ví dụ host đã có REQUEST hợp lệ và callback chỉ đọc, idempotent. Callback do host tin cậy chọn theo skill và trả ticker, executionId cùng body hoặc blocker. Không nhận mã thực thi từ JSON.

```python
envelope = host.prepare_skill(
    'vn30-evidence-coverage-closure', symbol, cutoff, sector, [request_id],
    purpose='RETROSPECTIVE_RESEARCH', source_hash=source_hash,
)
result = host.wrap(envelope, evidence_adapter)
message = peer_message(result)
```

Chỉ gửi `peer_message` cho agent tiếp theo. Hàm này lấy các ID artifact, bodyHash, status, blocker ID và nextAction. Host có thể thêm affected và reused là các ID rubric cần thiết. Kiểm tra với danh mục gốc, chặn trùng hoặc giao nhau. Không tự đưa 23 rubric, hội thoại, repository hoặc nội dung báo cáo vào message.

## Kiểm thử và giới hạn

| Trạng thái | Bằng chứng |
|---|---|
| PASS | Trước sửa, 48/48 Python Phase B/C. Sau sửa, 171/171 Python gồm 48 cũ, 120 trường hợp theo skill và 3 test chung. |
| PASS | Node 22.23.2, Vitest 2/2 consumer Phase B, TypeScript strict và ESLint theo phạm vi. Validator registry và git diff --check đạt. |
| BASELINE_FAILURE | Không có trong các bộ đã chạy. Script ranh giới đã thiếu trước thay đổi, ghi riêng ở C-01. |
| NEW_REGRESSION | Không phát hiện trong phạm vi trên. |
| BLOCKED_BY_C01 | BOUNDARY_CHECK_MISSING_NONBLOCKING_FOR_RUNTIME_BUT_BLOCKING_FOR_FULL_VALIDATION. Không khôi phục scripts/check-boundaries.mjs. Không kết luận toàn repository đạt. |

[Kiểm thử Phase D](../../tests/unit/test_skill_wrappers.py) chạy độc lập từng skill cho input hợp lệ, ticker sai hoặc lặp, chéo ticker, lệch cutoff, sai universe, thiếu prerequisite, chặn review, resume, idempotency, cách ly replay, nâng quyền hoặc batch ẩn và sửa hash. Các test chung kiểm tra registry drift, graph và retention, projection tối thiểu. Dùng lệnh sau với Python 3.14.6 và Node 22.23.2.

```sh
python3 -B skills/vn30-rollout-orchestrator/scripts/handoff.py --validate-registry
python3 -B -m unittest tests.unit.test_skill_wrappers tests.unit.test_agent_registry tests.unit.test_agent_handoff tests.unit.test_single_ticker_rollout
node_modules/.bin/vitest run tests/unit/agent-handoff.test.ts
node_modules/.bin/tsc --ignoreConfig --strict --noEmit --skipLibCheck --target es2022 --module esnext --moduleResolution bundler src/application/orchestrator/index.ts tests/unit/agent-handoff.test.ts
node_modules/.bin/eslint src/domain/{agent,artifact,checkpoint}/index.ts src/application/orchestrator/index.ts src/ports/{agent-runtime,artifact-store,checkpoint-store}.ts tests/unit/agent-handoff.test.ts
```

[Graph](agent-stack-reference-graph.json) bổ sung phaseDSkillWrappers và các cạnh liên quan. [Manifest](cleanup-manifest.json) thêm phaseDProtected. Số đếm inventory vẫn thuộc snapshot Phase A. Không chạy lại công cụ tạo snapshot vì nó chưa giữ các bổ sung thủ công. TCB SHA-256 `09d1e5376a2e70850686aaa3f567d4aac557610e02c1e218f10505d338de8886` vẫn KEEP_ACTIVE_REPLAY, dispatch false. Không chạy worker TCB.

SHA-256 production SQLite trước và sau là `f21dc38e9db7424ec39db51bb463de3d11cc60cd64fe4729321fbde323c40883`. Không đổi scoring, approval, receipt hoặc artifact lịch sử. Không benchmark token, cleanup, publish, giao dịch hay push. Dừng ở Phase D.
