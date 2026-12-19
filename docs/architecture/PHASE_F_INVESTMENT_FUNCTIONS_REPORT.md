# Phase F · Investment Functions

**PHASE_H_TECHNICAL_ACCEPTANCE_PASS_RUNTIME_GATED** · 16/12/2026 · `agent-architecture-migration`

## Kết luận

Retained ACB chain đã được đọc và xác minh read-only. Sáu adapter đã được triển khai và invoke existing application/domain services trong isolated synthetic tests. Runtime dispatch vẫn `false` vì authority/data boundary chưa đủ.

### Phase F2 pilot ACB

- ticker/cutoff/universe/security: `ACB` / `2026-11-30` / `vn30-20260803-lifecycle-20261130` / `658fafbe-65b3-4176-999f-d4d32e1bd838`
- scorecard: `acb-company-2026-11-30-cd27478be33df642`
- scorecard/dataset/review/methodology hashes: `a817615b361b2e4143a013f8600383f0ad4243441015a8781f2ed36256e6b996` / `be653c46bf9ca314ed5a37b58c35ce1fd218733b4ac6d7c40844535a22180308` / `8b9306b49271e2355e0737747479c564c104858c955b5c2a906b77a522b9c205` / `fce00028eb59687b70188dae8fa21964cceb4d0e18fc0d68f31021511fb76a43`
- purpose: `COMPANY_ASSESSMENT_ONLY`
- formal scoring: `NOT_AUTHORIZED`
- ranking: `INELIGIBLE`
- investment actionability: `BLOCKED`

Universe profile hiện checkout Windows có CRLF; exact Git blob hash khớp sau canonical LF. Adapter ghi rõ `CRLF_NORMALIZED`, không thay đổi hoặc rewrite source pin.

Registry và graph hiện ghi rõ binding cần làm, service đích hiện hữu và dependency chính xác cho từng function. Không tạo workflow scoring/decision thứ hai:

| Function | Service hiện hữu được giữ làm đích | Trạng thái | Dependency còn thiếu |
|---|---|---|---|
| `formal_scoring` | `ScoringEngine.score` → `calculateScorecard` | IMPLEMENTED / INTEGRATION_VALIDATED | Formal authority and approved snapshot chain remain required. |
| `ranking` | `ScoringEngine.rank` → `rankScorecards` | IMPLEMENTED / INTEGRATION_VALIDATED | Whole-universe approved scorecards and ranking authority remain required. |
| `decision` | `DecisionEngine.create` → `decide` | IMPLEMENTED / INTEGRATION_VALIDATED | M4 and investment actionability remain required. |
| `portfolio_review` | `WorkflowEngine.create` → `createReview` | IMPLEMENTED / INTEGRATION_VALIDATED | Approved current portfolio snapshot remains required. |
| `dca_review` | `WorkflowEngine.createMonthlyReview` → existing allocation | IMPLEMENTED / INTEGRATION_VALIDATED | Human confirmation and approved DCA inputs remain required. |
| `post_trade_reconciliation` | `PortfolioEngine.reconstruct` + `reconcilePortfolio` | IMPLEMENTED / INTEGRATION_VALIDATED | Actual broker fill, ledger, fees/tax and human approval remain required. |

## Phase F2 business implementation table

