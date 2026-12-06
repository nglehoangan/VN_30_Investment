# RG-RISK WP6 successor · Implementation and validation report

**2026-12-05 · Isolated candidate · Activation blocked**

The bounded cycle implemented the WP6 v2 candidate and validated the retained production baselines, historical scoring replays, SQLite integrity and focused rules. The retained inputs did not produce independently reviewed successor assessments in this cycle. Full successor regression and activation remain open. The unchanged historical scores are evidence of preservation.

## Methodology inventory before and after

| Before | Candidate disposition |
|---|---|
| WP6 Method A structured assessment and Method B detailed evidence | One RG-RISK evaluator uses canonical bands, sector-normalized channels, distinct ownership and loss consequences, dated evidence, adjacent-band review and common confidence. Band 4 adds cutoff effectiveness, primary detailed evidence and the canonical maximum prerequisite. Preserved original WP6 modules and hash-pinned execution. |
| REA residual-risk and PA public-information fallback | Merged evidence, counterevidence, independent bound review and modeled downside checks into the direct candidate. For 2–3, factual implemented mitigation can qualify with defensible bounds and an explicit assessment of the knowledge gap. Planned controls provide no such credit. PA and REA executables and their CA-DIST consumers are preserved. |
| WP6 carry, BANK freshness-only and ABC03 retention contracts | Historical contracts remain available at their exact versions. A candidate Effective Score consumer returns direct numeric points first, including 0. It can pass a bound reassessed BANK result to the existing ABC03 validator when separate trusted direct linkage exists. The consumer also accepts an explicit ABC03 NOT_RUN retention-only request under the original trust checks. The successor freshness-only bridge and real-issuer lifecycle validation remain outstanding. |
| Historical issuer-specific executables, registry and skills | Retained executable modules are unchanged. Research registry v1.4 makes WP6 v2.0.0 available for explicitly isolated Prepare only. The existing single-ticker Prepare and skills recognize BANK, TECHNOLOGY and the existing RETAIL registration mapped to Consumer evidence. The prospective slot is empty and fails closed. No scoring authority follows from preparing a job. |
| Formal M1 Risk Policy, ranking and portfolio authority | Formal gates, established read paths and publication bindings remain in their existing consumers. Candidate results carry no production eligibility or publication authority. |

**Candidate identity** is `wp6-risk-governance-research-v2.0.0` under WP6. There is no approved v2 active selection. The candidate consolidates decision checks without deleting duplicated validators still required by exact historical replay. Sector coverage, ownership, chronology and independent review remain binding. Multiple materially conflicting channel outcomes lead to a blocked or N/R result, depending on whether the issue is input qualification or economics.

## Real-issuer results

| Scenario | Verified retained outcome | Successor result and exact outstanding input |
|---|---|---|
| VNM legacy · October 30 | 1/4. Ran the original current scoring calculation with the retained original operational clock and matched the exact publication-bound card hash and all 23 rubric rows. | Legacy-only replay. |
| VNM cutoff-eligible view · October 30 | The retained RG-RISK research estimate has no published-at timestamp and first workflow availability is November 18. | Blocked. That estimate cannot anchor cutoff-date factual exposure. Needs an extraction from eligible retained source facts with cutoff availability, residual loss transmission and independently bound review. This is a difference in temporal eligibility, with no replacement score. |
| ACB · November 30 | 2/4 confirmed current. Original PA runner matched the complete retained result byte for byte, including CA-DIST provisional 0. | Blocked. The retained regulation, operational and cyber packet identifies plausible mechanisms and implementation but leaves material downside unquantified, including broader outage and cyber loss. Requires qualified scope-specific bounds and reviewed successor lineage. The historic PA result remains accepted. |
| FPT · November 13 | 1/4 confirmed current. Original WP6 validation produced the exact retained result, including the one revision and rejection of stale control credit. | Blocked. Use the retained FX/delivery freeze, sector coverage and reviewed distinct consequence/ownership crosswalk. The revised legacy proposal names FH-BS ownership for the FX channel and distinguishes an incremental currency consequence; mapping it to the successor requires explicit attribution in a successor-bound review. No new credit from FY hedge outcomes. |
| TCB FY2025 annual | Historical 2/4 at confidence 6/10. Replayed the accepted annual subject via the retained final-three runner. Exact acceptance payload hash dd57f315d586b7c07a4a12a805bed01a5b468c7350970b4a7b202bb329878bf5 reproduced. | Blocked for a v2 annual result. Approved retrospective economics, original outcome provenance and successor review are distinct. No authenticated original outcome-receipt ordering for ABC03. Retained FY2025 economics remain accepted. |
| TCB · November 30 | Genuine N/R. The retained final-three runner reproduced the older 41/94 predecessor exactly. The current 43/96 published partial scorecard separately confirms direct and effective RG-RISK null. | Blocked as an independently reviewed v2 case. The retained handoff leaves incremental depository/shared control scope and possible loss insufficiently bounded and its review unsigned. This supports the historical N/R judgement and does not establish an approved v2 result or carry. |

