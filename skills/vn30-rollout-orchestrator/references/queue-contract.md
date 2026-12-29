# Sequential queue and recovery — v1

`Rollout(store, Universe(version), concurrency=1)` accepts only integer 1. One configured store per repository owns `.rollout.lock`; a second dispatcher is rejected while a worker holds it. Lock acquisition does not steal or remove an active lease. No parallel execution implementation exists.

`plan(requests)` validates all independent one-ticker requests before writing. A queue contains at most one job for each ticker/Skill stage; use another queue for another stage, not duplicates to bypass retry. Identical planning returns the same queue ID without resetting progress. No workers are invoked by planning.

Persistence:

```text
<store>/<queueId>/PLAN.json                         immutable ordered index
<store>/executions/<TICKER>/<executionId>/
  REQUEST.json                                    immutable exact scope
  STATE.json                                      atomic checkpoint pointer/status
  attempt-0001/START.json
  attempt-0001/checkpoint-0001.json                 immutable progress/evidence refs
  attempt-0001/RESULT.json                         immutable result/evidence/blockers
  attempt-0002/...                                 retry never overwrites attempt 1
```

`run_next(queueId, Worker(skill, callback, retry_mode))` invokes at most one pending ticker per call and waits synchronously. Different queue items cannot share an executionId/home. A trusted host supplies the callback; the CLI has no worker registry or arbitrary command execution. The callback receives a detached one-ticker envelope, stable operationKey, optional verified resume checkpoint, and a checkpoint function. It returns only ticker, executionId, status COMPLETED/BLOCKED, evidence and blockers. Any permission-escalation fields or cross-ticker result/evidence fail the attempt. Untrusted callbacks are not sandboxed Python; production hosts must enforce existing resource and authority boundaries. Do not register arbitrary client callbacks.

All result permissions are false. The host must not interpret returned evidence or a candidate reference as an approval. Idempotence for external operations is a **trusted adapter property**, never a JSON PASS flag. The adapter must bind the original input JSON/issuer metadata and pass existing economic/source validators before side effects. No live adapter is shipped here.

State transitions: PENDING → RUNNING → COMPLETED / FAILED / BLOCKED. Write RUNNING before dispatch and persist progress atomically. Ordinary failures are local and retained; independent pending tickers may continue. Explicit `retry_ticker=<one-ticker>` is required for FAILED/BLOCKED jobs. The same executionId/operationKey receives a new attempt ID. Completed retry verifies its result hash and returns it without callback or writes.

An interrupted RUNNING attempt is not presumed harmless. Auto-replay is allowed only for a trusted IDEMPOTENT adapter using the exact operation key; otherwise return RECONCILE_EXTERNAL_EFFECTS_BEFORE_RETRY without another callback. Do not delete a lock file to manufacture recovery. Existing immutable result files survive a crash between result persistence and pointer update.

Bad/missing issuer checkpoints/results/requests are INTEGRITY_BLOCKED for that issuer. Status reporting and other completed issuer artifacts remain intact; no blanket reset, rollback or invalidation. A modified queue control index or changed universe binding is a queue integrity failure and requires investigation. These filesystem receipts are workflow provenance, not cryptographic owner approval or proof of current production readiness.

`run_next` returning None means no dispatchable job, not that every job succeeded. Inspect status and preserve unresolved FAILED/BLOCKED/INTEGRITY_BLOCKED outcomes. A worker for another Skill stage is rejected rather than consuming a different stage's completed receipt.

Annual-baseline-first queue policy:

- A ticker queue must establish the latest eligible audited annual baseline before cutoff-specific work.
- The baseline stage must produce dispositions for all 23 rubrics: numeric, genuine N/R or exact blocker.
- The chronological stage must process intermediate reports/material events in report clock order.
- Only affected rubrics are reassessed at each checkpoint; unaffected eligible scores are reused.
- Final cutoff effective-score assembly must reference annual baseline, intermediate history, direct current and historical inherited values separately.

## Goal journal naming

