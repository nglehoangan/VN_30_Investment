# ACB technical readiness

**Production build NO_GO.** The maintenance item `ACB-FINAL-RESEARCH-TYPECHECK` remains open.

| Original diagnostic | Result | Impact |
|---|---|---|
| `app/server/acb-bank-admission.ts:73:40` TS2345 | Reproduced. Clock returns string where `Instant` is required. | BANK admission and production typecheck. |
| `app/server/acb-bank-admission.ts:97:14` TS2322 | Reproduced. Recorded timestamp is string where `Instant` is required. | BANK admission and production typecheck. |
| Debt-metric proposal test TS2307 | Resolved by restoring original module bytes. | Legacy test and repository-wide typechecking. |
| HPG governance closure test TS2307 | Resolved by restoring original module, declaration and Python review helper. | Legacy test and repository-wide typechecking. |
| TCX targeted test TS2307 | Resolved by restoring original module and declaration. | Legacy test and repository-wide typechecking. |

The historical BANK adapter still matches approved SHA-256 `3a9649a5f3667d7196688d0c655fc4d642b9067563aba2c53c0cdc20be45adbd`. The remaining fix requires a compatible successor composition using the repository's validated `Instant` constructor at ingestion and a typed `Clock`. Global compile readiness additionally needs a governed way to keep the historical bytes available to hash-pinned consumers while removing the historical adapter from the active typed import graph. No casts, disabled checks or test removals were used. The restored `scripts/database.mjs` supplies the original generation entry point.

| Command or probe | Actual result |
|---|---|
| `node node_modules/typescript/bin/tsc --noEmit --pretty false` | Five baseline diagnostics reproduced. After restoration, the two diagnostics above remained. |
| `pnpm typecheck` | Failed during its database generation step. On shell-default Node 22.12.0 it reported the unsupported TypeScript extension. |
| `pnpm build` | Initially failed on missing `scripts/database.mjs`. With the restored entry point and supported Node 22.23.2, exited 1 at Prisma generation. The wrapper emitted no underlying Prisma diagnostic. |
| Direct Next build with generated client and Node 22.23.2 | Compiled successfully, then failed TypeScript on the same two BANK adapter diagnostics. |
| TypeScript Node-environment Vitest, six targeted suites | 78 passed, 6 skipped. Suites cover retained ACB rubric replay, public information and reasoned economic judgment, legacy debt metric, HPG governance and TCX restoration. |
| TypeScript standing authority and observation integration suites | Both failed to load because the installed test environment cannot resolve `server-only`. Their automated admission assertions remain unverified. |
| Python Company Assessment and release suites | 7 passed. Includes review compatibility, isolation and release checks within the existing suite scope. |
| Python ACB/FPT historical preservation tests | 2 passed, including all 25 FPT pins and exact DB readback. |
| ACB actual Prepare twice | Read-only rehearsal output byte-identical. Formal binding remains blocked. |
| ACB materialize and publish on disposable SQLite copy | Rejected by the actual release registry. Disposable database unchanged. |
| Live SQLite `PRAGMA integrity_check` | `ok`. Existing catalog and score identities preserved. |

```sh
NODE_OPTIONS=--experimental-sqlite node node_modules/vitest/vitest.mjs run --environment node tests/integration/acb-r1-rubric-replay.test.ts tests/unit/public-information-assessment.test.ts tests/unit/reasoned-economic-judgment.test.ts tests/unit/debt-metric-contract-proposal.test.ts tests/unit/di-governance-closure.test.ts tests/unit/tcx-ket-vang-targeted.test.ts
NODE_OPTIONS=--experimental-sqlite node node_modules/vitest/vitest.mjs run --environment node tests/integration/standing-authority-version.test.ts tests/integration/cafef-standing-ingest.test.ts
python3 -B -m unittest discover -s tests/unit -p 'test_vn30_company_assessment*.py'
python3 -B -m unittest discover -s tests/unit -p 'test_acb_reasoned_preservation.py'
```

Actual successor registration, positive materialization, catalog supersession and production browser checks still need an admitted dataset and a registered, authorized BANK release. Existing FPT and ACB V4 catalog checks passed within the unchanged live database.