The new tests exercise retained proposal compatibility and fail closed under incomplete normalization and successor review. They do not establish a new numeric comparison or genuine successor N/R in those cases. The original approvals bind the predecessor packets. A successful independent review must bind the exact converted v2 proposal. No successor score difference has been accepted or inserted into the 23-rubric outputs.

## 23-rubric, architecture and database results

| Issuer | Published card read from isolated SQLite backup | RG-RISK direct |
|---|---:|---:|
| VNM | 23 rows, 43/100 | 1 |
| ACB | 23 rows, 40/100 | 2 |
| FPT | 23 rows, 47/100 | 1 |
| TCB | 23 rows, 22 rated, 43 assessed points/96 assessed weight, full score null | N/R |

All 92 rows in the four retained cards had unique rubric IDs per card. Recomputed rated weights and points matched the published totals. Verified SQLite body hashes and exact production card identities. A read-only backup of `data/vn30.sqlite` passed `PRAGMA integrity_check` and `PRAGMA foreign_key_check`. Compared logical protected rows between source and copy and before and after archival checks, including seven current score artifacts, five analytical artifacts and two dependency releases. Retained ACB V4 and FPT/TCB artifacts were included in the protected rows. No live scoring, writes or new releases were performed. The loopback publication endpoints could not be reached on port 3000. The database and retained receipts were verified, including the exact ACB, FPT and TCB persisted scorecard hashes and the VNM published calculation hash. Live HTTP rendering remains unverified.

The 23-rubric work verified as-issued artifacts and exact calculation/replay outputs where specified above. A complete successor-based 23-rubric regression remains gated on qualified issuer inputs. No completeness claim is made for a v2 pass across the four companies.

### Tests

- Focused Vitest and existing formal-scoring integration in the Node environment passed 123/123. They cover bounded implementation, maximum-band safeguards, direct zero, confidence, duplicate loss, invalid cutoff evidence, review binding, sector coverage, deterministic replay and the retained BANK freshness/ABC03 tests.
- Single-ticker Prepare selected the isolated candidate for VNM (registered RETAIL mapped to Consumer), ACB and TCB (BANK), and FPT (Technology). The same path denied prospective dispatch with `RG_RISK_METHODOLOGY_UNAVAILABLE`. Preparation conveys no executable grant.
- Selected Python rollout, annual reassessment and membership suites passed 37/37. Changed TypeScript files passed ESLint. Repository typecheck reports two `Instant` type errors in `app/server/acb-bank-admission.ts`, also observed on the pre-integration typecheck. The full repository Vitest run completed with 3,236 passed, 61 failed and 42 skipped tests. Failures included retained bootstrap, portfolio/market source, migration, backup and review-lineage suites. The default jsdom run also failed three formal-scoring cases that passed under Node in the focused run. Standard boundary and smoke script paths also need reconciliation with the checkout.
- Retained VNM, ACB, FPT and TCB replay invocation evidence is reproducible with the new retained replay test, the ACB public-information runner, the FPT WP6 validator with `--ticker FPT`, and the TCB final-three runner. Replays read retained sources. Candidate qualification never treats a historical approval as a successor review.

## Final activation approval subject

**Status: unavailable pending complete validation.** The exact byte-pinned candidate below is for implementation review. It is not an activation request. The eventual approval subject must bind the registry change selecting the WP6 version, its exact executable and trust-adapter manifest, the qualified sector mappings, the 4-issuer successor regression digest (six scenarios), the 92-row comparison digest, DB/publication preservation, and the accepted residual limitations. Resolve or explicitly disposition repository failures before producing that subject. Any future approved activation applies to prospective RG-RISK research selection only. Existing assessments, approvals and publication identities stay on their original versions.

- `3398659f29296d2374e761927d119a08bd6e810f5bc99259a8b2fcc09a742bbd` · `docs/fundamental-data-engine/vn30-research-consolidation/system-consolidation-v1.0/RG_RISK_CONSOLIDATION_CIO_REVIEW.md`
- `11de05b15d2f2f3513bae258893c692e469e2ba0da7096680ff4f7b388fd3515` · `docs/fundamental-data-engine/vn30-research-consolidation/fa01-fa05-v1.0/VN30_RESEARCH_METHODOLOGY_REGISTRY_v1.4.json`
- `acdbafeb9b88f299bebd588429fd4944674f9b3306a6da35c9997ebf3ba28878` · `src/domain/current-scoring/rg-risk-successor.ts`
- `85d8cf29c357ed48affbc9292e3f768db59ba945f986372c6162aaf922220559` · `src/domain/current-scoring/rg-risk-effective-score.ts`
- `1d27b702e23f6644143b91ad640576c6bde5303a8fd897258cddc3702cafff66` · `skills/vn30-rollout-orchestrator/scripts/runtime.py`