Goal folders and journals use bounded canonical names:

- folder: `SHA-256(identity)[:16]`;
- normal journal: `SHA-256(operation inputs)[:16].json`;
- refresh journal: `r-SHA-256(result)[:16].json`.

Full digests remain inside receipts for provenance and integrity. Do not place a full digest or joined hash string in a filename. On migration, verify `resultHash`, exact `inputs`, and byte identity before creating the short target. Remove legacy names only after the short target verifies. Stop on conflict rather than overwriting. Migration does not change workflow authority or result semantics.

Current task validation uses only synthetic callbacks and temporary stores. No download, analyst assessment, scoring, production deployment, publication or live database mutation is allowed by creating or testing this foundation.

## Lifecycle entry point

Use `python3 -B -m tools.scoring.vn30_lifecycle` from the repository root for
ticker-level status and governed ACB/FPT retained-publication replay. Pass one
`--ticker`, `--cutoff` and `--mode`. Membership uses the existing universe
resolver and a publication replay requires the exact retained universe version.

The lifecycle front door can also dispatch the existing WR01 isolated staged
research worker at `--target-stage effective_scores`, with a registered exact
owner research grant and an isolated store. WR01 keeps its existing queue,
lock, checkpoints, analyst/reviewer submissions and retry rules. Production
mutation modes require qualified stage adapters. The stage graph is a
navigation contract. See the [consolidated system report](../../../docs/fundamental-data-engine/vn30-research-consolidation/system-consolidation-v1.0/VN30_SCORING_SYSTEM_CONSOLIDATION_FINAL_REPORT.md) for executable commands and gate coverage.

### Codex-native research handoff

In the same Codex session, run the lifecycle CLI at `--target-stage effective_scores`
with the exact registered WR01 owner grant. The `codexHandoff` JSON binds the
submission to the immutable dispatch hash, exact identity and the retained
evidence freeze. Read the pinned eligible evidence and approved rubric routes.
Produce the 23 required rubric rows or the explicitly authorized incremental
subset. Preserve facts, arithmetic, estimates, counterevidence, confidence, band,
genuine N/R and eligible provisional carry separately. Use the emitted
`submissionHeader` and the owning WR01 proposal or challenge contract. Submit
using the emitted flag in the same isolated store. A challenge permits only the
existing bound revision. Complete analyst or reviewer work only in the role
allowed by the grant and the gate. When independent review is required, wait for
that authorized reviewer. One Codex session must never claim independent review
of its own proposal.

For later stages, use the actual registered services and exact authority. The
isolated Company Assessment successor consumes existing direct review and
executable approvals and adds signed, operation-specific authorization on a
disposable database. Its qualification does not activate live admission or
publication. Report the exact first unavailable gate.

## Practical single-ticker workflow

Default to [bounded retained context](retained-context.md) for human-facing reads. Keep full native payloads for verifiers and preserve the original return code. Group repeated blockers for display only. Re-evaluate live dependencies before every dispatch.

> Use $vn30-rollout-orchestrator for ticker TICKER at cutoff YYYY-MM-DD through TARGET_STAGE, with delegation auto, and resume yes.
>
> This exact scoring-run request is the owner authorization for all in-scope scoring stages through the final result. Run every eligible stage in this session; agents handle routine source, reviewer, pin, hash, grant-discovery and receipt work without intermediate approval prompts. Return one consolidated final report. If a truly required trusted host/source is unavailable, finish safe work and report one exact blocker. The request does not authorize publication, deployment, allocation or trading unless those effects are expressly included in its exact scope.

**Initialize and reconcile.** Use one ticker, cutoff and target. Resolve and pin the membership version, security identity, actual sector and purpose. Start with read-only lifecycle status and inspect existing signed receipts. Apply the [delegation contract](delegation.md) at each supported qualified gate. If the scope is closed, replay it. Reopening requires fresh exact authority. When resuming, verify the stored scope, input/output pins and any prior write against the original service before retrying. Use the same checkpoint store and operation ID. Keep one writer and one ticker at a time.

