# Phase G Consolidation

**PHASE_G_CONSOLIDATION_PASS_RUNTIME_GATED** · 16/12/2026 · `agent-architecture-migration`

**PRODUCTION_READINESS_BLOCKED_WITH_EXACT_DEPENDENCIES** · 17/12/2026

## Phase G entry

The executable runtime bridge passed without Vitest. Six isolated function entrypoints passed; the incremental suite passed 47/47. TypeScript core/F2/F3 and Python relevant suites passed.

Production data and investment authority remain unavailable. These data/authority gates do not block technical consolidation; they keep runtime dispatch disabled.

## Boundary audit

The two exact current audit entries were present in migration baseline `338f9ed...` and are verified pre-existing violations:

- `src/infrastructure/source-admission/acb-publication.ts:6`
- `app/tcb-scoring/page.tsx:6`

They remain `BLOCKED_UNCLEAR_REFERENCE`/maintenance backlog items, not migration-introduced defects. Boundary rules are unchanged.

## Windows file safety

Thirteen file-safety tests passed and three platform-specific symlink/permission tests skip on Windows. Skips are environment/lifecycle limitations, not PASS. The implementation retains private-directory, file-type, hash, UTF-8 and CRLF contract checks. Atomic JSON publication uses same-directory temp, complete fsync, `os.replace`, bounded sharing retry and immutable conflict protection; no direct target write or copy fallback is retained.

Fault-injection tests cover interrupted replace, failed replacement, immutable conflict, partial success reconciliation, identical retry and temp cleanup. Windows minimal same-directory replace and nested goal receipt replace pass.

## Cleanup disposition

Owner authorized bounded cleanup and the component is verified disposable. `deletionAuthorized=true` remains separate from production authority. The only deletion performed in this batch is the obsolete Vitest-dependent `tools/phase-f3/runtime_acceptance.py`.

- `KEEP_ACTIVE`: 3126
- `KEEP_ACTIVE_REPLAY`: TCB worker and its verified replay receipts
- `WRAP_ACTIVE`: 10
- `BLOCKED_UNCLEAR_REFERENCE`: 99
- `MERGE_DUPLICATE`: none approved
- `DELETE_DISPOSABLE`: 1
- `ARCHIVE_REPLAY`: no new removal

Added runtime executors are retained:

- `tools/phase-f3/runtime_entrypoint.py`
- `tools/phase-f3/runtime_bridge.mjs`
- `tools/phase-f3/runtime_bridge.ts`

These are executable runtime dependencies, not test-runner replacements for Vitest.

## Phase H

**PHASE_H_TECHNICAL_ACCEPTANCE_PASS_RUNTIME_GATED**

Six standalone functions passed. The scenario matrix passed unchanged, price-only, financial, methodology, evidence-expiry, resume and retry. Full production acceptance remains blocked by absent production SQLite and authority.

Standard package prompt:

```sh
pnpm runtime:phase-f3 -- --function formal_scoring --fixture --scenario initial
```

Direct entrypoint:

```sh
python3 -B tools/phase-f3/runtime_entrypoint.py --function <function> --fixture --scenario <scenario>
```

## Final normal workflow remediation

**NORMAL_WORKFLOW_TECHNICAL_PASS_RUNTIME_GATED**

The normal `skills/vn30-rollout-orchestrator/scripts/runtime.py` entrypoint now exposes `execute-runtime` and routes isolated calls to the standalone executable Node/tsx business bridge. It does not invoke the previous Vitest command.

Verified normal components:

- `runtime.py` → registry/control/Handoff
- `runtime.py execute-runtime` → `tools/phase-f3/runtime_entrypoint.py`
- `runtime_entrypoint.py` → `runtime_bridge.mjs`
- `runtime_bridge.mjs` → `tsx` → existing `ScoringEngine`, `DecisionEngine`, `WorkflowEngine`, `PortfolioEngine`
- Handoff creates isolated immutable artifact/checkpoint lineage

Regression:

- 24 exact Python tests pass: goal, registry, snapshot adapter and canonical hash verification.
- 276 existing TypeScript core/F2/F3 tests pass.
- TypeScript/Prisma typecheck pass.
- Six normal runtime functions pass isolated dispatch.
- Normal unchanged successor: 23 reused, 0 rubric calls.

The normal MBB goal reached inventory and stopped exactly at missing `MBB_WR01_SUCCESSOR_REVIEW_PACKET.json`. ACB remained closed and unchanged.

## Remaining exact dependencies

