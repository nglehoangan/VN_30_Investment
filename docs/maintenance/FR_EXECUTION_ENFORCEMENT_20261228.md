# VN30 financial reporting execution controls

28 December 2026 · Prospective implementation and isolated regression

## VCB failure

The [portable receipt](uto-v1/VCB_FR_PORTABLE.json) contained 23 rows at each of 27 March, 14 August, 2 November and 30 November 2026. All 92 carried NATIVE_RESEARCH_RECEIPT_PENDING_FORMAL_ADMISSION. The final OPEN weight was 100. The [bundle](uto-v1/VCB_FR_BUNDLE.json) lacked dated native inputs and an attributable analyst. FR01 produced a calendar, but the receipt check allowed an open reason to stand in for FR04 assessment. FR08 lacked a required per-gap decision. Separately, the incremental runner recorded historical candidates while deriving totals from current results alone. FR12 had no mandatory goal dependency distinguishing a structurally readable receipt from executed research.

The [later workpaper](vcb-20261130/research/fy2025-effective/WORKPAPER.json) shows why this mattered. CA-REINV scored one currently. CA-DIL and CA-PSV each retained one from the 27 March FY2025 assessment with material review pending through 30 November only. The [acceptance](vcb-20261130/research/fy2025-effective/OWNER_RESEARCH_ACCEPTANCE.json) covers 23 provisional rows, 42/100 and 100% weighted coverage for retrospective research. It establishes no point-in-time eligibility or subsequent carry.

## Executable changes

- FR01–04 and FR12 — tools/scoring/vn30_goal.py discovers retained indexes separately from authority. Prospective assessment depends on financial_execution. The existing planner selects the eligible anchor. An incomplete bound receipt can start the existing serial financial runner under matching standing authority with dated inputs. Numeric proposals generate checkpoint-specific independent review subjects. A replacement receipt needs a reviewed binding. Historical MBB replay retains its original hold.
- FR05–10 — tools/scoring/annual_reassessment.py checks accepted predecessors at each disclosure date, assesses missing and affected rows, prefers qualified current points including zero and records historical decisions on gaps. Invalidations persist. Market refresh, expiry and review requirements constrain reuse. The incremental runner now derives effective coverage and changes from reviewed results while retaining current gaps and origins.
- FR11–12 — runtime.py rechecks cached checkpoints and applicability. Strict receipt consumption reconstructs decisions and coverage from bound evidence. Queue completion records execution diagnostics only. The readiness and UTO handoff paths guard prospective dispatch. Structural inspection remains available for historical readback. The rollout skill, default prompt and lifecycle handoff describe the same automatic prerequisite.

## Validation and boundaries

136 passed, one Windows Job Object test skipped, zero failures across 12 targeted Python suites. Git whitespace validation passed with CRLF preservation. The [regression](../../tests/unit/test_fr_execution_enforcement.py) checks VCB acceptance and artifact hashes, rejects the earlier trace, and reads retained ACB 40-point provisional evidence, TCB WR01 with 14 unresolved rows and MBB bounded WP5 with three OPEN rows. These are stage-specific snapshots. Isolated tests exercise missing baseline execution, delayed acceptance, zero, invalidation, missing review, altered history and cache reuse. The VCB acceptance directory was locally present and untracked. Other checkouts need those exact artifacts.

## System Maintenance dependencies

- The VCB SG01 preflight decision pins vn30_goal.py beginning 7b47920d. The file already differed at HEAD (9a67d197). The current implementation begins 5f51fa7c. The existing decision remains unchanged and preflight reports changed pins. No dispatch under that decision.
- For future execution the existing grant must bind the disclosure index, dated source-backed analyst inputs, security and reviewer. A candidate index cannot supply those permissions. Missing sector execution, signed predecessor acceptance or applicable independent review stays an explicit dependency. This validation did not demonstrate live end-to-end standing dispatch across every sector.
- No complete new Owner decision subject was established. No accepted issuer research was rerun. Formal admission, scoring, publication, production and investment permissions remain unchanged.