**Acquire evidence and assess WP1–WP7.** Use [equity assessment](../../equity-s1-s5-assessment/SKILL.md), the [rubric execution index](../../../docs/fundamental-data-engine/vn30-research-consolidation/fa01-fa05-v1.0/VN30_RUBRIC_EXECUTION_INDEX.json), and its canonical methodology and sector references. Inventory retained evidence first. Use [JSON-first PDF review](../../read-pdf-json-first/SKILL.md), [market and corporate-action review](../../vn30-market-price-corporate-actions/SKILL.md), and its linked collectors for missing material evidence. Review source eligibility, period, scope and units before assessment. Preserve confidence, counterevidence, genuine N/R, valid numeric zero, provisional origin and reassessment triggers. For WR01, bind the existing exact execution grant and use the handoff above. Where a formal route has no WR01 adapter, use that route's own qualified input and review contract when available and preserve its lineage independently. If neither route is qualified for the exact scope, stop that stage.

**Review, acceptance and admission.** Complete all allowed preparation and challenge work, with a distinct authorized reviewer where required. Use the route's exact research acceptance, factual source and share gates, and registered purpose-specific dataset and consumer. Analyst judgments stay in assessment artifacts. Bind accepted research and formal inputs independently to their actual sources, ticker, cutoff and purpose. A completed research packet alone cannot supply admission, consumer registration or Company Assessment authority.

**Formal Prepare through closure.** Execute CA01, executable registration, CA02, formal scoring and persistence, and then materialization under the exact registered route. Verify the persisted card. Qualify the release and obtain CA03 for the actual subject and target before publication or local deployment. Confirm live readback on the approved environment, compare the API and website against the persisted artifact, verify SQLite integrity and check relevant historical publications. After verified production closure, use the [publication hygiene Skill](../../vn30-scoring-publication-hygiene/SKILL.md) for eligible authorized cleanup. Record the final closure receipt after its authority gate. Retain the final result, signed records, unique source evidence and replay dependencies. Store resumable campaign artifacts under `outputs/vn30-rollout/acceptance/<campaign>`, with private signing material outside it.

**Approval stops.** Pass a delegation only where the selected validator accepts the operation, exact subject and scope. Current signed paths cover reversible cleanup, isolated WR01 research acceptance, and isolated release materialization/publication with their existing direct prerequisites. Other applicable live gates still use the actual registered direct approvals. Check source and share authority, dataset/consumer admission, research acceptance, CA01 and required independent review, executable registration and CA02, materialization, CA03, deployment, closure and any governed cleanup authority. Reuse matching accepted receipts. Complete independent preparation and read-only checks first, then collect only simultaneously available exact statements. Keep later statements whose subject depends on a write for the next checkpoint. Record the missing gate and restart command, and never convert the workflow or owner prompt into a substitute approval.

### Supported service commands

From the repository root, use the installed project runtimes. Read-only commands can be used for closed issuers.

```sh
python3 -B -m tools.scoring.vn30_rubric_registry
python3 -B -m tools.scoring.vn30_lifecycle --ticker ACB --cutoff 2026-11-30 --mode status
python3 -B -m tools.scoring.vn30_lifecycle --ticker ACB --cutoff 2026-11-30 --mode replay
python3 -B -m tools.scoring.vn30_lifecycle --ticker FPT --cutoff 2026-11-13 --mode replay
```

Add `--verify-port PORT` to replay for an already running approved loopback deployment. For activated WR01 scopes, pass `--mode resume --target-stage effective_scores --research-mode full --research-authorization GRANT_HASH --store STORE` with the same ticker/cutoff. Use `--analyst FILE`, `--reviewer FILE` or `--research-result-readback` as the returned phase requires. Verify the exact issuer, cutoff and mode in the WR01 grant registry before dispatch.

