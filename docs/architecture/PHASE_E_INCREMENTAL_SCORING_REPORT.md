# Phase E · Chấm lại theo thay đổi đầu vào

**PHASE_E_INCREMENTAL_SCORING_PASS** · 16/12/2026 · agent-architecture-migration

Kết quả áp dụng cho runner nghiên cứu ngoại tuyến và fixture. Trường hợp chỉ đổi giá gọi 4/23 rubric và chuyển 5.526 byte. Khi không đổi, 23 kết quả được tái sử dụng sau xác minh, không gọi adapter đánh giá. Thay phương pháp chung mở lại toàn bộ 23 rubric. Chưa đo token Codex, thời gian phân tích của con người hoặc thời gian chấm thật trên một doanh nghiệp.

## Runner và ranh giới

- [IncrementalRunner](../../skills/vn30-rollout-orchestrator/scripts/incremental.py) sử dụng registry incremental_scoring, guard Handoff, Universe, prepare, Rollout, Worker, khóa và retry hiện có. Một execution chỉ có một mã. Callback từng rubric chạy trong cùng lease. Không mở queue lồng nhau. [Registry](../../config/vn30-agent-registry.json) khai báo researchSuccessor với RESEARCH_ONLY, cả năm quyền false. Sáu function PLANNED vẫn bị chặn.
- Đầu vào do host tin cậy cung cấp gồm store cô lập, universe version đã ghim, hash adapter và ba callback. verify xác minh nguồn, applicable kiểm tra review và khả năng dùng kết quả tại cutoff, assess nhận đúng một rubric và trả kết quả theo phương pháp hiện hữu hoặc blocker. Host chịu trách nhiệm tìm baseline được chấp nhận, tra nguồn thật, quyền và lịch sử phê duyệt. Không dùng fixture để xác nhận dữ liệu thật.
- `run(snapshot, prior=scorecard_id)` trả card và metrics. `timeline(snapshots, prior=...)` nối từng snapshot đã đóng băng theo thứ tự. Dùng financial_reporting_plan để chọn báo cáo đủ điều kiện. Lần đầu cần snapshot tại ngày công bố baseline. Từ chối bỏ qua ngày công bố trung gian hoặc tự suy dữ liệu T1 từ T2. Cutoff phải nằm trong coverage của universe. Snapshot chứa ticker, sector, cutoff, complete, disclosures, inputs và displayHash tùy chọn. Inventory phải hoàn chỉnh, ngày công bố phải có căn cứ.
- [annual_reassessment.py](../../tools/scoring/annual_reassessment.py) cung cấp RUBRIC_DEPENDENCIES, FY_REQUIRED, MARKET_SENSITIVE, assessment_basis, financial_reporting_plan và bộ đọc _rubrics. Kiểm tra 23 rubric, tổng trọng số 100 và band từ methodology.ts. Không sửa công thức, weight, approval hoặc bộ tính scorecard chính thức. Runner chỉ xác nhận đề xuất theo band và kiểm tra của host. Không gọi calculateScorecard, ranking, broker hay publication.
- Đã đối chiếu lineage VNM isolated scorecard, ACB public information result, FPT prior capital allocation, TCB WP7 candidate và MBB WR01 successor review packet. Các hồ sơ khác hợp đồng, thời điểm và quyền. Không chuyển chúng thành predecessor mới. Chỉ nhận card research-successor-v1 có hash và receipt trong store của cùng host. Worker TCB KEEP_ACTIVE_REPLAY tiếp tục bị chặn trong các hash nguồn và adapter.

## Fingerprint và phụ thuộc

