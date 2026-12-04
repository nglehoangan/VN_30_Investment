# BANK WP6 RG-RISK freshness-only carry v1.1.0

**REGISTERED — AWAITING_TICKER_EXECUTION_AUTHORIZATION**

Owner registration was recorded on 2026-12-04 at 15:44:49 ICT. The pinned authority reader resolved the exact registration and returned no execution grant. See the [registration receipt](BANK_RG_RISK_EXECUTABLE_REGISTRATION_RECEIPT.json) and [research trust registry](BANK_RG_RISK_RESEARCH_TRUST_REGISTRY.json). Registry SHA-256 is `86668a8e22199f66854d29dfdbee5bf8637781d4a50a5046cf6c4f03f41461e3`.

## Implementation validation record

**IMPLEMENTATION_VALIDATED — AWAITING_EXECUTABLE_ACCEPTANCE_AND_REGISTRATION** (prior checkpoint)

The isolated research successor adapter and its pinned trust reader are implemented. The exact amendment bytes match SHA-256 `3d0a3316ac5e468cae413c430a0b8db89013a03b96e8c6fecb96c48825f1c619`. The [text approval](BANK_RG_RISK_AMENDMENT_OWNER_APPROVAL_RECEIPT.json) and [implementation approval](BANK_RG_RISK_IMPLEMENTATION_OWNER_APPROVAL_RECEIPT.json) are separate records. Both remain linked to the approved text. The [implementation direction](BANK_RG_RISK_IMPLEMENTATION_OWNER_DIRECTION.txt) preserves the owner’s instruction. At the implementation checkpoint no registration or execution grant existed.

## Changed files

| File | Change |
|---|---|
| `src/domain/current-scoring/bank-risk-freshness-carry.ts` | Isolated successor entry point. Reuses the frozen direct evaluator, legacy effective-score resolver and PA05 evaluator. Binds the approved branch to annual, authority and independent evidence-review records. |
| `src/infrastructure/source-admission/bank-risk-freshness-authority.ts` | Host-owned lookup of exact pins using the existing source-byte and canonical-hash functions. Requires the pinned runtime manifest and exact owner statement for registration. |
| `tests/unit/bank-risk-freshness-carry.test.ts` | Exercises the 17 CIO case groups with isolated fixtures and existing evaluator entry points. |
| `skills/equity-s1-s5-assessment/SKILL.md`, `skills/vn30-incremental-scoring/SKILL.md`, `skills/vn30-rollout-orchestrator/SKILL.md` | Add eligibility and execution guidance for one BANK ticker. Preserve previous WP7 guidance. |
| This report, direction, implementation receipt and [registration proposal](BANK_RG_RISK_EXECUTABLE_REGISTRATION_PROPOSAL.json) | Record execution evidence and the approval checkpoint. |

The frozen v1.0 WP6 module still hashes to `d8a1d029d9c286f176a3ea43e9a35014c501ac95a88ddee4ec7ddc2fa8ed5164`. The existing PA05 module still hashes to `53202ab47ef10f8949bf0bc4701c12892473cd111cedf987aa16c1ce6d79c246`. Direct bands, rubric weights, route ceilings and production readers were preserved.

## Rule traceability

| Rule | Implementation | Regression cases |
|---|---|---|
| RG19a | Check BANK, RG-RISK and retrospective scope, security and cutoff, registered amendment/executable and exact execution subject. Reuse the direct evaluators and legacy branch. | 01–02, 13–15, 17 |
| RG19b | Bind approved annual receipt to direct assessment, evidence, method, executable and issuer/security. Check original limit and dated inclusive continuity horizon. Reject provisional inputs. The trusted registry supplies active acceptance state. | 03, 10–11, 16 |
| RG19c | Re-run PA05 on the cutoff packet, bind original outputs and clocks to the exact independent review, check RV01–RV06, reject unresolved blockers and verify revision lineage. Map both historical and current perimeters. | 03, 05–06, 09, 12 |
| RG19d | Require the actual direct efficacy gap with only unsupported-route gaps permitted alongside it. Require a signed-off reasoned finding and dated, verified historical control outcomes and current operation for the controls supporting the exception. | 03–06, 09, 12 |
| RG19e | Reject escalation, a material adverse finding or unresolved blocker. Require documented perimeter comparability, counterevidence and reasoned monitor treatment. | 05, 07–09 |
| RG19f | Preserve the direct result and gaps. Derive effective points from the accepted assessment and retain historical band, confidence and clocks alongside applicability confidence and pins. | 03, 15–17 |
| RG19g | Require all reassessment trigger classes. Reject expired eligibility, unresolved adverse inputs or withdrawn authority on revalidation. Continued reliance uses a new evaluation of the trusted state when a trigger arises. | 07–08, 11, 14, 17 |
| RG19h | Require registration and grant clocks before evaluation. Treat the economic cutoff separately from decision and receipt clocks. No automatic activation, supersession or publication. | 14, 17 and retained-record verification |