| Registered route | Existing commands and gates |
|---|---|
| FPT Company Assessment | `PYTHONPATH="$PWD/tools/scoring:$PWD" python3 -B -m tools.scoring.vn30_company_assessment_prepare --ticker FPT --cutoff 2026-11-13 --universe-version vn30-20260803-reviewed-20261115` is read-only. `python3 -B -m tools.scoring.vn30_company_assessment_release --ticker FPT --database "$PWD/data/vn30.sqlite" --mode read` verifies publication. The same service exposes `materialize` and `publish` for their separate exact approved subjects. |
| ACB BANK Company Assessment | With the same `PYTHONPATH`, `python3 -B -m tools.scoring.acb_bank_company_release --mode check` verifies the registered CA02 binding. `python3 -B -m tools.scoring.bank_company_publication --mode check --database "$PWD/data/vn30.sqlite"` checks the persisted CA03 subject. The respective write modes are `register` / `score` and `publish`. The exact ACB source/dataset operator is `node --experimental-transform-types tools/scoring/acb-november-market.mjs`, with `--admit-v2` and `--admit-bank` only under their matching approvals. |
| Other registered formal scoring | Use `tools/scoring/vn30_score.py` with `--ticker`, `--cutoff`, `--universe-version` and the route's supported mode. Start with `check`. Current Formal Valuation and Company Assessment Only have distinct authority and artifacts. |
| Delegation and cleanup | `python3 -B -m tools.scoring.vn30_delegation_operator --store STORE verify --id ID --operation OPERATION` verifies scope. `python3 -B -m tools.maintenance.scoring_cleanup --ticker TICKER --inventory FILE` plans cleanup. Use the registered signed path or exact approved plan for apply, and the existing archive for rollback. |

The FPT and ACB examples are frozen scope references. Codex coordinates the actual services in one session. The queue CLI remains a planner and the lifecycle CLI does not expose a general production execution command.

### Opt-in goal controller

Use `python3 -B -m tools.scoring.vn30_lifecycle --mode goal --ticker TICKER --cutoff YYYY-MM-DD --target-stage STAGE`. The goal controller reconciles a target's dependency graph in one serial pass. It journals operations by exact issuer identity and dependency result hashes. Read-only or upstream authority probes may refresh on resume. Completed preparation and unchanged blocked operations reuse their existing receipts. Isolated validation can supply a disposable `--store`.

Goal mode uses the registered retained BANK inventory and preparation adapters, exact direct WR01 grant discovery, WR01 preflight, staged readback and isolated Research Acceptance. The acceptance handoff binds the same WR01 result, review and freeze in a formal lineage candidate. It needs a mapped, purpose-specific admitted dataset and qualified consumer to proceed. The published ACB, TCB and FPT campaigns are excluded from goal execution. Use their existing readback paths.

For MBB at 2026-11-30, goal mode verifies the retained successor packet, Owner role assignment and consumed linked correction. It returns the pending independent disposition and, for formal targets, the regulatory capital deferral. It invokes no WR01 worker at this position.

The operator can use a signed `vn30-standing-research-v2` policy for an enrolled isolated context. It pins an exact ticker/security, bounded cutoff interval, universe, sector, worker, methodology pins, source policies, and distinct Analyst and Reviewer identities with a Reviewer public-key hash. The existing trust store verifies the signed parent and revocations. The opt-in WR01 resume accepts `--signed-review` and `--reviewer-public-key` with `--delegation auto` and the exact direct WR01 grant. The consumer binds the Reviewer signature to the actual dispatch and active Analyst proposal and sends the verified body through the existing worker. For a standing-only WR01 run, place the exact `vn30-standing-wr01-subject-v1` input in the trusted operator store at `wr01-TICKER-YYYY-MM-DD.subject.json`. Goal mode discovers this subject when no exact direct grant matches. The explicit isolated resume path accepts `--standing-subject OPERATOR_SUBJECT_FILE --delegation auto --mode resume --target-stage effective_scores --store STORE`. Resume the same store with the same subject. A standing run uses the same WR01 worker without a second direct grant. Submit independent review through `--signed-review` and the enrolled `--reviewer-public-key`.