Mỗi khóa biểu diễn một đầu vào đã chuẩn hóa hoặc chỉ mục nguồn cùng loại do host xác minh. Mỗi dòng giữ ticker, artifactId, sourceHash, valueHash, effectiveDate, knownAt, calculatedAt, validThrough, methodologyId, sectorRuleId, unit, scope và revision. Độ chính xác thời gian của hợp đồng thử nghiệm là ngày ISO. Không dùng hợp đồng này để chứng nhận PIT trong ngày. Phải có effectiveDate ≤ knownAt ≤ calculatedAt ≤ cutoff ≤ validThrough. Chỉ calculatedAt thay đổi không mở lại đánh giá nếu vẫn hợp lệ. displayHash nằm ngoài fingerprint kinh tế. Đổi hash nguồn, nội dung, revision, knownAt hoặc scope vẫn cần xem lại. Không suy bằng chứng từ hash đơn thuần.

[Graph máy đọc được](agent-stack-reference-graph.json) tại phaseE chứa 13 nhóm và 23 dòng. Các khóa methodology, sector và evidence áp dụng toàn cục. Thay đổi rule cục bộ trên một dòng chỉ ảnh hưởng các rubric sử dụng dòng đó. Mỗi rubric kiểm tra freshness trên mọi đầu vào, bao gồm hỗ trợ. Portfolio chỉ đánh dấu downstreamReview. Thay giá mở VAL-PRIMARY, VAL-RET, VAL-MOS và RG-UNC. Số cổ phiếu còn ảnh hưởng GQ-HIST qua per_share_history. Các biến đổi liên quan BCTC dựa trên kỳ và dependency do nguồn đã đánh giá khai báo. Khi đổi anchor FY, quy tắc FY_REQUIRED vẫn áp dụng.

| Nhóm | Khóa |
|---|---|
| market_price | price |
| share_count | shares, corporate_actions |
| financial_statement | earnings, cash_flow, funding, asset_quality |
| financial_ratio | financial_leverage, returns, per_share_history |
| valuation_input | discount, terminal, scenario |
| growth_input | growth |
| industry_input | competitive_position, industry |
| risk_input | governance, stress |
| capital_allocation_input | capital_allocation, distributions |
| methodology | methodology |
| sector_normalization | sector |
| source_evidence | evidence |
| portfolio_context | portfolio |

| Rubric | Phụ thuộc trực tiếp | Hỗ trợ | Anchor FY |
|---|---|---|---|
| BQ-EQ | returns, earnings, financial_leverage | — | Có |
| BQ-MOAT | competitive_position | — | — |
| BQ-CASH | cash_flow, earnings | — | Có |
| BQ-RES | competitive_position, industry, earnings, stress | — | — |
| FH-BS | financial_leverage, funding, asset_quality | — | Có |
| FH-LIQ | funding, cash_flow | — | Có |
| FH-STRESS | stress, funding, financial_leverage, cash_flow, growth | — | Có |
| GQ-HIST | growth, per_share_history, corporate_actions | shares | Có |
| GQ-FWD | growth, capital_allocation, funding | — | — |
| GQ-INC | returns, growth, capital_allocation | — | Có |
| IC-IND | industry | — | — |
| IC-POS | competitive_position, industry | — | — |
| IC-CYCLE | industry, growth, stress | — | — |
| VAL-PRIMARY | earnings, cash_flow, financial_leverage, shares, corporate_actions, price, growth, discount, terminal, scenario | — | Có |
| VAL-RET | earnings, cash_flow, financial_leverage, shares, corporate_actions, price, growth, discount, terminal, distributions, scenario | — | Có |
| VAL-MOS | earnings, cash_flow, financial_leverage, shares, corporate_actions, price, growth, discount, terminal, scenario | — | Có |
| RG-GOV | governance | — | — |
| RG-RISK | governance, stress, funding, financial_leverage, industry | — | — |
| RG-UNC | earnings, cash_flow, growth, discount, terminal, scenario, price, shares, corporate_actions, financial_leverage | — | — |
| CA-REINV | capital_allocation, returns | — | Có |
| CA-DIST | distributions, cash_flow, funding | — | Có |
| CA-DIL | shares, corporate_actions, capital_allocation | — | — |
| CA-PSV | per_share_history, shares, corporate_actions, capital_allocation, earnings, cash_flow | — | Có |

## Carry, invalidation và successor