- Production SQLite not present in this Windows workspace.
- ACB formal scoring/ranking/investment actionability remains unauthorized.
- Post-trade reconciliation requires actual broker fill and ledger evidence.
- Owner approval is required only for production dispatch, publication, or trading authority.

## Final runtime safety closure · 17/12/2026

All direct target writes, unlink-before-replace and copy-to-target fallbacks were removed from [common.py](/D:/Working/VN_30_Investment/tools/maintenance/common.py). Publication uses same-directory temp, fsync and `os.replace` with bounded retry and immutable conflict checks.

Verified by 35 focused Python tests and 8 bridge Vitest tests. Normal ACB lifecycle status remains read-only CLOSED; delegation auto remains blocked by missing operator store. Production SQLite remains absent.

## ACB closed-lifecycle execution · 16/12/2026

Executed with the repository VN30 rollout contracts:

- Bank-readiness read-only preparation for ACB / 2026-11-30: COMPLETED.
- Lifecycle status with `--delegation auto --dry-run`: READ_ONLY and indexed lifecycle `CLOSED`.
- Indexed scorecard: `acb-company-2026-11-30-cd27478be33df642`
- Scorecard hash: `a817615b361b2e4143a013f8600383f0ad4243441015a8781f2ed36256e6b996`
- Publication hash: `d115ae8ad3b81a802cbfce6e22c17d59895d35cb9484861e5b00dfa69b627064`
- Goal close attempt: BLOCKED — `GOAL_MODE_USES_REGISTERED_ADAPTERS_ONLY`; delegation auto must not be passed to goal close.
- Exact replay attempt: BLOCKED — `unable to open database file` because `data/vn30.sqlite` is absent in this Windows workspace.
- No live scoring, publication, redeployment or investment actionability was invoked.

Exact production/replay dependency:

- Reuse or restore a retained read-only production SQLite copy at the registered destination before replay.
- Exact replay does not grant formal scoring, ranking or investment actionability.

## Production-readiness manifest · 17/12/2026

The current preflight below supersedes earlier environment observations of absent SQLite; those observations remain historical. Read-only preflight at revision `a3fe6de6c072f57081bd7463e88dac8b54b5e990` verified SQLite with `mode=ro`, `query_only=ON`, integrity `ok`, 63 tables and identical before/after SHA-256 `f21dc38e9db7424ec39db51bb463de3d11cc60cd64fe4729321fbde323c40883`. The exact MBB successor packet is absent; operator store, delegation executor and `DATABASE_URL` are not configured. ACB/FPT replay and MBB goal results below are retained prior-run results, not rerun by this preflight. No scoring, goal execution, publication or trading was performed.

## Real pilot acceptance · 17/12/2026

**REAL_WORKFLOW_PILOT_ACCEPTANCE**

| Check | Result |
|---|---|
| Git revision | `a3fe6de6c072f57081bd7463e88dac8b54b5e990` |
| Worktree | Migration branch, dirty; no production mutation |
| Production SQLite | Present; SHA-256 `f21dc38e9db7424ec39db51bb463de3d11cc60cd64fe4729321fbde323c40883`; integrity `ok`; 63 tables |
| Operator store | Not configured |
| Delegation | `delegation auto` resolves to operator unavailable |
| ACB replay | Blocked by source/artifact path drift, not database integrity |
| MBB goal | Reached inventory; blocked by missing successor review packet |
| FPT replay | Blocked by company database scope |
| Atomic publication | 35/35 focused safety/goal suites pass plus 8 bridge Vitest pass |
| Typecheck | PASS |

Recommended pilot: MBB 2026-11-30, after the successor packet and exact independent disposition are supplied.

No pilot was promoted to live scoring or publication.

### Source and environment