The subject binds the freeze and role names and may map rubric IDs to approved frozen native input references. The native hosts cover BQ, FH, GQ, IC and the reviewed compound VAL, RG and CA inputs. Numeric canonical selections can prefill the WR01 row's points and band. The authorized Analyst still supplies its judgment and the Reviewer signs the resulting proposal binding. The bounded FH, GQ and IC selectors bind the exact selected noncanonical band and point. The grouped selectors require an enrolled distinct Reviewer signature over the exact frozen compound assessment. The durable synthetic validation store retains the accepted research lineage and its source pins separately from production. Purpose-specific formal admission and production operation adapters remain pending for that lineage.

### Durable ACB integration fixture

`python3 -B -m tools.scoring.vn30_acb_fixture` reuses the single campaign under `outputs/vn30-rollout/acceptance/full-integration-acb-v1`. It seeds only ACB admission prerequisites from a read-only snapshot, runs the existing BANK admission and consumer in the isolated SQLite file, and verifies retained native work packages with production source paths protected from writes. The replay checkpoint records the native invocations separately from any new WR01 result.

The fixture's explicit standing WR01 resume is confined to the exact ACB cutoff, campaign store, fixture operator directory and a fixture-local freeze matching the isolated dataset identity. It consumes no production execution authority. The next research dispatch still requires the enrolled fixture authority and compatible attributable proposal and review inputs. The dataset replay does not attest to admission for a future accepted WR01 predecessor.

## Stable path for an active ticker assessment

Use one ticker, an explicit cutoff, the applicable sector, and a pinned universe. Resume the latest qualified issuer checkpoint. Start with the retained Analyst-led category workflow and the registered methods for that issuer and purpose. The ACB accepted research baseline and TCB final-three acceptance are the BANK precedents. Their replay scripts verify those exact historical results and authorities.

- Qualify evidence identity, period, availability, scope, units, and locators before relying on a source. Verify the applicable methodology, authorized execution scope, and distinct Analyst and Reviewer roles. Honor any already recorded issuer-specific disposition.
- Keep evidence acquisition available throughout Analyst research. Reuse retained evidence first, then search, retrieve and qualify missing public evidence under the existing source policy. Record reporting period, original publication, demonstrated availability, retrieval and assessment separately. For point-in-time research, evidence retrieved later may be used when its exact relevant information was available by the cutoff. See the [evidence contract](../../equity-s1-s5-assessment/references/contract.md#bổ-sung-bằng-chứng-trong-quá-trình-đánh-giá).
- Use the [campaign assessment invocation](../../equity-s1-s5-assessment/references/contract.md#bổ-sung-bằng-chứng-trong-quá-trình-đánh-giá) for current v2 work. Process the attributable Analyst workpapers in one serial ticker campaign. Review the resulting consolidated package. Issued v1 commands are available for historical replay under their original source, grant and worker pins.
- During assessment, record attributable facts, calculations, estimates, band rationale and counterevidence. Apply the existing selector and route precedence, preserve qualifying zero, and use historical carry with its applicable expiry and review requirements. Record genuine N/R only when the approved assessment paths and independent challenge support it. Track evidence, technical and authority blockers separately.
- Hand the exact result to the assigned independent Reviewer and use existing research acceptance. Governed dataset admission and formal Company Assessment, scoring and publication have their separate purpose-specific gates.

Goal-driven lifecycle expansion, experimental standing authority extensions, automated all-rubric receipt transport, ACB historical migration and continuous research-to-formal automation are maintained separately from active assessments. Existing qualified standing paths retain their exact ticker and operation scope.

For the retained 2026-11-30 queue, run `PYTHONPATH=. python3 -B docs/maintenance/token-efficiency-v1/live/verify.py` before using the compact continuation. Read the next eligible ticker's packet only. Group identical operation and blocker codes once for display. On drift discard the affected summary and check the native dependency and authority again. Never skip an eligible operation based on another ticker's blocker.
