# Sequential Mac and Windows research handoff

**CROSS_MACHINE_RESUME_IMPLEMENTATION_PASS_PLATFORM_ACCEPTANCE_PENDING**

Reviewed on macOS against main at `af0e1f8403d22ace382408c20d6c389831311202` with the implementation subsequently recorded in `1bab2aad5fbb2f9107e7ba36c6e7094b069bcfc2`. The source checkpoint removes the tracked discovery link while preserving the tested runtime bytes. Actual Windows process, filesystem and two-machine acceptance remain pending. The Owner is responsible for maintaining a single live copy and communicating the current manifest digest independently of the transport medium.

**CROSS_AI_PROVIDER_IMPLEMENTATION_PASS_ACCEPTANCE_PENDING**

For a provider switch, read [Provider setup and acceptance](#provider-setup-and-acceptance) before following the transport commands.

## Operating limits

- Only an existing, dedicated single-ticker, single-job retrospective research queue is eligible. The transfer moves one queue, its attempts and its dependency closure. A completed predecessor may be reused without reopening it. Stop if the store also serves unrelated active jobs.
- Eligible Windows work includes isolated intake, market readiness, evidence, company assessment and incremental research handoffs, incremental rubric callbacks, and prospective native financial research with a pinned bundle. Existing handoff and incremental adapters must already be installed and trusted. Only native financial research has the new direct CLI resume command. No generic callback dispatch or substitute assessor is installed.
- Excluded are publication hygiene dispatch, registered WR01 grants or signed host-bound acceptance, personal owner operations, goal journals, formal admission, formal scoring, ranking, investment actions, ledger changes, deployment and publication. The transfer does not enroll a Windows operator. Keep the existing authorized Mac as the only production SQLite writer. Never copy or open a production database for this procedure. Git tracks a historical database file in this project, so use pre-existing isolated source checkouts and a source-only patch. Do not use a whole-repository archive.
- Code hash pins remain exact. A historical grant bound to previous worker or controller bytes cannot be used to authorize changed code. Keep original approved versions and receipts on the original host. This checkpoint does not requalify any release, scoring method or worker registration.
- Both machines require the same Git revision and working source bytes, UTF-8, Python with Asia/Ho_Chi_Minh timezone data, project Node and locked dependencies. Use short Windows paths, no checkout conversion and no links, junctions or hardlinks in payloads. The manifest compares actual tracked source bytes under tools, skills, config and src plus package and lock files. An LF-normalized source pin is not a substitute for a byte-identical package.

## What is checked

The existing rollout lock serializes local work. Transfer preparation also requires an explicit Owner assertion of source shutdown and reconciliation. The source becomes parked before the manifest is released. The destination must be new and accepts only a package with the expected host, ticker, independently supplied SHA-256, source identity and valid dependency graph. Incoming stores are restricted to that queue. Reverse acceptance checks the previous parked manifest, prior immutable files, operation and attempt continuity. Never delete parking markers to force a retry, merge branches of a store or resume a package directory directly. An interrupted installation remains pending. Inspect failures and retry acceptance into a fresh directory only after confirming no other copy is active.

A manifest is an integrity record. It cannot revoke an offline copy or prove the other machine is powered down. Never distribute an accepted package to multiple destinations. If ownership, a child process or an external effect is uncertain, stop and reconcile before supplying any Owner flag. If a package is lost after parking, preserve the store and parking record for reconciliation.

The byte-preserving package contains `MANIFEST.json`, `store/queue-*/PLAN.json`, dependent `store/executions/<ticker>/<executionId>/{REQUEST,STATE}.json`, attempt starts, checkpoints and results, referenced `store/handoff-v1/art-*.json` and `store/research-successor-v1/art-*.json`, and the resolved `evidence/<repository-relative-path>` files. The manifest includes execution and operation identities, cutoff, pinned universe, revision, state and checkpoint hashes, dependency IDs and each file's size and SHA-256. Only approved research locations and file types are eligible. For hash-only inputs supply one repeated `--evidence` option per referenced repository-relative file. Missing, conflicting or unsupported inputs stop the transfer. Do not use arbitrary confidential documents as evidence. Content checks are not a general-purpose secret scanner.

Local locks, temporary files, credentials, operator keys, enrollment state and SQLite are outside the file inventory. Approval paths are never rewritten. Missing research data under data or outputs can be installed explicitly with exclusive creation. Existing conflicts are never overwritten. Missing documentation must be restored separately from its approved source.

## Commands

Run from the repository root. Examples use a trusted encrypted removable device mounted at `/Volumes/VN30` on Mac and `E:\` on Windows. Use a new exchange directory per hop. Replace the indicated values with one actual eligible queue. Stop on any nonzero exit, any identity mismatch, or any unconfirmed Owner assertion. No example authorizes production execution.

### 1. Align source without moving production data

Use an existing isolated Windows research checkout with LF source files and the project dependencies. Keep the production database and operator configuration inaccessible. The repository historically tracks data/vn30.sqlite. Never clone the production database into the research environment or use it as a transfer input. The following fast-forward is for a clean checkout on main at the baseline or the implementation commit. Stop on local changes, an unrelated revision or an unexpected data change. A clean checkout of the final checkpoint needs no patch. Compare its full HEAD with the Owner-confirmed Mac SHA before any execution. An execution packaged on an earlier HEAD must remain under its original revision. Do not rehash a parked package.

```powershell
$ErrorActionPreference = 'Stop'
if ((git branch --show-current) -ne 'main' -or (git status --porcelain)) { throw 'Check branch and worktree' }
git -c core.autocrlf=false fetch origin main
if ($LASTEXITCODE) { throw 'Fetch failed' }
git diff --quiet HEAD origin/main -- data outputs
if ($LASTEXITCODE) { throw 'Review data changes before updating' }
git -c core.autocrlf=false merge --ff-only origin/main
if ($LASTEXITCODE) { throw 'Fast-forward failed' }
git rev-parse HEAD
$env:PYTHONUTF8 = '1'
if ($env:VN30_OPERATOR_STORE -or $env:VN30_DELEGATION_EXECUTOR -or $env:DATABASE_URL) { throw 'Use a clean research shell' }
python -B -c "from zoneinfo import ZoneInfo; from pathlib import Path; from tools.maintenance.campaign_retention import _revision; print(ZoneInfo('Asia/Ho_Chi_Minh')); r=_revision(Path.cwd()); print(r); assert r['sourceHash']=='3a6fc0b5776d137bdb4aa6f85aa2e32308a83d67262346a0da699d5fd19440f6'"
if ($LASTEXITCODE) { throw 'Stop on missing dependencies or source drift' }
node --version
pnpm --version
```

Require Node >=22.23.2 and <23, pnpm 10.34.5 and the locked dependencies. In an isolated source checkout install missing packages with `pnpm install --frozen-lockfile`. Use the discovery instructions below. The sourceHash covers runtime files. Compare HEAD separately for documentation and tests.

### PDF reference disposition

Keep `skills/read-pdf-json-first/SKILL.md` at SHA-256 `6406399019cdd387dd3a741ad8ccc6bd009bcd45bb16fd28795a4bdc1379b854`. No revision is needed for retained JSON lookup. Use the existing `pdf` wrapper with RETAINED_JSON_FIRST. Match ticker, document, period, scope, revision, source hash and page lineage in the retained statements, notes and supplements before reuse. The wrapper produces a PDF_REFERENCE and cannot authorize extraction or admission.

The retired `scripts/lib/manual_display.py` and `scripts/process-b6-supplemental-pdfs.py` are historical references. No qualified current replacement was found for direct page and box extraction or supplemental variant assembly. The rebuild validator `scripts/verify-vn30-rebuilt.py` is also absent. The root scripts cleanup is recorded at `91267322`. If retained evidence is insufficient, stop that operation pending a qualified extractor, variant writer and validator for the original schema and lineage. Scanned material also needs a qualified OCR path. Neither a download helper nor a standalone PDF library satisfies this contract. Keep signed skill and worker pins unchanged.

### 2. Mac to Windows

Stop the originating worker and its children. Confirm the last operation did not leave an unaccounted external effect. Use the actual absolute store under the system temporary root or a direct child of `outputs/vn30-rollout/acceptance`. Keep the parked store for the return hop.

```zsh
CLI=skills/vn30-rollout-orchestrator/scripts/runtime.py
TICKER='<ticker>'
VERSION='<exact-universe-version>'
QUEUE='queue-<24-hex>'
SOURCE='<absolute-dedicated-store>'
OUT="$(cd "$(mktemp -d)" && pwd -P)/mac-out"
python3 -B "$CLI" status --store "$SOURCE" --queue-id "$QUEUE" --universe-version "$VERSION"
python3 -B "$CLI" transfer-prepare --ticker "$TICKER" --store "$SOURCE" --universe-version "$VERSION" --queue-id "$QUEUE" --package "$OUT" --owner-stopped-and-reconciled
python3 -B -c 'import shutil,sys; shutil.copytree(sys.argv[1],sys.argv[2])' "$OUT" /Volumes/VN30/mac-out
```

Append `--evidence data/market-history/cafef/<ticker>.json` or other specific hash-only evidence to **transfer-prepare** when required. Do not add unrelated files. Record the returned manifestSha256, executionId and stateHash in the Owner's independent handoff channel. Transfer the device only after seeing SOURCE_PARKED.

On Windows use the same ticker, version and queue. Validate before accepting. Use a protected fresh store and retain it until the next handoff finishes.

```powershell
$cli = 'skills/vn30-rollout-orchestrator/scripts/runtime.py'
$ticker = '<ticker>'
$version = '<exact-universe-version>'
$queue = 'queue-<24-hex>'
$hash = '<Owner-confirmed-Mac-manifestSha256>'
$package = Join-Path $env:TEMP 'vn30-mac-in'
$store = Join-Path $env:TEMP 'vn30-windows-active'
python -B -c "import shutil,sys; shutil.copytree(sys.argv[1],sys.argv[2])" E:\mac-out $package
if ($LASTEXITCODE) { throw 'Copy failed' }
python -B $cli transfer-verify --ticker $ticker --package $package --manifest-sha256 $hash
if ($LASTEXITCODE) { throw 'Verification failed' }
python -B $cli transfer-accept --ticker $ticker --package $package --manifest-sha256 $hash --store $store --owner-accepts-sole-execution --install-missing-evidence
if ($LASTEXITCODE) { throw 'Acceptance failed' }
python -B $cli status --store $store --queue-id $queue --universe-version $version
```

For an interrupted native financial reporting queue only, reconcile effects and compare the current state hash with the accepted transfer. Only use a newer state hash after reconciling a subsequent local interruption.

```powershell
$state = '<reconciled-stateHash>'
python -B $cli resume-financial --ticker $ticker --store $store --universe-version $version --manifest-sha256 $hash --reconciled-state $state
```

For an existing handoff host, reissue `Handoff(destination, version).wrap(original_envelope, approved_adapter)` with the exact original request and matching checkpoint. For an incremental host, use its original trusted `IncrementalRunner` configured with the destination store and identical adapter hash. Read the accepted job’s REQUEST.json request.parameters. Load the snapshot object with `snapshot = read(runner.path(params["snapshot"]))` and require `"art-" + digest(snapshot) == params["snapshot"]` before calling `runner.run(snapshot, prior=params["prior"])`. Compare the resulting execution ID with the original. Do not substitute fixture callbacks. No standalone live incremental adapter is registered by this change.

### 3. Windows to Mac

After a safe Windows stop and reconciliation, reverse the direction. Do not mix files into the old Mac store.

```powershell
$back = Join-Path $env:TEMP 'vn30-windows-out'
python -B $cli status --store $store --queue-id $queue --universe-version $version
python -B $cli transfer-prepare --ticker $ticker --store $store --queue-id $queue --universe-version $version --package $back --owner-stopped-and-reconciled
if ($LASTEXITCODE) { throw 'Windows source did not park' }
python -B -c "import shutil,sys; shutil.copytree(sys.argv[1],sys.argv[2])" $back E:\windows-out
```

On Mac retain the variables from step 2. Supply the new Windows digest independently. For every return to a previously parked host, specify its most recent parked store.

```zsh
BACKHASH='<Owner-confirmed-Windows-manifestSha256>'
IN="$(cd "$(mktemp -d)" && pwd -P)/windows-in"
RETURNED="$(cd "$(mktemp -d)" && pwd -P)/mac-active"
python3 -B -c 'import shutil,sys; shutil.copytree(sys.argv[1],sys.argv[2])' /Volumes/VN30/windows-out "$IN"
python3 -B "$CLI" transfer-verify --ticker "$TICKER" --package "$IN" --manifest-sha256 "$BACKHASH" --previous-store "$SOURCE"
python3 -B "$CLI" transfer-accept --ticker "$TICKER" --package "$IN" --manifest-sha256 "$BACKHASH" --previous-store "$SOURCE" --store "$RETURNED" --owner-accepts-sole-execution --install-missing-evidence
python3 -B "$CLI" status --store "$RETURNED" --queue-id "$QUEUE" --universe-version "$VERSION"
```

If the returned financial queue is still incomplete and the effects have been reconciled, run the following. A completed queue needs readback only.

```zsh
STATE='<reconciled-return-stateHash>'
python3 -B "$CLI" resume-financial --ticker "$TICKER" --store "$RETURNED" --universe-version "$VERSION" --manifest-sha256 "$BACKHASH" --reconciled-state "$STATE"
```

## Acceptance evidence

The Mac production database passed read-only immutable integrity verification. Its SHA-256 remained `f21dc38e9db7424ec39db51bb463de3d11cc60cd64fe4729321fbde323c40883`. MBB remains PRODUCTION_CLOSED. Older financial checkpoints without complete dependency bindings and assessment results cannot establish safe reuse. Keep them on the original host for reconciliation. Never edit their hashes or receipts.

Reproduce the isolated macOS checks with the supported Node runtime on PATH.

```zsh
PYTHONPATH=tests/unit python3 -B -m unittest tests.unit.test_single_ticker_rollout tests.unit.test_agent_handoff tests.unit.test_agent_registry tests.unit.test_approved_snapshot_adapter tests.unit.test_skill_wrappers tests.unit.test_incremental_successor tests.unit.test_atomic_json_safety tests.unit.test_canonical_hash_verification tests.unit.test_vn30_goal tests.unit.test_annual_reassessment tests.unit.test_vn30_delegation_operator tests.unit.test_vn30_delegation_discovery tests.unit.test_vn30_company_assessment_release tests.unit.test_vn30_wr01_native tests.unit.test_vn30_wr01_campaign tests.unit.test_vn30_campaign_review
```


The macOS tests used isolated temporary directories and simulated the receiving platform identity. Windows API execution is outstanding. Python ran 290 targeted tests, 288 passed and two Windows-only checks skipped. The old campaign fixture failed with FR_EXECUTION_RECEIPT_REQUIRED on an isolated baseline checkout. Its updated test obtains the prerequisite from the existing isolated financial reporting coordinator. No gate was removed.

| XM | Result on Mac | Remaining platform check |
|---|---|---|
| 01 | Source revision and working byte drift rejected | Match Windows checkout bytes |
| 02 | Same operation and execution ID at new root | Real Mac to Windows hop |
| 03 | Recursive artifact and evidence hashes verified | Verify actual transport |
| 04 | Two affected rubrics finished before interruption, only two more on resume, 19 reused | Repeat with approved host |
| 05 | Reverse transfer retained scorecard with zero callbacks | Return from real Windows |
| 06 | Digest mismatch, altered evidence and divergent parked state rejected | Repeat on destination |
| 07 | CRLF conversion rejected, immutable binary bytes preserved | Confirm Windows checkout and copy |
| 08 | Killed process released the native lock | Windows lock and replacement |
| 09 | Local contention and parked source blocked | Owner-enforced single active copy only |
| 10 | Repeated interruption, disk failure, restart readback and idempotent retry passed | Windows hard interruption |
| 11 | POSIX worker, timeout and failure handling passed | Windows suspended launch, Job Object, parent death and native Node tests |
| 12 | Wrong host, changed state, secret fields and non-queue operations rejected | Verify original host trust independently |
| 13 | Transfer has no database service, disposable database scope tests passed | Windows research without production SQLite |
| 14 | Disposable release rollback, resume and duplicate prevention passed | Production remains Mac-only |
| 15 | Immutable SQLite check and unchanged historical files | Recheck after approved pilot |

Run the following on Windows from the prepared isolated source checkout before a real handoff. Use the project-supported Node runtime. The company publication tests remain Mac-side and use disposable database clones.

```powershell
$env:PYTHONPATH = 'tests/unit;skills/vn30-rollout-orchestrator/scripts'
python -B -m unittest tests.unit.test_agent_registry.RegistryTests.test_shared_skill_discovery_contract tests.unit.test_single_ticker_rollout.SequentialTransferTests tests.unit.test_incremental_successor.IncrementalTransferTests tests.unit.test_atomic_json_safety tests.unit.test_canonical_hash_verification tests.unit.test_vn30_wr01_native.EvidenceExpiryTests tests.unit.test_vn30_wr01_native.NativeGrowthTests.test_bounded_growth_fallback_zero_and_unqualified_gap tests.unit.test_vn30_wr01_campaign
if ($LASTEXITCODE) { throw 'Windows checks failed' }
```

Require successful Windows native execution, parent-death containment and both real transfer directions before claiming platform acceptance. The deferred 41 architecture findings and existing production gates remain unchanged.

## Provider setup and acceptance

### Discovery

Keep all 11 authoritative definitions under `skills/<name>/SKILL.md`. The Mac checkout now has a local directory symlink `.agents/skills -> ../skills`. The discovery link is ignored by Git. An existing Mac checkout updating from the tracked-link revision may need to recreate it once after fast-forward. In a new Mac checkout, use the following once, only if the path is absent.

```zsh
mkdir -p .agents
test ! -e .agents/skills && test ! -L .agents/skills && ln -s ../skills .agents/skills
readlink .agents/skills
codex --version
```

Start a fresh Codex session at the repository root. Inspect the skill picker and confirm the canonical paths. Actual Codex CLI 0.176.0-alpha.10 app-server `skills/list` with forceReload, a fresh CODEX_HOME and this checkout returned 11 matching enabled paths and zero errors. This exercised discovery without starting a model turn. [Codex skill locations and links](https://developers.openai.com/codex/skills/).

On Windows choose one discovery mechanism. For [Copilot CLI](https://docs.github.com/en/copilot/reference/copilot-cli-reference/cli-command-reference) use a dedicated PowerShell session in the repository root. Do not combine the custom path and a junction. Use an isolated account without production credentials or access to the production volume.

```powershell
$env:PYTHONUTF8 = '1'
if ($env:VN30_OPERATOR_STORE -or $env:VN30_DELEGATION_EXECUTOR -or $env:DATABASE_URL) { throw 'Use a clean research shell' }
$env:COPILOT_SKILLS_DIRS = (Resolve-Path .\skills).Path
copilot --version
copilot
```

Inside Copilot run `/skills list` and check the 11 names below, each once. Check the selected source path and reject personal overrides. See [GitHub skill discovery](https://docs.github.com/en/copilot/how-tos/copilot-cli/customize-copilot/add-skills).

For [VS Code Agent Mode](https://code.visualstudio.com/docs/agents/reference/agent-skills-reference), use the native project directory with a local junction to the same library. This is also a fallback for CLI clients without custom search paths. Run in a fresh shell without COPILOT_SKILLS_DIRS. Do not replace an existing directory. Inspect it first if present.

```powershell
if (Test-Path .agents\skills) { throw 'Inspect existing discovery root' }
New-Item -ItemType Directory -Force .agents | Out-Null
New-Item -ItemType Junction -Path .agents\skills -Target (Resolve-Path .\skills).Path
Get-Item .agents\skills | Select-Object LinkType,Target
code .
```

Use the workspace skill picker or slash completion. Verify the actual client follows the junction before use. Avoid deprecated [custom skill locations](https://code.visualstudio.com/docs/agent-customization/migrate-customizations). Never stage a junction, its contents or local enrollment files. Failure to discover a skill blocks client acceptance. Reading the canonical file manually can diagnose a path issue. No duplicate definitions, custom agent files, MCP server or Copilot instruction fork are required.

### Complete registry and skill matrix

All named skills below passed Codex discovery and static Copilot name, description and directory checks. Actual Copilot discovery and execution are pending for every row. The registry defines nine agent names and twelve functions. The ten skill wrappers include supporting routes that do not independently qualify for cross-host dispatch. Only the first five non-publication function routes can qualify for a research handoff. Registry validation, purpose, input pins, approvals and installed adapter checks still apply.

| Registry agent | Function or wrapper route | Authoritative skill | Transfer limit |
|---|---|---|---|
| vn30-intake-agent | intake | vn30-rollout-orchestrator | Pinned identity and coordination |
| vn30-data-readiness-agent | data_readiness (market alias) | vn30-market-price-corporate-actions | Retained research only |
| vn30-evidence-agent | evidence | vn30-evidence-coverage-closure | Verified evidence review |
| vn30-assessment-agent | company_assessment | equity-s1-s5-assessment | Research proposal or bound native FR |
| vn30-scoring-agent | incremental_scoring | vn30-incremental-scoring | Verified research snapshot, matching adapter |
| vn30-publication-agent | publication | vn30-scoring-publication-hygiene | Read instructions only on Windows, production stays on authorized Mac |
| vn30-evidence-agent | external | vn30-external-research-evidence | Supporting wrapper, reference-only in registry |
| vn30-assessment-agent | structural | vn30-structural-nr-remediation | Supporting wrapper, reference-only in registry |
| vn30-evidence-agent | pdf | read-pdf-json-first | Existing JSON first, extraction separately gated |
| vn30-data-readiness-agent | cafef | fetch-cafef-price-history | Acquisition requires network and curl, no automatic fetch |
| vn30-data-readiness-agent | vietstock | fetch-vietstock-dividend-pdfs | Acquisition requires network and curl, no cookies transferred |
| vn30-scoring-agent | formal_scoring | None | Planned, no dispatch |
| vn30-ranking-agent | ranking | None | Planned, no dispatch |
| vn30-decision-agent | decision | None | Planned, no dispatch |
| vn30-portfolio-agent | portfolio_review, dca_review, post_trade_reconciliation | None | All planned, no dispatch |

### Provider boundaries

- Only equity-s1-s5-assessment, vn30-market-price-corporate-actions and vn30-rollout-orchestrator have agents/openai.yaml. Display strings and dollar-name prompts are Codex UI metadata. Ignore the orchestrator's automatic delegation suggestion during transfer. The equity contract and orchestrator queue-contract references also contain dollar-name examples. Read AGENTS.md, the selected SKILL.md, linked instructions and config/vn30-agent-registry.json explicitly in a fresh session. Use the registered control.Rollout, Handoff.wrap and IncrementalRunner services. The portable routes require a terminal, filesystem access, Git and existing project dependencies. They require no Codex tool API, subagent API, MCP or chat transcript. Shell permission is separate from business authority.
- Under tools/scoring, vn30_lifecycle.py emits vn30-codex-handoff-v1, vn30_research_worker.py selects vn30-codex-research 1.0 and vn30_research_readiness.py labels its availability. The queue contract's same-session WR01 handoff remains restricted. vn30_goal.py binds Codex and ChatGPT CIO roles. tcb_personal_mac_lifecycle.py binds Codex explicitly. isolated/wp5-v30/qualify_release.py references an absolute .codex attachment. Leave these paths, reviewer identities and signed subjects on the original host. No automatic reviewer substitution or self-approval.
- vn30_delegation_discovery.discover and delegated_approval.resolve_delegated enforce exact executor strings. The signed contract does not independently authenticate the AI product behind a shell. Never relabel Copilot as Codex, copy VN30_OPERATOR_STORE, reuse VN30_DELEGATION_EXECUTOR or infer a grant from a matching display name. No live grant was inspected or issued. Treat uncertain identities as unauthorized and stop before delegated work. Keep production inaccessible to the Windows account. Research transfer grants no permissions, even on return.

### Standard prompts and two-way acceptance

**Codex on Mac**

> Use $vn30-rollout-orchestrator. Read AGENTS.md, the skill and central registry. For ticker <T>, cutoff <D>, universe <V>, queue <Q>, store <S>, verify execution <E> and operation <K> from disk. Retrospective research only. Report the verified checkpoint, artifact and evidence pins, review status, unresolved effects and next eligible action. Stop before handoff until the Owner confirms shutdown and reconciliation. On return verify the prior parked chain and resume only unfinished authorized work. No delegation, publication or scoring authority.

**Copilot CLI or VS Code Agent Mode on Windows**

> Use the workspace skill vn30-rollout-orchestrator from skills/vn30-rollout-orchestrator/SKILL.md. Read AGENTS.md and config/vn30-agent-registry.json. For <T>, <D>, <V>, <Q>, <E>, <K> verify package <P> against independently supplied digest <H>. Use only the accepted store <S> and pinned artifacts. Stop on mismatch, pending review, missing adapter or uncertain ownership. After explicit Owner acceptance and reconciliation resume only unfinished retrospective research. Return the same execution and operation IDs, checkpoint, rubric calls, artifact hashes and review gates. No delegate, production database, publication or new approval.

Follow steps 1–3 above in fresh sessions. The Owner supplies the actual IDs and digest independently. Compare MANIFEST.json, REQUEST.json, STATE.json, the last checkpoint and referenced artifacts before invoking the original service. Preserve methodology, graph, runner and adapter pins, fingerprints, review hashes and pending gates. Stop on drift. Never reconstruct facts from chat. For real acceptance interrupt eligible research on Mac, resume on Windows, interrupt again at a later verified checkpoint and complete on Mac. Record both client versions, discovery paths, execution and operation IDs, attempts, checkpoint hashes and unique rubric calls. Compare with an isolated uninterrupted reference. Require zero completed-rubric repeats, unchanged review decisions and no publication.

### Test interpretation

The earlier combined run included provider tests. The Windows command below the acceptance matrix targets isolated platform checks. Registry resolution and discovery schema passed for all 11 definitions. A fresh isolated Python process per receiving hop loaded the accepted queue and verified snapshot from disk without receiving the original snapshot or prior object in memory. Simulated Windows finished two remaining rubrics, reused 19 unchanged results and retained the two completed before interruption. A fresh return process made zero rubric calls. The full fixture scorecard, including result and review data, matched an independent uninterrupted run. This verifies deterministic fixture behavior only. Native FR recovery, recursive artifact integrity, consecutive failures and disposable publication idempotency passed. A temporary signed Codex fixture rejected GitHub Copilot with EXECUTOR_MISMATCH.

The incremental test, registry test and delegation discovery test are the only test files changed for this extension. No runtime, registry, methodology or skill definition changed for provider support. The CLI and VS Code Copilot extension were unavailable here. The two Windows-only checks, actual Copilot discovery, real provider-to-provider continuation and reverse continuation remain outstanding. Neither a passing schema test nor Codex discovery proves a live Copilot resume.

## Source checkpoint verification

The remote already contained the 11 implementation and test files in 1bab2aad. Their binary Git diff from af0e1f84 under skills, tools and tests has SHA-256 `f542e98c7b46753665b8edf82432b4996d62633b30f71d1682087d2536ddea1c`. The follow-up untracks the Mac link, ignores local discovery links and updates this runbook. No runtime source changed in the follow-up.

Focused verification on macOS ran 29 tests with 28 passing and one Windows atomic replacement check skipped. This covered registry validation, canonical hashes, local lease handling, interruption recovery and financial reconciliation. Codex discovered all 11 skills after untracking the link. The 11 definitions, registry and scoring methodology matched the baseline bytes. Both historical TCB patches reconstructed the same 11,295 bytes with SHA-256 `09d1e5376a2e70850686aaa3f567d4aac557610e02c1e218f10505d338de8886`. The historical report expects six Git candidates. The current check used the observed seven in memory, leaving all historical records intact. SQLite immutable integrity returned ok with the unchanged digest above. No provider simulation was repeated. Windows Copilot acceptance remains partial. The 41 deferred boundary findings and production release gates remain in force.