Kiểm tra hash card, receipt, immutable request, ticker, security ID, sector, universe, cutoff, snapshot và fingerprint trước khi dùng lại. Chỉ carry khi basis trùng, nguồn và review còn hợp lệ, không có sự kiện ảnh hưởng và callback xác nhận khả năng áp dụng. Giá trị 0 được giữ. Các trạng thái là NEW, REASSESSED_CHANGED, REUSED_UNCHANGED, N_R_RETAINED, INVALIDATED và BLOCKED. invalidatedRubrics ghi những kết quả cũ không còn được tự động carry, kể cả khi đã thay bằng kết quả mới.

Thiếu hoặc hết hạn nguồn chỉ chặn các dòng phụ thuộc. Dependency không xác định chặn snapshot. Blocker không trở thành 0 hoặc N/R. Nếu không có kết quả số mới, bước review lịch sử ghi nguồn ứng viên tách biệt. Không tự cộng điểm lịch sử vào tổng mới. Không phục hồi kết quả bị vô hiệu hoặc tự cấp quyền kế thừa. Khi có dữ liệu khắc phục, dùng snapshot và ID kế tiếp.

ID là art- cộng SHA-256 của JSON canonical. Card lưu priorScorecardId, priorScorecardHash, newDataSnapshotId, fingerprint, changedInputGroups, affectedRubrics, reusedRubrics, invalidatedRubrics, reassessedRubrics, states, origins, carriedForwardResults, newResults, reuseReasons, coverageChanges, scoreDelta, confidenceDelta, blockers và nextAction. Receipt và kết quả trả về giữ successorHash bên ngoài body để tránh hash tự tham chiếu. scoreDelta chỉ so sánh rubric có điểm ở cả hai lần. Phần giảm độ phủ được báo riêng. confidenceDelta là chênh lệch từng rubric, không phải confidence đầu tư. Checkpoint RUBRIC_VERIFIED giữ ID kết quả đã kiểm tra. SUCCESSOR_VERIFIED xác nhận đọc lại. Retry đã hoàn thành xác minh lại scope và eligibility.

## Benchmark

[Manifest từng lần chạy](PHASE_E_BENCHMARK.json) · [Mã benchmark](../../tests/unit/benchmark_incremental_successor.py) · [Fixture và kiểm thử](../../tests/unit/test_incremental_successor.py)

Benchmark tuần tự, VNM giả lập, cutoff 30/10/2026 trong store tạm. Dòng initial là mốc full 23 rubric của cùng runner. Các dòng sau dùng cùng predecessor, ngoại trừ resume và retry tiếp tục execution bị ngắt. Không chạy thêm một vòng full giả định cho mỗi biến thể. Thời gian là một lần đo cục bộ, gồm I/O và checkpoint. Không suy ra tốc độ production. Byte là độ dài JSON canonical UTF-8 thực tế ở đầu vào callback. Không tính chi phí giao thức, lời đáp hay suy luận. Không quy đổi thành số token. Mỗi cuộc gọi rubric mô phỏng một lần gửi context. Số agent AI thật bằng 0.

| Case | Gọi rubric | Reuse | Đọc artifact | Byte | Checkpoint | ms | AI thật | Kiểm tra | Blocker | Δ điểm |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| initial | 23 | 0 | 3 | 19754 | 24 | 25.302 | 0 | 47 | 0 | — |
| unchanged | 0 | 23 | 5 | 0 | 1 | 9.347 | 0 | 70 | 0 | 0 |
| price | 4 | 19 | 5 | 5526 | 5 | 11.909 | 0 | 70 | 0 | 1 |
| shares | 7 | 16 | 5 | 8492 | 8 | 15.01 | 0 | 70 | 0 | 0 |
| report | 1 | 22 | 5 | 870 | 2 | 10.196 | 0 | 70 | 0 | 0 |
| methodology | 23 | 0 | 5 | 22309 | 24 | 25.405 | 0 | 70 | 0 | 0 |
| expiry | 0 | 18 | 5 | 0 | 1 | 9.276 | 0 | 70 | 5 | 0 |
| blocked | 0 | 16 | 5 | 0 | 1 | 9.479 | 0 | 69 | 7 | 0 |
| portfolio | 0 | 23 | 5 | 0 | 1 | 9.431 | 0 | 70 | 0 | 0 |
| interrupted | 2 | 0 | 2 | 2799 | 2 | 10.093 | 0 | 62 | 1 | — |
| resume | 2 | 19 | 7 | 2727 | 4 | 12.434 | 0 | 70 | 0 | 1 |
| retry | 0 | 19 | 4 | 0 | 0 | 7.685 | 0 | 70 | 0 | 1 |