| Function | Implementation path | Existing service invoked | Integration tests | Implementation status | Runtime status |
|---|---|---|---|---|---|
| `formal_scoring` | [investment-functions.ts](../../src/application/investment-functions.ts) | `ScoringEngine.score` / `calculateScorecard` | Synthetic score 82 | IMPLEMENTED / INTEGRATION_VALIDATED | BLOCKED_BY_AUTHORITY |
| `ranking` | [investment-functions.ts](../../src/application/investment-functions.ts) | `ScoringEngine.rank` / `rankScorecards` | 30 synthetic identities | IMPLEMENTED / INTEGRATION_VALIDATED | BLOCKED_BY_AUTHORITY |
| `decision` | [investment-functions.ts](../../src/application/investment-functions.ts) | `DecisionEngine.create` / `decide` | Ownership-aware synthetic state | IMPLEMENTED / INTEGRATION_VALIDATED | BLOCKED_BY_AUTHORITY |
| `portfolio_review` | [investment-functions.ts](../../src/application/investment-functions.ts) | `WorkflowEngine.create` / `createReview` | Synthetic monthly review | IMPLEMENTED / INTEGRATION_VALIDATED | BLOCKED_BY_AUTHORITY |
| `dca_review` | [investment-functions.ts](../../src/application/investment-functions.ts) | `WorkflowEngine.createMonthlyReview` / `allocate` | Synthetic monthly allocation | IMPLEMENTED / INTEGRATION_VALIDATED | BLOCKED_BY_AUTHORITY |
| `post_trade_reconciliation` | [investment-functions.ts](../../src/application/investment-functions.ts) | `PortfolioEngine.reconstruct` / `reconcilePortfolio` | Actual-fill and mismatch fixture | IMPLEMENTED / INTEGRATION_VALIDATED | BLOCKED_BY_DATA |

Incremental scoring có [incremental-scoring-service.ts](../../src/application/incremental-scoring-service.ts): initial calculation, no-change reuse và cache; 7/7 Phase F2 business tests pass. Business benchmark là isolated fixture, không phải production benchmark.

## Phase F3 runtime acceptance

The Windows bridge completed `Handoff → Registry → Snapshot/Adapter → TypeScript business engine → immutable artifact/checkpoint` in an isolated temporary store. Final F3 run: orchestration 157.897 ms, bridge 4088.107 ms, 23 initial rubric calls, 23 unchanged reuse, 30 ranking entries and 3 service invocations in the Vitest bridge. This is a real synthetic fixture benchmark, not production or actual model-token measurement.

Incremental benchmark:

| Scenario | Rubric calls | Reused | Wall ms | Artifact reads | Checkpoints | Blockers |
|---|---:|---:|---:|---:|---:|---:|
| Initial | 23 | 0 | 383.333 | 3 | 24 | 0 |
| Unchanged | 0 | 23 | 140.246 | 5 | 1 | 0 |
| Price-only | 4 | 19 | 187.679 | 5 | 5 | 0 |
| Financial/report | 1 | 22 | 161.364 | 5 | 2 | 0 |
| Share-count | 7 | 16 | 218.042 | 5 | 8 | 0 |
| Interrupted | 2 | 0 | 113.733 | 2 | 2 | 1 |
| Resume | 2 | 19 | 175.893 | 7 | 4 | 0 |
| Idempotent retry | 0 | 19 | 92.985 | 4 | 0 | 0 |

Python relevant suite: 47/47 PASS. TypeScript core/F2/F3: 276 tests PASS. File-safety: 19 tests pass, 4 Windows privilege/permission tests skip by platform. Prisma typecheck: PASS. `data/vn30.sqlite` remains absent.

### Approved-snapshot adapter contract

Adapter test-only tại [approved_snapshot_adapter.py](../../skills/vn30-rollout-orchestrator/scripts/approved_snapshot_adapter.py) đọc **đúng artifact ID** và xác minh body hash trước khi parse; so khớp ticker, cutoff, pinned universe, methodology, authority/approval scope và source/lineage hashes. Bundle formal yêu cầu evidence freeze, data snapshot, Company Assessment, scorecard, portfolio snapshot, methodology identity và sector normalization đã approved. Provisional/unapproved artifacts bị từ chối; hash đúng không thay thế approval hoặc source verification. Registry chỉ cho phép fixture promotion = `false`.

Không có ticker-specific binding trong Phase F này. Để mở dispatch cần một implementation có nguồn đọc artifact thật, authority verifier và lineage mapping tới đúng service trên; cùng bộ kiểm thử positive/negative chạy trên binding được phê duyệt và independent readback. C-01 vẫn chặn nối incremental runner với chuỗi snapshot thực đã duyệt. Không dùng TCB historical worker cho prospective scoring.

