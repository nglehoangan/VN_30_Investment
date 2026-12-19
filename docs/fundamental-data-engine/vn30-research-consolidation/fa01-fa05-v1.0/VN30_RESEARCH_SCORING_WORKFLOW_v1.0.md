# Single-ticker VN30 research scoring workflow v1.0

1. Validate exactly one ticker and cutoff against a pinned universe. Resolve exchange, security identity, sector, methodology and permitted mode.
2. Discover ticker-scoped retained inventories. Inspect observations and extracts, derive eligible inputs, and qualify scope, time, issuer, units and hashes. Acquire only separately authorized and necessary evidence.
3. Freeze eligible inputs. Resolve detailed, approved proxy and bounded/REJ routes under the rubric matrix and current sector rules.
4. Analyst proposes bands or N/R with adverse evidence and confidence. Reviewer challenges the economics and records at most the authorized revision cycle.
5. Validate exact reviewed results. Resolve dated historical versus current applicability. Record the direct and Effective Score separately.
6. Use existing Prepare, Adoption, Preflight and Scoring contracts as bound by the relevant adapter. Preserve required data/assessment checkpoints before the consumer step.
7. Aggregate research using canonical weights and visible provisionals. Generate the read-only scorecard, pending register and hygiene index. Submit to owner review.

The read-only front door is implemented. Existing FPT exact-scope and formal issuer adapters remain subject to their original pins. A general economic worker from arbitrary ticker + cutoff to a scored research result is **not registered**. Sector enum validation and route guidance do not establish a qualified economic worker for that sector. The successful dry-run stops before any financial assessment. Full and incremental execution require future scoped authority and a registered adapter.

## Failure handling

| Condition | Handling |
|---|---|
| Invalid or repeated ticker, ambiguous ticker, missing/invalid cutoff | Reject at CLI or single-ticker guard. |
| Outside retained membership coverage | Record unverified membership. Do not infer exclusion or extend coverage. |
| Unsupported methodology or sector mismatch | Reject. Manual sector selection must be registry-eligible and supported by actual research scope. |
| Missing retained inventory | Prepare for explicit approved sector only, report inventory required. No default evidence or download. |
| Source qualification/data insufficiency | Preserve predicate and pending dependency. Consider admissible derivations and exact approved routes. |
| Material corporate action or changed perimeter | Require dated economic validation and applicability review. |
| Research/formal authority denied | Record denied purpose separately; no economic score, adoption or fallback from that denial. |
| Reviewer rejection | Keep challenged band and impact. One bounded revision if specifically supported. |
| Genuine N/R or partial coverage | Null for unrated; keep assessed points/rated weight; no normalized full score. |
| Expired or invalidated provisional point | Keep historical origin and reassess eligibility; direct N/R stays visible. |
| Publication denial | Review or readback only. Existing authority gate remains closed absent exact authority. |
| Interrupted execution | Inspect existing checkpoint and reconcile side effects before retry. Replay only the same authorized identity. |

[Single-ticker guide](VN30_SINGLE_TICKER_EXECUTION_GUIDE.md) · [Readiness matrix](VN30_ROLLOUT_READINESS_MATRIX.json)