- price dùng ít hơn 72,0% byte so với initial. shares dùng ít hơn 57,0%. report chỉ đổi asset_quality của Q3, gọi FH-BS và dùng ít hơn 95,6%. Đây là tỷ lệ byte trên fixture. methodology cần 22.309 byte, cao hơn initial vì có thêm kết quả trước.
- expiry làm năm rubric ngành mất hiệu lực. blocked thiếu shares nên bảy rubric không đủ điều kiện. Cả hai trường hợp không có callback vì thiếu prerequisite. Không tính là tối ưu hóa thành công trên các dòng bị chặn.
- interrupted dừng sau hai checkpoint bền vững. resume gọi hai rubric còn lại, 19 dòng dùng từ predecessor. retry trả cùng ID, không gọi đánh giá. Reuse trong dòng retry là số dòng kế thừa trên card đã lưu.
- Cột đọc đếm lượt get của store artifact nghiên cứu, không đếm tệp queue hoặc dữ liệu nằm sau callback. Kiểm tra đếm các lần kiểm fingerprint, eligibility và quyết định theo rubric, không phải tất cả phép so sánh bên trong thư viện. Artifact ID, hash và số byte của từng context có trong manifest. Mỗi context chỉ mang một rubric, method, sector rule, ticker, cutoff, ID đầu vào liên quan, thay đổi, kết quả trước của dòng đó và tín hiệu quy trình.

## Xác minh và bước tiếp theo

| Phân loại | Kết quả |
|---|---|
| PASS | 30 test Phase E, 16 test annual reassessment và 171 regression B/C/D. Tổng 217/217 Python. Vitest 2/2. Registry, TypeScript strict, ESLint phạm vi liên quan và git diff --check đạt. |
| BASELINE_FAILURE | Không có trong bộ kiểm thử đã chạy. |
| NEW_REGRESSION | Không phát hiện trong phạm vi trên. Đã sửa fixture dùng QUARTER thành QUARTERLY theo FR. |
| BLOCKED_BY_C01 | Thiếu scripts/check-boundaries.mjs. Không khôi phục. Không kết luận full repository validation đạt. |

```sh
python3 -B -m unittest tests.unit.test_incremental_successor tests.unit.test_annual_reassessment
python3 -B -m unittest tests.unit.test_skill_wrappers tests.unit.test_agent_registry tests.unit.test_agent_handoff tests.unit.test_single_ticker_rollout
python3 -B -m tests.unit.benchmark_incremental_successor
python3 -B skills/vn30-rollout-orchestrator/scripts/handoff.py --validate-registry
node_modules/.bin/vitest run tests/unit/agent-handoff.test.ts
```

SQLite trước và sau có SHA-256 `f21dc38e9db7424ec39db51bb463de3d11cc60cd64fe4729321fbde323c40883`. Không thay đổi approval, receipt gốc, scoring math, lịch sử replay hoặc publication authority.

Bước tiếp theo trong phạm vi nghiên cứu là đối chiếu với một chuỗi snapshot đã xác minh của một mã, dùng adapter thật có review và đối chiếu từng dòng với kết quả được giữ. Chưa có binding từ hồ sơ lịch sử sang hợp đồng runner mới. Không dùng fixture để suy ra chấp thuận, hiệu quả thực tế hoặc kết quả mới cho mã đó. Chưa chuyển sang Phase F.
