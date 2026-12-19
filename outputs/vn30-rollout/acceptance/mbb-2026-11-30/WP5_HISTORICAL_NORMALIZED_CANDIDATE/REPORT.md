# WP5 Historical Normalized Valuation — implementation and validation

**Final lifecycle status — BLOCKED_WITH_EXACT_DEPENDENCIES**

## A–D. Baseline, candidate and replacement matrix

Repository baseline: d265e2d4b804bfad67d39f43b3197747cfed019b. Active methodology is WP5 v2.2 / registry v1.6. The retained EV/earnings and BANK route selectors, v1.1, BR05 v1.2, the campaign wrapper v2.0 with its v2.2 scope and the existing native bridge were used. The HNV source in this isolated folder prepares financial operands and tests a proposed mapping. It is not registered and has no live scoring entry point. The complete proposed prospective text, operand fallbacks and exact thresholds are in [the amendment subject](OWNER_AMENDMENT_CANDIDATE.md). Registry and historical grants were preserved.

| Rule and exact owner | Disposition | Implementation or future replacement |
|---|---|---|
| VA08/09, v11 market guard lines 63–83; FR10–12 | KEEP | Eligible cutoff observation, reconciled shares, refresh and no future evidence leakage. Inputs are VND billion, exact shares, VND/share and rates as fractions. |
| VA03/RR17, campaign wrapper lines 150–190 | KEEP | Qualified B first, including zero; otherwise an authorized A with no B-only dependency inheritance. Prototype uses existing native bridge and fixture fallback. |
| VA10/14/22, v11 lines 93–163 | IMPLEMENT_MISSING before registration | Isolated EPV/required earnings calculator; single model with eligible cross-check, supported Ke and sustainable distributable earnings. Use justified P/B or RI where separately eligible. |
| BR05, v12 lines 93–171; v20 campaign lines 134–190 | KEEP and IMPLEMENT_MISSING | Existing bounded IRR; the candidate provides a flat-earnings, retained-book schedule. Prospectively add typed registered binding with scoped funding, dilution and exits. |
| VA20, v11 lines 141–175 | KEEP; MOVE_TO_SENSITIVITY when supported | Keep impairment attribution and prohibit overlap. Move further adverse precision into sensitivity only when an independently supported upper value bounds the conclusion under common drivers. |
| SS07/08 and RR12/15, campaign lines 216–305 | MOVE_TO_CONFIDENCE / MOVE_TO_SENSITIVITY | Do not treat low confidence, future actual uncertainty or unrelated endpoints as automatic blockers. Keep the selected support, material veto, review and applicability. |
| VA01/04/05, canonical scoring methodology lines 549–697 | KEEP; proposed mapping requires approval | Canonical labels, weights and caps untouched. Prototype proposed PRIMARY/MOS threshold selection and existing RET band minima are described in amendment. No new official bands. |

## E–H. MBB arithmetic, decision sufficiency and native result

Source: retained audited FY / interim observations, original normalization and E/T/JQ workpapers, plus the prior protected extraction. Baseline common book 157,016.763bn, normalized estimates 25,692.554bn central and 22,762.391bn adverse, shares 10,068,749,885 and retrospective raw close 18,300. The calculator uses exact retained Ke 9.6200% and 10.6775%, not rounded reference inputs. [Calculation and native receipt](CANDIDATE_RECEIPT.json)

