# TCB rollout for 2026-11-30

**WR01 COMPLETED · PENDING_OWNER_ACCEPTANCE.** Target PRODUCTION_CLOSED, resume yes, delegation none, purpose COMPANY_ASSESSMENT_ONLY for the intended release. No investment actionability, ranking, trading or allocation authority.

## Completed checks and evidence

- Lifecycle status resolved TCB/HOSE as BANK under `vn30-20260803-lifecycle-20261130`, registry hash `156a7a11913374b1d4c7e6c783f20babc73dcbb7bc8349b576f3de84b244bf1a`, security ID `2a3c69b1-08aa-473c-bbd5-92d096a0d23a`. No indexed lifecycle or matching retained execution checkpoint. The retained TCB queue checkpoint `exec-f6615351a7bb8a458ef2c8a1` is for 2026-10-30 and was left in place.
- Retained October result is OFFICIAL_LIMITED, 47/93 rated weight and 20/23 rated, with a null full score. The October crosswalk found zero unchanged bands, five conditionally reusable, 16 reassessments and two scope-specific N/R. Those categories guide review and do not confer November Effective Scores or authorization. The WR01 incremental route requires an accepted same-methodology research predecessor. Full WR01 is the available research mode on the verified inputs.
- The November 23-rubric BANK route dry run succeeded as `exec-87f62f7d186874faab437bdc`. It invoked zero workers. The route plan uses financial-sector economics and bank liquidity/capital, BANK equity valuation and the targeted IC-POS, RG-RISK and CA-DIST evidence rules. Apply direct and approved bounded/proxy routes in precedence order, then eligible reasoned routes under their exact approval. Preserve genuine N/R, numerical zero and eligible provisional origins as separate outcomes. No WP1–WP7 judgments were adopted.
- Reused the retained Q3 consolidated financial review, H1 consolidated capital report and the October issuance receipt. The Q3 financial statement was listed by the issuer as released October 20. Retained reviewed values include Q3 equity of 197,324,622 million VND, of which 10,237,651 million VND is non-controlling interest, and LTM reported parent profit of 28,639,634 million VND. The source review leaves sustainable ordinary earnings unresolved. These facts remain subject to rubric-specific qualification and November subsequent-event review. [Techcombank financial statements](https://techcombank.com/nha-dau-tu/thong-tin-tai-chinh/bao-cao-tai-chinh-vas)
- The single-session CaféF fetch appended one raw observation and reported zero conflicts. Exact TCB/HOSE trading date 30/11/2026, `GiaDongCua=20.35` in the provider's thousand-VND convention, or VND 20,350/share. Raw locator `/Data/Data/0/GiaDongCua`, receipt 2026-12-02T15:01:49.867618Z, verified response SHA-256 `bf4a5aa21d4b18ce22157c7d5fce1f601b20ca68bc2747d6c64bc6c4aed1c1ec`. Stored in `data/market-history/cafef/TCB.json`. This is retrospective source evidence. Live formal market admission and point-in-time verification remain open.
- The retained issuance report binds 10,629,355,539 outstanding shares after the October 30 stock dividend issuance. Review subsequent effective issuance, cancellation, ESOP and treasury activity through November 30 before adopting a cutoff denominator. Issuer disclosures identify VND 2.5 trillion bond issues on November 13 and 19. Include those issuances and their terms in the subsequent-event review for funding and stress. [Stock dividend issuance result](https://static2.vietstock.vn/vietstock/2026/11/10/20261109___tcb___bao_cao_ve_ket_qua_phat_hanh_co_phieu_tra_co_tuc_2026.pdf#page=4) · [November 13 bond result](https://techcombank.com/content/dam/techcombank/public-site/documents/cong-bo-ttkq-chao-ban-tprl-tcbl12620.pdf#page=1) · [November 19 bond result](https://techcombank.com/content/dam/techcombank/public-site/documents/cong-bo-tt-chao-ban-tp-tcbl12621.pdf#page=1)
- Live SQLite read-only quick check returned `ok`. The November formal check returned `NO_ADMITTED_CURRENT_DATASET_AT_CUTOFF`, `NO_REGISTERED_TICKER_MAPPING_ADAPTER` and `NO_EXACT_TICKER_SCORING_AUTHORITY` for the registered Formal Valuation service. That check was diagnostic. The October TCB formal route and the ACB BANK release are historical and issuer-specific bindings. Lifecycle close dry run returned `NO_QUALIFIED_LIFECYCLE_MUTATION_HOST_OR_STAGE_ADAPTERS`. No production write, publication, deployment or cleanup ran.

## Exact approvals and dependencies

1. The first research gate is a registered owner WR01 grant for TCB / 2026-11-30 / BANK / `full-research-assessment` / `vn30-20260803-lifecycle-20261130` / `vn30-unified-research-methodology-v1.0`, limited to isolated research. Bind the exact qualified 23-rubric retained-input freeze SHA-256, worker and methodology pins, applicable alternate routes, and named analyst and distinct reviewer. The registry has zero grants. See the December 3 checkpoint below for the validated freeze, candidate digest and remaining roles.
2. Qualify and register the TCB BANK Company Assessment source, cutoff share basis, dataset and consumer route, under matching existing standing authority where applicable and exact admission authority where required. Bind the accepted research and reviewed Company Assessment candidate for CA01. The executable registration and CA02 approval must pin the actual candidate, dataset, review and executable. Acceptance and materialization need their actual route-specific authority.
3. Once a scorecard is persisted and the target is qualified, bind CA03 to the exact artifact, publication scope and target environment. Verify deployed API and website, SQLite and historical releases before closure approval and any exact authorized cleanup plan. Those approval subjects do not exist yet. Historical releases and replay artifacts were preserved.

Resume the authorized research stage with the same store for subsequent handoffs. Set `TCB_WR01_STORE="$PWD/outputs/vn30-rollout/acceptance/tcb-2026-11-30"` and use the SHA-256 of the final registered grant bytes for `TCB_WR01_GRANT_HASH`.

```sh
python3 -B -m tools.scoring.vn30_lifecycle --ticker TCB --cutoff 2026-11-30 \
  --universe-version vn30-20260803-lifecycle-20261130 --sector BANK \
  --mode resume --target-stage effective_scores --research-mode full \
  --research-authorization "$TCB_WR01_GRANT_HASH" --store "$TCB_WR01_STORE"
```

## Prior December 3 WR01 readiness checkpoint

The retained-input freeze passed the unmodified WR01 `load_freeze` and full `assessment_scope` checks. There are **23/23 rubric dependency rows**, 36 source entries and two to eight source references per rubric. Several entries share retained underlying documents. The counts measure mapped coverage and do not imply corroboration or scoring sufficiency. Verified document and fact entries preserve actual period, scope and unit. Conservative entries preserve reported metrics or historical analysis as context. No historical band was carried automatically, and no current N/R was inferred from coverage counts. The authorized analyst and reviewer must test whether an unresolved dependency can change the band.

The cutoff raw close stays in the checkpoint inventory. Its observed provider receipt is December 2, and the retained bytes do not establish provider availability by November 30 as required by WR01's existing temporal check. The earlier closing price is outside the November price scope. The verified October stock issuance stays in the freeze as an event, with cutoff share basis and investor entitlement still to be reconciled. The November bond results identified in the previous pass remain subsequent-event leads outside the validated retained inputs. These limitations affect valuation, liquidity, stress and potentially other rubric bands. They do not create a new coverage gate.

| Pin | SHA-256 |
|---|---|
| [WR01 evidence freeze](TCB_WR01_EVIDENCE_FREEZE.json) | `3e0f0b986083dea84de7c73738e15fa5d86354ca8ddf6844b986a4c4867aa3fd` |
| [Proposed grant bytes](TCB_WR01_GRANT_CANDIDATE.json) | `00ee7104eda34c4d4566a85afe1177c8b59a0216fad8acf561a81b6b90a1ddfe` |
| BANK worker registry entry, canonical digest | `89f2fb05aae80ba88c7c08095a6636d2f9a325ccc480396e2e2a6406b00fa30e` |
| Worker Python file | `1007925104567a599e0ff1452c6d00317399d3141e1f6cd355d6e7ffe8857dff` |
| Methodology registry | `3e6c2707c6b0de314becdaea70604e163d37319ac23e94300653a60c11e8b13b` |
| 23-rubric matrix | `1c90687b6267a1d6db83814017f3a140a3d4e98137d67d87362b53da2bb375d7` |
| Unified methodology | `726a22bde8166871718d85443e0c7dba438d27bd6d3d55697f78710335a24f08` |
| Analyst-reviewer executable contract | `70618f67e1a53e7f2453be363da577f55d47101fe3de1eb3dfe97a4b67569df1` |
| WR01 execution authorization registry, zero grants | `315c88efa88cac3ca1bf9a9350f7209da319a3e5acc4770aee97f24c6be48471` |
| October TCB scoring execution approval | `844d5d2255e4533a6ad68e49327934d556f7dd075cd8bd6006b990b10dbdc46e` |
| October TCB AI review approval | `d9c5883a35fe20702825c3e3103934204be6f9712709dd13063f08f0794677f2` |

All approved research and canonical source pins in the methodology registry verified. The candidate explicitly pins the structured Method A bands available in the matrix for FH, GQ and IC and the CA-REINV/CA-DIL REJ routes. Other noncanonical executable bindings would need the exact existing route and band pins before use. No private-authority or prospective pilot route was promoted.

The registered worker permits interactive Codex as analyst. The candidate proposes **Codex**, pending owner assignment for this run. The October TCB preparation and challenge both record CHATGPT/Codex and were authorized only under that October scope. No existing assignment for a distinct November WR01 reviewer was found. The validator requires distinct named roles and a hash-pinned owner statement. The candidate therefore carries `PROPOSED` status and null reviewer and owner-direction fields. Its hash identifies these exact proposed bytes. The authorized grant will have a different hash after those fields and `OWNER_AUTHORIZED` status are set. The lifecycle rejected the proposal hash with `MATCHING_OWNER_EXECUTION_AUTHORIZATION_REQUIRED` before dispatch.

**Owner decision at that checkpoint.** Confirm Codex as analyst and name a distinct reviewer for TCB/BANK, cutoff 2026-11-30, full WR01 isolated research under the freeze and candidate hashes above. With that assignment, the exact owner statement and final grant bytes can be bound, hashed and registered under the existing direct grant contract. Publication, deployment and cleanup remain downstream.

SQLite full `PRAGMA integrity_check` returned `ok`. Eighteen protected file hashes matched before and after, including SQLite, the WR01 registry, the October TCB result and approval artifacts, and selected ACB/FPT closure receipts. The ACB and FPT retained-publication replay commands returned successfully. No new scoring, production, publication, cleanup or investment authority was exercised.

## Final WR01 authority binding

The owner assigned **Codex** as Analyst, proposed **ChatGPT CIO** within the VN30 Value Investing OS project as Independent Reviewer, and retained approval authority as **Project Owner**. ChatGPT CIO is admissible for the proposed role under the existing WR01 contract when the review is separately authored in a separate session and independently challenges the immutable analyst submission. The two labels satisfy the adapter's distinct-role check. Labels alone do not prove independence, and no review has taken place. This Codex session will serve only as Analyst after authorization. The reviewer must independently author the actual review and bind it to the analyst record at handoff. This uses the existing WR01 review contract and the orchestrator's same-session self-review prohibition.

| Final approval artifact | SHA-256 |
|---|---|
| [Final grant payload pending approval](TCB_WR01_FINAL_GRANT_PENDING_APPROVAL.json) | `5cd5c5d599eea179e752330ced253dee934932e9df9174970de7bc51bb8f7d50` |
| [Exact owner statement to approve](TCB_WR01_OWNER_STATEMENT_TO_APPROVE.txt) | `a9f187ecf39bdd452da6907e38fd641d0f78e993e77cd615cba61fa8c99d0c7e` |
| [Existing evidence freeze](TCB_WR01_EVIDENCE_FREEZE.json) | `3e0f0b986083dea84de7c73738e15fa5d86354ca8ddf6844b986a4c4867aa3fd` |

The final payload pins the owner statement, both roles, the existing worker and four methodology hashes listed above, 2026-11-30, BANK, the qualified universe, full research and the existing route bindings. The required `OWNER_AUTHORIZED` literal is staged in the payload so the owner can approve the final bytes. Authority begins only after explicit owner approval and registration of the exact pin. The registry is empty. Freeze hash, 23-rubric scope and source pins were revalidated without changing the freeze. The CaféF cutoff close remains excluded.

**Exact approval reply**

> As Project Owner, I approve the exact TCB/BANK WR01 grant SHA-256 `5cd5c5d599eea179e752330ced253dee934932e9df9174970de7bc51bb8f7d50` and adopt the pinned owner authorization statement SHA-256 `a9f187ecf39bdd452da6907e38fd641d0f78e993e77cd615cba61fa8c99d0c7e`. I authorize registration and isolated research execution within that exact scope.

After this approval is received and the grant pin is registered, resume with:

```sh
python3 -B -m tools.scoring.vn30_lifecycle --ticker TCB --cutoff 2026-11-30 \
  --universe-version vn30-20260803-lifecycle-20261130 --sector BANK \
  --mode resume --target-stage effective_scores --research-mode full \
  --research-authorization 5cd5c5d599eea179e752330ced253dee934932e9df9174970de7bc51bb8f7d50 \
  --store "$PWD/outputs/vn30-rollout/acceptance/tcb-2026-11-30"
```

No grant was registered. No research, scoring or production stage ran. The live SQLite integrity check returned `ok`.

## Registered owner grant and analyst handoff

The Project Owner approved grant SHA-256 `5cd5c5d599eea179e752330ced253dee934932e9df9174970de7bc51bb8f7d50` and adopted statement SHA-256 `a9f187ecf39bdd452da6907e38fd641d0f78e993e77cd615cba61fa8c99d0c7e`. The exact grant pin is registered. Lifecycle accepted Codex's 23-rubric submission for review under execution `exec-bfbcb7738886843ef5977aee`. The analyst proposal has ten numeric bands and thirteen proposed N/R dispositions. These are analyst proposals pending independent challenge. Official and Effective Score writes are zero.

ChatGPT CIO must separately author the challenge against analyst digest `5c2c1e5a004f6cd634bd6fdfe471ddcb3a5cf5c0a9eb303c0002b97be4fbddad` and dispatch digest `4f7c9c5070f221829a5d8793217ba213297e6e0cc9bc48cd6de425e2c2e774af`. The handoff JSON contains the exact submission header, frozen evidence, route bindings and command metadata. Resume the command above with `--reviewer FILE` once the independently authored review is available. Production closure remains pending.

[Analyst submission](TCB_WR01_ANALYST_SUBMISSION.json) · [Independent reviewer handoff](TCB_WR01_REVIEW_HANDOFF.json)

## Final independent review and WR01 readback

WR01 accepted the ChatGPT CIO reviewer submission and replayed the isolated result. Reviewer canonical SHA-256 `fedc0497981f1ae7a24b95e2860cdd2940362c08612fd0090166a0e888c700d7`. The verbatim supplied decision remains alongside the serialized packet. All 138 statements were preserved and bound to eligible rubric IDs. RB05 records the 14 reviewer-authored uncertainties that prevent a defensible band. Execution, freeze, grant, dispatch, revised analyst and reviewer bindings verified. SQLite integrity returned `ok`.

Nine current rated rubrics contributed **23 points across 43 assessed weight**. Fourteen are genuine N/R (57 weight), with zero provisional rows. Both the full research total and formal score remain null. The in-worker isolated assessment adoption checkpoint completed. The research scorecard remains `PENDING_OWNER_ACCEPTANCE`. No source or dataset admission, consumer registration, formal scoring, publication, deployment or cleanup was performed.

| Exact acceptance subject | Digest |
|---|---|
| Isolated TCB/BANK scorecard, canonical JSON SHA-256 | `5d6841f64e92105df2222e6148a69ef4d43eae16986aa92390806e71f671c829` |
| Persisted worker result, raw SHA-256 | `e690286067bb7f0b8c2018cfd15ceb89fe7dab4eb05ae27f66da32c7baab1647` |

**Next owner decision**. As Project Owner, accept for isolated research only the TCB/BANK WR01 scorecard at cutoff 2026-11-30, execution `exec-bfbcb7738886843ef5977aee`, canonical scorecard SHA-256 `5d6841f64e92105df2222e6148a69ef4d43eae16986aa92390806e71f671c829`, bound to persisted worker result SHA-256 `e690286067bb7f0b8c2018cfd15ceb89fe7dab4eb05ae27f66da32c7baab1647`. This does not authorize formal admission, scoring, publication or investment actions. Delegation remains none. The lifecycle exposes a delegated research-acceptance writer, so the readback command below remains the supported resume checkpoint under the current grant. A direct acceptance record must be bound through the applicable route before progressing to admission.

Use the earlier lifecycle command with `--research-result-readback` to resume from the verified result without rerunning research.

[Final reviewer submission](TCB_WR01_CIO_FINAL_REVIEW_SUBMISSION.json) · [Verbatim CIO decision](TCB_WR01_CIO_FINAL_REVIEW_VERBATIM.txt) · [Persisted WR01 result](executions/TCB/exec-bfbcb7738886843ef5977aee/attempt-0001/RESULT.json)

## Owner research acceptance and formal readiness

The Project Owner accepted the exact TCB/BANK 2026-11-30 isolated scorecard (canonical SHA-256 `5d6841f64e92105df2222e6148a69ef4d43eae16986aa92390806e71f671c829`) and independent review (`fedc0497981f1ae7a24b95e2860cdd2940362c08612fd0090166a0e888c700d7`). The direct owner decision is recorded in the existing WR01 `vn30-wr01-accepted-predecessor-v1` format as `ACCEPTED_RESEARCH_ONLY`. Receipt raw SHA-256 `ab5495720434a1a434f3c074c2b081eff4c3b3b4eea6a36e15731f9fd9876c`; canonical SHA-256 `7ee994f5cf55eeae8b23f5c71ec4157dfc4a4e971c1d8cd15154a92f53098696`. [Owner research acceptance](TCB_WR01_OWNER_RESEARCH_ACCEPTANCE.json) · [Pinned scorecard payload](TCB_WR01_ACCEPTED_SCORECARD_PAYLOAD.json)

The requested WR01 readback returned `COMPLETED` before and after, with identical bytes. The immutable underlying scorecard retains its original `PENDING_OWNER_ACCEPTANCE` field. The direct receipt records subsequent owner acceptance separately. The readback interface verifies the stored execution and does not consume the direct receipt. No delegated adoption receipt was created. All frozen input pins and registered grant, analyst, reviewer and dispatch hashes verified. Coverage is 23 assessed points across 43 rated weight, nine current numeric rubrics and 14 N/R with 57 weight. Full research and formal scores remain null.

Company Assessment Prepare, run read-only, returned `NO_ADMITTED_CURRENT_DATASET_AT_CUTOFF` and `COMPANY_BANK_PURPOSE_BINDING_REQUIRED`. Formal Valuation diagnostics independently found no cutoff dataset, no registered TCB cutoff mapping adapter and no exact scoring authority. There was no eligible dataset write or live consumer validation, and no CA01 candidate to approve. The first formal blocker is a qualified TCB BANK cutoff dataset bound to the Company Assessment consumer. There is no exact next owner approval subject yet. CA01–CA03 and production closure remain pending. SQLite integrity returned `ok`, and historical ACB and FPT retained-publication replays both returned `PASS`.

Resume the formal readiness check after an exact TCB cutoff dataset and consumer binding are available:

```sh
PYTHONPATH="$PWD/tools/scoring:$PWD" python3 -B -m tools.scoring.vn30_company_assessment_prepare \
  --ticker TCB --cutoff 2026-11-30 --universe-version vn30-20260803-lifecycle-20261130
```