## CIO safeguards

| Safeguard | Result | Evidence |
|---|---|---|
| RG-C01 BANK RG-RISK only | PASS | Verified scope and case 13. |
| RG-C02 Approved numeric annual baseline | PASS | Exact receipt and direct annual result checks, cases 03 and 10. |
| RG-C03 Valid and unexpired | PASS | Active trust, original limit and inclusive review horizon, cases 10–11. |
| RG-C04 PA05 continued applicability | PASS | Existing evaluator and bound evidence, cases 03 and 12. |
| RG-C05 Independently reviewed freshness-only gap | PASS | Exact independent reviewer decision, underlying gap and qualified control evidence, cases 03–04 and 12. |
| RG-C06 No additional substantive gap | PASS | Actual route gaps and unresolved review blockers, case 05. |
| RG-C07 No verified deterioration or escalation | PASS | Material event and policy escalation checks, cases 07–08. |
| RG-C08 Affirmative comparable risk perimeter | PASS | Mapped channels and dated control implementation, cases 06 and 09. |
| RG-C09 Preserve direct N/R | PASS | Direct null and original gaps retained, cases 03 and 16. |
| RG-C10 Provisional effective classification | PASS | Effective output remains PROVISIONAL, case 03. |
| RG-C11 No increase above baseline | PASS | Effective points copied from direct annual assessment, case 16. |
| RG-C12 Provenance, confidence and triggers | PASS | Separate confidence, approval/evidence pins, decision and source clocks, trigger inventory, cases 03, 11, 16–17. |

These are implementation validation results. A qualified analyst and independent reviewer must substantiate each evidence and comparability finding for an actual ticker. The adapter verifies receipt bindings and structural predicates. It relies on the governed evidence reader and trusted review store for the economic findings.

## Regression evidence

| CIO case | Result | Verified behavior |
|---|---|---|
| 01 Legacy positive | PASS | Unsupported-routes-only carry returns the existing basis and points. |
| 02 Legacy negative | PASS | Adverse event or expired horizon blocks carry. |
| 03 BANK freshness positive | PASS | Direct N/R and actual efficacy gap are visible. The bounded fixture carries annual 2 provisionally with separate confidence. Repeated runs produce the same digest. |
| 04 Substantive efficacy failure | PASS | Unqualified historic control outcome blocks carry. |
| 05 Additional gaps | PASS | Additional model/reasoning gap blocks carry. |
| 06 Unverified continuity | PASS | Missing verified current implementation blocks carry. |
| 07 Deterioration | PASS | Material loss or unreviewed event finding blocks carry. |
| 08 Escalation | PASS | Reporting reliability finding blocks carry. |
| 09 Changed perimeter | PASS | Missing channel comparison blocks carry. A supported monitor is compatible with case 03. |
| 10 Invalid annual baseline | PASS | Different security fails the exact annual scope check. |
| 11 Expiry boundary | PASS | Carry is eligible at the inclusive horizon. The next day and an earlier original limit block carry. |
| 12 Failed or unbound PA05 | PASS | PA05 false and an altered independent-review subject both block carry. |
| 13 Outside scope | PASS | Other sector, rubric and purpose never receive freshness provenance. |
| 14 Missing or incorrect authority | PASS | Missing trust and a modified declared identity block the branch. |
| 15 Direct precedence | PASS | Native direct zero and eligible reasoned and public-information numeric results retain precedence. Existing A/B route priority remains covered by the direct evaluator suites. |
| 16 Score cap and history | PASS | Effective points remain exactly 2, direct points remain null, input is unchanged and a provisional annual input is rejected. |
| 17 Temporal and release safety | PASS | Pre-registration execution is rejected. Retained-record checks below verify publication and WR01 preservation. |

