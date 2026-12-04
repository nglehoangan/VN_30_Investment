# TCB partial Company Assessment production resume

**Actual status** BLOCKED_AT_CA01_INDEPENDENT_REVIEW

TCB BANK, HOSE, security `2a3c69b1-08aa-473c-bbd5-92d096a0d23a`, cutoff 2026-11-30, purpose `COMPANY_ASSESSMENT_ONLY`. Resumed from the [registered profile](TCB_PARTIAL_SERVER_REGISTRATION.json). The orchestrator status check confirmed membership in `vn30-20260803-lifecycle-20261130` and returned no indexed closed lifecycle.

| Stage | Actual result |
|---|---|
| Profile and data reconciliation | Rebuilt the exact registration proposal and review request. Verified the owner receipt, its revocation status, and the admitted BANK dataset and market binding against the target database. |
| Delegation | No applicable grant registered. The signed operation allowlist covers reversible cleanup, isolated research acceptance, and isolated materialization and publication. The release adapter requires a disposable target and retains direct review and executable prerequisites. The live TCB review and release chain has no delegation consumer. |
| CA01 | [Exact independent-review request](TCB_PARTIAL_E2E_CA01_REVIEW_REQUEST.json) remains unsigned. Its canonical SHA-256 is `37124a090bb0a24a467861de4b4268ec20f0548540092fed640ca2b02a233e5c`. The route requires a trusted independent reviewer receipt and a signed decision on all 23 bound rows, followed by owner acceptance of the signed decision hash. |
| CA02 and materialization | Read-only CA02 preflight stopped on the missing reviewer binding. Formal execution and materialization await their separate authorities. |
| CA03 and readback | The governed TCB reader returned no publication. Qualification, READ and PUBLISH, and production API and website readback await the persisted card and exact release. |
| Preservation | SQLite integrity passed. Database SHA-256 remains `2b48497ea108c32a5c38a6f5908311b5c5c63ff6c6dfbaa5d4486ebd96a0323a`. Historical readers still return FPT 47/100 and ACB 40/100. Prepare verified TCB WR01 pins. |
| Cleanup and closure | Pending a qualified release and verified production readback. No cleanup subject was eligible. |

The candidate remains at 22/23 numeric, 19 confirmed current, three provisional, 43 points across 96 assessed weight, RG-RISK N/R, and null full score. Investment actionability remains blocked.

Resume from CA01 with a trusted independent reviewer receipt and the signed decision. The exact owner acceptance statement follows from the signed decision hash. The [implementation report](TCB_PARTIAL_E2E_IMPLEMENTATION_REPORT.md) records the subsequent authority statement forms. Read-only reconciliation can be replayed with:

```sh
python3 -B -m tools.scoring.vn30_lifecycle --ticker TCB --cutoff 2026-11-30 --universe-version vn30-20260803-lifecycle-20261130 --mode status
```