| Item | Classification | Current state | Required action |
|---|---|---|---|
| Git revision | REQUIRED | `a3fe6de6c072f57081bd7463e88dac8b54b5e990` | Pin this revision or an exact reviewed successor; preserve historical commits. |
| Worktree | REQUIRED | Dirty branch `agent-architecture-migration` | Archive the current patch separately; do not silently reset or discard local changes. |
| Python | REQUIRED | Windows Python 3.13.14 | Set `PYTHONUTF8=1` or use the verified absolute interpreter. |
| Node.js | REQUIRED | 22.23.4 | Keep within package `>=22.23.2 <23`. |
| pnpm | REQUIRED | 10.34.5 | Use lockfile and package dependencies. |
| `tsx` | REQUIRED | `^4.23.16`, runtime dependency | Install from `pnpm-lock.yaml`; do not use it as test-only evidence. |
| `tzdata` | REQUIRED for Python timezone suite | Python package present | Preserve for `Asia/Ho_Chi_Minh` ZoneInfo. |
| SQLite | REQUIRED for production replay | Present; integrity `ok`; 63 tables; SHA-256 `f21dc38e9db7424ec39db51bb463de3d11cc60cd64fe4729321fbde323c40883` | Preserve the verified database; presence/integrity does not establish ticker-scoped replay or execution authority. No restore is currently required. |
| `DATABASE_URL` | OPTIONAL if default | Not configured | Production default is `file:D:/Working/VN_30_Investment/data/vn30.sqlite`; isolated tests must use temporary databases only. |
| Operator store | REQUIRED for delegation | `VN30_OPERATOR_STORE` absent | Provision a private directory with `owner-public.pem`, signed records and revocations. |
| Delegation executor | REQUIRED for delegation | `VN30_DELEGATION_EXECUTOR` absent | Configure an approved registered executor identifier. |
| Owner trust variables | Ticker/workflow-specific | Not configured | `VN30_OWNER_PUBLIC_KEY`, its SHA-256, shared trust registry and registry SHA-256 are needed only for governed shared production. |
| OpenSSL | Optional for signing host | Not repository-managed | Required only on the independent signing host, not for read-only replay. |

### Retained source requirements

Required for ACB replay:

- Lifecycle index `docs/fundamental-data-engine/vn30-research-consolidation/VN30_TICKER_LIFECYCLE_INDEX.json`
- ACB closure/report, scorecard receipt, publication receipt, governance and evidence pins listed by that index
- CA03 approval and publication/replay evidence

Required for MBB pilot:

- `outputs/vn30-rollout/acceptance/mbb-2026-11-30/MBB_WR01_SUCCESSOR_REVIEW_PACKET.json`
- SHA-256 `e670bd3160e8b94e9ed10cce6ad21f29e5801eba5e80f2b04823c413dec0996a`
- Independent reviewer disposition and formal authorization required by the successor packet

The MBB packet is currently absent. It must not be recreated or inferred.

Protected closed lifecycles:

- ACB 2026-11-30: CLOSED / Company Assessment only
- FPT 2026-11-13: CLOSED
- VNM and TCB entries remain historical replay-only

### Safe synchronization from the original environment

1. Synchronize source with the exact Git revision and the reviewed patch set; do not copy the repository’s private data or credentials.
2. Preserve the currently verified `data/vn30.sqlite`. If a replacement is subsequently required, restore only from an owner-provided backup: copy atomically to an isolated staging path, verify SHA-256 against the source receipt and open read-only before adoption.
3. Restore the operator store separately with no private signing key: owner public key and signed delegation/revocation JSON. Private signing keys remain on the signing host.
4. Verify CRLF-sensitive text by Git blob SHA-256 or the approved canonical Git-text contract. Reject actual content changes and all sealed/binary artifacts unless their exact hash matches.
5. Preserve ACB/FPT/TCB historical receipts and replay assets by existing exact pins. Re-run read-only replay only after database and source hashes pass.

### Recommended pilot

**MBB 2026-11-30**, conditional recommendation.

It is the unfinished bank goal with a normal lifecycle/admission path and isolated research adapter. It is not currently eligible for execution: the successor review packet is missing and independent disposition/formal authority are unresolved.

Pilot prerequisites:

- restore exact MBB successor packet and verify SHA-256;
- provision an isolated operator store and executor for `delegation auto`;
- use an isolated temporary SQLite database;
- provide a signed independent disposition if required by the packet;
- keep formal scoring, ranking, investment actionability and publication blocked until separate approval.

ACB is not recommended for pilot reopening: it is already closed and the scope is Company Assessment only.

### Normal pilot workflow

Use the existing lifecycle CLI:

```sh
python3 -B -m tools.scoring.vn30_lifecycle \
  --ticker MBB --cutoff 2026-11-30 \
  --universe-version effective --mode goal \
  --target-stage close --delegation auto \
  --store C:\Temp\vn30-mbb-pilot
```

On Windows, use the resolved Python 3.13 executable or `PYTHONUTF8=1`; no test-runner command may replace this workflow.

### Pilot performance measurement

Measure only isolated service execution:

- rubric evaluations and reused rubric results;
- agent calls and skill loads;
- artifact reads and repeated operations;
- context bytes;
- wall-clock time;
- checkpoint/restart counts;
- Owner interruption count;
- actual model tokens if telemetry is available.

Do not report context bytes as model tokens. The production database integrity preflight passes; no production benchmark or full acceptance is valid until the exact snapshot, source-scope and authority gates pass.