## Decision, DCA và reconciliation boundaries

- M4 `DecisionEngine`/`decide` hiện hữu vẫn là service và rule source of truth; Phase F không tạo hay bypass một ordered decision runner. Approved adapter còn phải map eligibility/veto → Business Quality → Financial Health → Growth → Industry → Valuation → Forward Return → Risk → Market/Money Flow → Technical Entry → Existing Portfolio → Opportunity Cost → Final Decision vào input/output contract. Không tự mở actionability nếu scorecard/ranking/portfolio hoặc approval bị blocked. Các state theo contract hiện hữu: `STRONG BUY`, `BUY`, `ACCUMULATE`, `HOLD`, `REDUCE`, `SELL`, `AVOID`; ownership semantics do decision validator/service giữ.
- Portfolio review/DCA dùng workflow artifacts và checkpoint hiện hữu. DCA không buộc giải ngân; `HOLD CASH`/`DEFER`/`BLOCKED` phải giữ rõ, board-lot constraint và post-trade weight phải qua service hiện hữu. Recommendation khác actual execution; không bán holding tốt chỉ để tạo cash và không mua chỉ vì contribution hoặc giá giảm.
- Post-trade chỉ reconcile actual broker fills với ledger/reconciliation evidence. Giá/quantity đề xuất không phải fill. Thiếu human approval, broker evidence, matching quantity/cash, fee/tax hoặc còn unexplained difference thì giữ blocked. Không gửi lệnh broker, không tự xác nhận hoặc tự post giao dịch.

## Registry, checkpoint và benchmark

[Registry](../../config/vn30-agent-registry.json) giữ sáu function ở PLANNED và khai báo service binding/dependencies. [Graph](agent-stack-reference-graph.json) thể hiện cùng mapping và ranh giới. Khi adapter được cung cấp sau này, dispatch phải chạy qua `Handoff`/`Rollout` hiện hữu: single ticker, pinned universe, immutable artifact, checkpoint/readback, resume và idempotent retry; không có hidden auto-dispatch.

[Benchmark script](../../tests/unit/benchmark_phase_f_blocked.py) đo duy nhất preflight hiện khả dụng. Mỗi tình huống full decision, unchanged scorecard, price-only, portfolio-only, DCA HOLD CASH và blocked approval bị chặn trước artifact read; không có số đo nào được giả làm decision run.

| Case | Artifact reads | Agent/function dispatch | Context bytes | Rubric reuse | Decision reruns | Checkpoints | Blockers |
|---|---:|---:|---:|---:|---:|---:|---:|
| Full decision | 0 | 0 | 0 | Không đo được | 0 | 0 | 1 |
| Unchanged scorecard | 0 | 0 | 0 | Không đo được | 0 | 0 | 1 |
| Price-only update | 0 | 0 | 0 | Không đo được | 0 | 0 | 1 |
| Portfolio-only update | 0 | 0 | 0 | Không đo được | 0 | 0 | 1 |
| DCA HOLD CASH | 0 | 0 | 0 | Không đo được | 0 | 0 | 1 |
| Blocked approval path | 0 | 0 | 0 | Không đo được | 0 | 0 | 1 |

Measured `wallClockMs`: full 5.241, unchanged 6.083, price-only 6.498, portfolio-only 6.207, DCA 5.873, blocked approval 5.221. Đây là một lượt registry-preflight trên Windows/Python 3.13, không đại diện latency service. Candidate exclusions không thể đo nếu universe snapshot chưa được load. So sánh business-run giữa các scenario: `BLOCKED_BY_APPROVED_SNAPSHOT_ADAPTER`.

Real retained ACB benchmark: 1 closure/adapters read, 6 provenance files verified, 0 rubric calls, 0 reused rubrics, 0 business-service invocations, 0 dispatches, 1958 context bytes, 21.455 ms, 4 blockers, 0 checkpoints. Đây là read-only artifact benchmark, không phải real formal scoring/decision run.

## Kiểm thử và phân loại

