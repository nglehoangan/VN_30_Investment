# Contract boundary audit

| Existing boundary | Classification | SEP treatment |
|---|---|---|
| CurrentPurposeScoring.authorize checks M1, exact dataset lineage, reviewer and executable | Legacy scoring and authority | Legacy code and sealed hashes retained. Separate Company Assessment qualification decouples M1 clearance and preserves exact review, evidence and scope. |
| Current scorecard requires RG-RISK to equal adopted residual risk | Legacy rubric integrity and investment safety | Legacy rule unchanged. Company Assessment preserves rubric-level evidence and disclosed formal M1 separately. |
| Decision Framework §4 and Risk Policy §11, STOP-BUY and portfolio controls | Investment safety | Unchanged. This work does not adopt any M1 gate or write an investment decision, including risk-reducing actions. |
| Ranking engine requires Stage 0, veto, membership and compatible Investment Score | Ranking and investment safety | Unchanged. A company-only record has no legacy totalScore, no ranking permission, and no investment actionability. No ranking registration. |
| Existing current publication requires exact materialized subject and catalog authority | Publication integrity | Legacy service and registration unchanged. Company Assessment needs its exact separate release subject after authorized materialization. |
| Dashboard, detail and API consume legacy result shapes | Technical and presentation | Current readers unchanged. No candidate is exposed in website results. A later authorized Company Assessment release must use its separate label and disclose the full provisional lifecycle and M1 status. |
| SQLite current score and analytical catalogs | Shared storage | Inspected read-only. No new permanent store, migration, historical deletion or active-index changes. |

The legacy scoring and ranking documents describe the Investment Score and investable Top 10. SEP’s company-only purpose preserves those legacy meanings and Risk Policy enforcement. Existing publisher and UI still need a governed Company Assessment integration before an approved candidate can be released. This task reached the independent review requirement before that integration or any production write.