| Rubric | Reproduced result | Candidate economic dependency | Prior → now |
|---|---|---|---|
| PRIMARY | BVPS 15,594.465. 100% distributable EPV central 26,525.077, adverse 21,172.529 VND. Required distributable profit 17,725.631bn / 19,674.161bn, or 68.99% / 86.43% of respective earnings. Applying the illustrative historical payout 29.47% gives 7,816.940 / 6,239.544 VND. | The break-even maintenance threshold is 7,966.923bn central / 3,088.230bn adverse. Eligible evidence does not bound how much can be distributed while sustaining earnings. Reverse and residual-income checks do not resolve the selection. | OPEN → OPEN. Native no band submitted. |
| RET | Flat adverse earnings, 70.53% retention, zero credited dividends, P/B 1.0× yields 5.1889%. At 0.85× / 1.10×: 1.8248% / 7.2133%. At original 1.173493×: 8.6091%; full-retention sensitivity at that multiple: 11.5192%. | Distributions and exit change the band. No affirmatively supported choice linking funding, stress capital response and dilution to the contracted exit. Existing BR05 reports unqualified selected conservative return and its individual dependencies. | OPEN → OPEN. The diagnostic 5.19% does not by itself qualify 0/8. |
| MOS | 11,685.668 VND with retained opening impairment; setting loss to zero and re-running the retained capital-retention screen with the same operating path gives 11,197.757 VND. The supplied ~12,287 without impairment was not reproduced on this implementation. | Resetting opening book changes payout and terminal ROE. Both tested outputs are below price but no monotone upper bound is established across the unresolved regimes. Retained native code reports missing impairment qualification. | OPEN → OPEN. No 0/4 submitted. |

The gap between EPV at historical payout and all earnings distributed changes the decision. The tested returns cross 8%. The tested impairment pair alone does not establish global or even one-sided monotonicity. Numeric points were withheld on MBB under current evidence. The controlled fixture reached all three native numeric Method A outcomes (4/0/0) on deliberately supported test operands, including selected BR05 zero with an unrelated unqualified boundary; exact labels were checked by existing native code. [Controlled native results](CONTROLLED_NATIVE.json)

## I. End-to-end stages

| Stage | MBB candidate / isolated control |
|---|---|
| 1. Intake | Retained extract, pilot, market and hash-pinned FR disclosure index reused. No new data acquisition. |
| 2. Parameter preparation | Actual normalization, shares, book, Ke and historical retention assembled. Distributability, selected stress funding/exit and residual impairment not qualified. |
| 3. Calculation | EPV, reverse earnings, book roll-forward and RI recomputed. |
| 4. Scenario selection | Actual prespecified central/adverse/no-rerating comparison. Material sensitivity survives. Control selects explicit supported case independently of unqualified alternative endpoints. |
| 5. Numeric proposal | No defensible MBB band submitted. Controlled native 4/0/0. |
| 6. Native WP5 | Existing Node bridge invoked for all three MBB rows, no points. Controlled rows numeric. |
| 7. Precedence/fallback | Existing suites pass qualified B/zero precedence and actual controlled A fallback. |
| 8. Independent review contract | Actual cryptographic verification via disposable test key for the controlled outputs; invalid signature rejected as INVALID_OWNER_PROVENANCE. MBB remains unsigned. |
| 9. Research acceptance contract | Controlled WR01 consolidates 4 points, weight 20. Partial only, full score null. MBB zero independently accepted. |
| 10. FR baseline/incremental | Actual MBB disclosure plan rebuilt for March/April/November and compared to retained chronology. Controlled signed results consumed by the existing FR coordinator, zeros retained. |
| 11. Effective coverage | Controlled three numerics; real candidate zero. Original MBB Campaign V2 20/23, 34/80 stays separate. |
| 12. Company Assessment Prepare | Actual MBB Prepare returns FR_COMPANY_TRUSTED_EXECUTION_RECEIPT_REQUIRED. Controlled null receipt rejected as FR_EXECUTION_RECEIPT_REQUIRED. |
| 13. Materialization | MBB and new HNV result cannot enter materialization with no trusted accepted issuer receipt or registered prospective candidate. |
| 14. Official aggregation | No eligible new Company artifact. No official HNV score calculated. |
| 15. Isolated publication | Existing publication integration regressions exercised on predecessor fixtures. No publication or authorization subject for new HNV/MBB artifact. |
| 16. SQLite/application readback | Isolated migration and existing current publication/scoring artifact readbacks exercised. New HNV Company/readback path remains unverified due stage 12. |