- PASS: retained ACB adapter và native platform lock có test riêng; test registry xác minh read-only pilot, fixture promotion off, sáu binding tới service hiện hữu và mutation status/dispatch bị từ chối.
- PASS: 7/7 isolated Phase F2 business adapter tests invoke actual `ScoringEngine`, `DecisionEngine`, `WorkflowEngine`, `PortfolioEngine` or existing domain scoring/reconciliation/review functions.
- PASS: 17/17 relevant Python registry, retained snapshot and platform lock tests on Windows Python 3.13.
- PASS: 13 Vitest unit files / 452 tests cho scoring, decision, DCA, workflow, portfolio accounting và ownership reconciliation.
- PASS: registry JSON/graph + sáu target source/method bindings; Python AST cho ba file mới/cập nhật; `git diff --check`.
- PASS: 344 TypeScript tests tập trung trong 7 Vitest files; không phát hiện NEW_REGRESSION trong phạm vi suite đã chạy.
- PASS: 8 Python tests mới cho approved-snapshot adapter, native platform lock và Phase F registry.
- BASELINE_FAILURE: SQLite/file-safety vẫn có 4 test Windows environment failures: temp permission/symlink assumptions; 11 test còn lại pass. Prisma client generation thành công với URL kiểm thử riêng; không tạo `data/vn30.sqlite`.
- C-01 script recovery: exact Git boundary blob `scripts/check-boundaries.mjs` đã được khôi phục với SHA-256 `59af31e46b7107006a106e2cb1a07f41504d283de9ee61be6f596493aa9317f3`. Full boundary API hiện báo 49 rule violations trong kiến trúc checkout hiện tại; đây là baseline architecture drift, không tự weaken hoặc sửa rule.
- BLOCKED_BY_APPROVED_SNAPSHOT_ADAPTER: không có approved snapshot chain thực cho ticker; không chạy formal scoring, ranking, decision, portfolio review, DCA review hoặc post-trade business flow.
- Boundary baseline: exact migration baseline 338f9ed... có 103 violations; checkout hiện tại có 49. Exact comparison: 47 remaining, 56 resolved, 2 newly listed. Hai exact new entries không nằm trong diff của migration baseline và được phân loại legacy/unchanged source, không tự sửa.
- FULL_UNIT_BASELINE_FAILURE: full `pnpm test:unit` phát hiện sealed/FPT pin mismatches, Windows/permission baseline và nhiều historical source failures; không claim full pass.
- ENVIRONMENT_BLOCKED: incremental Python suite blocked on Windows by missing `tzdata`/`Asia/Ho_Chi_Minh`.

```powershell
# Run Python queue/regression suites in the repository's supported POSIX Python environment.
python -B -m unittest tests.unit.test_agent_registry tests.unit.test_skill_wrappers tests.unit.test_agent_handoff tests.unit.test_single_ticker_rollout tests.unit.test_incremental_successor tests.unit.test_annual_reassessment
python -B -m tests.unit.benchmark_phase_f_blocked
python -B skills/vn30-rollout-orchestrator/scripts/handoff.py --validate-registry
# The integration suite uses a fixture path format that is not Windows-compatible.
pnpm exec vitest run tests/unit/agent-handoff.test.ts tests/unit/scoring.test.ts tests/unit/scoring-golden.test.ts tests/unit/scoring-portfolio.test.ts tests/unit/methodology-validation.test.ts tests/unit/decision.test.ts tests/unit/decision-sector.test.ts tests/unit/decision-portfolio.test.ts tests/unit/dca.test.ts tests/unit/workflow.test.ts tests/unit/portfolio-accounting.test.ts tests/unit/ownership-reconciliation.test.ts
```

## Giới hạn được giữ nguyên

Không đổi scoring math/methodology, approval/receipt, historical replay identity, production SQLite, broker/trading boundary hoặc publication authority. Không cleanup/delete, không tự động publish, không thêm live worker, không push remote. TCB `KEEP_ACTIVE_REPLAY` chỉ là replay, không phải prospective adapter.
