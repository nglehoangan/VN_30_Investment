# FPT final full-application runtime verification

**FPT_COMPANY_ASSESSMENT_PUBLISHED_NON_ACTIONABLE.** The full Next.js App Router on Node v22.23.2 served the already-published FPT Company Assessment. The [FPT page](http://127.0.0.1:3000/company-assessment/FPT), [FPT API](http://127.0.0.1:3000/api/company-assessment/FPT) and dashboard returned HTTP 200. Chromium verified the rendered data and navigated from the dashboard to the FPT page using the new link. Production here refers to the configured local SQLite records. The verified web process is the full local Next.js development runtime on those records.

## Result and approval integrity

FPT **47/100**, cutoff **13 November 2026**, 23/23 effective, 16 confirmed-current at 31/72 and seven provisional at 16/28. Category totals are BQ 14/25, FH 7/15, GQ 8/15, IC 5/10, VAL 5/20, RG 4/10 and CA 4/5. The API object exactly matched the governed readback. Chromium verified the method/review disclosures, 23 rubric rows, historical CA-REINV 1/2 with current N/R, uncertainty and restrictions. Formal M1 remains PENDING, Hard Veto PENDING, formal residual risk NOT_RATED, analyst ELEVATED_WEAK, investment actionability BLOCKED and ranking INELIGIBLE.

- Publication ID: fpt-company-2026-11-13-b4582df36439924b
- Scorecard SHA-256: 519ebafa5e7b2b86679a516ec38742c70f5d5a1b5c5607d5919665ccce4cd937
- Publication SHA-256: 1aa03435093bd9764d80fcb2b2ff83da63e66c96d9458a1136668449b021c733

CA-01, CA-02 and CA-03 passed governed replay. SQLite quick_check passed. Compared with the hash-verified pre-materialization backup, every pre-existing score and analytical catalog row remained identical; exactly one FPT successor and one catalog entry exist. FPT V8 and other issuer records are preserved. This verification made no score or publication writes. [Final B01–B10](FPT_CONSOLIDATED_BLOCKER_REGISTER.json) · [End-to-end receipt](FPT_CONSOLIDATED_END_TO_END_VALIDATION.json) · [HTTP and Chromium receipt](FPT_WEBSITE_VERIFICATION.json)

## B10 diagnosis and remediation

The measured cold route compile took about 43 seconds for the API and 78 seconds for the page. The earlier request deadlines could expire before compilation finished. The warm page served in about 164 ms. The installed Node 22.12.0 was also outside the repo engine range. Verification used an official checksum-verified Node 22.23.2 binary in a temporary directory, pnpm 10.34.5, Next 16.3.4 and Node SQLite 3.51.3. The supported runtime and longer browser deadline were used together. The evidence does not isolate Node as the sole cause. No lockfile, dependencies, runtime guards or approved executable code pins changed.

The documented production build still stops at db:generate with MODULE_NOT_FOUND for the retired scripts/database.mjs, even on Node 22.23.2. The standalone typecheck repeated five baseline errors: ACB Instant mismatches at app/server/acb-bank-admission.ts:73 and :97, and three missing retired imports in debt-metric-contract-proposal.test.ts, di-governance-closure.test.ts and tcx-ket-vang-targeted.test.ts. The packaged production build was not verified. Fixing it requires a supported replacement for the retired generation entry point, review of its package-manifest authority impact and resolution of the five typecheck issues. No check was suppressed.

The dashboard previously lacked a direct Company Assessment link. Commit **f5a9994** adds the link in src/ui/navigation.ts. The file is outside the current exact executable manifest, and executable authorization and catalog replay were verified again after the change. 33 formal Node tests and 29 dashboard UI tests passed. CURRENT_PARITY_PASS. No ranking entry, actionability grant, new score, duplicate publication or push. The original pre-approval receipts remain preserved. [Historical closure](../FPT_CONSOLIDATED_BLOCKER_RESOLUTION_FINAL_REPORT.md)