- **TypeScript 66/66 across nine suites.** Includes all 17 case groups, existing WP6, PA05, reasoned risk/distribution and WP7 suites, Step 3 executable authority and the actual ACB V4 rubric replay. Command used the Node environment and `NODE_OPTIONS=--experimental-sqlite` with the repository’s Node 22.12.0. The default jsdom runner did not support the authority and file-URL replay suites, which passed under Node.
- **Python 19/19.** WP6 successor 2, WR01 worker 8, Company Assessment release 7 and FPT preservation 2.
- **Repository typecheck still fails** at `app/server/acb-bank-admission.ts:73` and `:97` because of existing `string` versus branded `Instant` mismatches. The new paths have no reported type errors.
- **SQLite integrity `ok`.** Checked read-only. The DB hash before and after validation was `2b48497ea108c32a5c38a6f5908311b5c5c63ff6c6dfbaa5d4486ebd96a0323a`.
- **Historical preservation.** FPT remains CLOSED at 47/100 with RG-RISK 1/4 and CA-DIST 1/1. All 25 frozen hashes and both FPT publication pins verified. The read-only ACB publication hashes match V4 `d7bf7095aa984decbf521df18290f841dd7e502521a7192d4833767226059c88` and the November 30 successor `d115ae8ad3b81a802cbfce6e22c17d59895d35cb9484861e5b00dfa69b627064`. The November WR01 result and grant pins match the accepted receipt.
- **Latest TCB preservation.** The WP7 successor replay produced the exact accepted candidate bytes. Its canonical hash is `fc884d638e0ea0a1d6f2ec5ba5943448798c78873c95d20469dfa87651906373`. The candidate retains 22 effective numeric rows, including 19 confirmed and three provisional, with 43 points across 96 weight and a null full research score. CA-DIST remains 1/1 confirmed, CA-DIL 1/1 provisional with direct N/R, and CA-REINV 1/2 provisional. The FY2025 RG-RISK receipt and its executable pin match the accepted 2/4, confidence 6/10. November RG-RISK remains effective N/R.

## Executable acceptance and registration

Identity `bank-wp6-rg-risk-freshness-carry-v1.1.0`  
Executable SHA-256 `8b09cf65967bf258e2bae5cefcad343f716123e61047c415b409b0f30542f179`  
Registration subject `0a863062cb8701d1978d34d6cfdd2626e616e97e6bd90feeb8bf282af2c3f9ef`  
[Registration proposal](BANK_RG_RISK_EXECUTABLE_REGISTRATION_PROPOSAL.json) file SHA-256 `96da5dd5417d2bf50d8593acdf18fae7d9fa47e73d06675a83b015b3fe30e904`

The executable hash is the SHA-256 of the canonical ordered runtime pin list. The proposed trust record binds the method, amendment digest and executable hash, and requires the exact owner statement in a pinned source. The trust reader resolves the registration from host-owned configuration and verifies all pinned bytes. The registration outcome is recorded at the top of this report.

Exact owner statement recorded for registration:

> Accept and register exact BANK WP6 RG-RISK freshness-only research executable 8b09cf65967bf258e2bae5cefcad343f716123e61047c415b409b0f30542f179 for wp6-risk-governance-research-v1.1.0, isolated BANK RG-RISK retrospective research only. This does not authorize a ticker execution, successor acceptance, formal scoring or publication.

## Conditional TCB successor procedure

1. After registration, prepare a one-ticker TCB/BANK request for security `2a3c69b1-08aa-473c-bbd5-92d096a0d23a`, economic cutoff 2026-11-30 and `RETROSPECTIVE_RESEARCH`. Bind the latest WP7 predecessor, the already approved FY2025 RG-RISK baseline, the original review/source clocks and the retained source manifest. Prepare the exact execution subject from scope, manifest, executable and registration. The manifest and thus the exact subject belong to that future prepared request.
2. Obtain the separate owner execution statement using the resulting subject: “Authorize exact TCB BANK 2026-11-30 RG-RISK freshness-only successor execution `<execution-subject SHA-256>` for RETROSPECTIVE_RESEARCH only.” The governed caller must supply the pinned trust registry and source-evidence reader. The review store must bind the independent freshness-only finding, RV01–RV06 decision and any one allowed revision. Verify historical eligibility, effective comparability of channels and implemented controls, current proof of operation, counterevidence, PA05 and an evidence-backed horizon. Register the trigger inventory and retain both confidence measures.
3. Only if the gates pass can RG-RISK become 2/4 effective, provisional, with direct N/R. That would yield 23/23 numeric assessments, 19 confirmed, four provisional, no effective N/R and 45/100 across 100 assessed weight. A failed eligibility check leaves the accepted predecessor at 43 points over 96 assessed weight.
4. If execution produces a valid isolated candidate, obtain separate acceptance: “Approve exact TCB BANK 2026-11-30 RG-RISK freshness-only research successor `<candidate canonical SHA-256>` for RETROSPECTIVE_RESEARCH only.” The hash becomes available only after authorized execution.

Reassess at newly verified control outcomes, change or lapse of a control, newly material exposure, verified incident/loss, enforcement or escalation, related-party or ecosystem change, source correction, revocation or horizon expiry. Suspend reliance while a trigger leaves band-reversing uncertainty, and invalidate it for verified disqualification or revocation. Eligible direct evidence takes precedence. Preserve original economic, availability, receipt and decision clocks.

The TCB successor was neither executed nor accepted in this implementation session. November WR01, existing research approvals, formal scoring, ranking, publication and investment-actionability authority remain governed by their existing records.