## J–L. Commands, corrections, FR and regressions

- Candidate programs: python3 -B validate.py, controlled_native.py, controlled_review.py and verify_retained.py from repository root using this folder's paths. These invoke real native/scoring-maintenance modules. The controlled review signature was minted for a fixture identity with an ephemeral key; no private key or fake live acceptance is retained. [Controlled FR and acceptance checks](CONTROLLED_REVIEW_FR.json)
- TypeScript broad run: npx --no-install vitest run --environment node for the four WP5 suites plus scoring, golden, methodology validation, two TCB publication suites and three SQLite/publication integration suites. Initially 197 passed, 13 migration failures and one suite-load error. Consolidated environment correction used NODE_OPTIONS with --experimental-sqlite and --experimental-strip-types. Isolated CLI migration then applied all 28 migrations; integration rerun 18/19 passed, one existing schema/table-inventory assertion mismatch. [Test logs](TS_TESTS.txt) · [Retry](SQLITE_FINAL_TESTS.txt)
- Python FR suites: 20/20 passed, covering chronology, expiry, zero replacement, OPEN/predecessor handling and receipt enforcement. Review suite 3/3 passed after binding the normal Python module path. Campaign fixture still rejects missing FR_EXECUTION_RECEIPT_REQUIRED. Company suite 7/8; historical FPT live-registry exact owner-authority comparison rejects COMPANY_EXACT_OWNER_APPROVAL_REQUIRED. Neither discrepancy was bypassed. [Review logs](REVIEW_TESTS_RETRY.txt) · [Company logs](COMPANY_TESTS.txt)
- MBB FR disclosure baseline is 10 March 2026, distinct from 31 December financial period-end. April uses Apr 29 last trading session; November uses 30 Nov plus retrospective entitlement in its authorized research scope. Retained MBB FR checkpoints chain correctly, all MBB valuation predecessors at final remain ineffective. Replanning is not issuance of a signed FR execution receipt. [MBB FR readback](MBB_FR_READBACK.json)
- Issuer replays: FPT annual 2/0/0 and current 4/0/1, TCB current 4/0/0, ACB 2/2/0, VNM 2/0/1. All economic replay results preserved. The 27 controlled method combinations exercised all nine registered sector routes through the existing WP5 suite. HNV itself is BANK-only in this prototype. Control test success does not assert other sectors' economic validation.
- Standalone negative inputs cover invalid earnings/Ke/shares/retention, financing without a matched issue price, duplicate or unbound loss, negative return, required cutoff references and false market/share verification. Existing suites cover unsupported v2.2 scenarios, ceilings, adverse evidence, signatures and unauthorized publication. Full live qualification and full HNV consumer integration have not been demonstrated.

## M–P. Preservation, exact blocks, one approval artifact and closure

Protected digest checks passed for SQLite, registry v1.6, original signed-off grant bytes, original scorecard and the consolidated MBB review ZIP. No FR bypass, scoring write, reviewer enrollment, publication change or methodology registration was performed. June consolidated CAR/CET1 deferral is preserved. [Protection pins](PROTECTED_SHA256.txt)

Remaining blockers are the three exact economic gaps in E–H, absence of eligible independent acceptance for new MBB rows, and FR_COMPANY_TRUSTED_EXECUTION_RECEIPT_REQUIRED at the actual Company entry point. Positive controlled evidence terminates at accepted partial research/FR effective coverage, not successful new-result materialization or publication.

Consolidated draft [OWNER_AMENDMENT_CANDIDATE.md](OWNER_AMENDMENT_CANDIDATE.md), SHA-256 0838d9bc932497a082d889819274d7eb2694e5e21efb29fbd4803e512081a727. The exact hash is listed in the accompanying pin check. It specifies prospective thresholds and replacements for one Owner decision. It stays pending validation of the governed Company handoff and materials; no further economics loop started.

**BLOCKED_WITH_EXACT_DEPENDENCIES**
