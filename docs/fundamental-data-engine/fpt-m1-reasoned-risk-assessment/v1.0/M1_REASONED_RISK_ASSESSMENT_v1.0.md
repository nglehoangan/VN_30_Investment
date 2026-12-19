# M1 Reasoned Risk Assessment v1.0

The method supports issuer risk judgment under the pinned Decision Framework §4 and Risk Policy §11. It adds a pilot validator and leaves the formal gate and existing executable authority unchanged. The analyst assesses the criteria. The validator checks source identity and lineage, reproducible arithmetic, visible assumptions, requirement coverage, materiality consistency and the precedence of candidate outcomes.

| Type | Content |
|---|---|
| E1 | Retained direct observations. Pin source bytes, exact JSON pointer, date, issuer, scope and unit. Unknown observations may retain explicit null without counting as verified funding. |
| E2 | Derived calculation with explicit operands, scope, unit and result. |
| E3 | Analyst estimate or scenario with assumptions, uncertainty and input references. A retained model path and pointer can bind the exact scenario. |
| E4 | Reasoned judgment with affirmative support, material counterevidence and a link to a policy criterion. |

An unresolved issue includes missing information, transmission, severity, plausibility, mitigants, whether it changes the conclusion, and a trigger. The classifications are NON_MATERIAL_LIMITATION, MATERIAL_BUT_BOUNDED, MATERIAL_OUTCOME_UNRESOLVED and AFFIRMATIVE_VETO_EVIDENCE. An unresolved material veto maps to PENDING. An active veto requires affirmative evidence. CLEAR requires defensible affirmative support. No model ratio becomes a policy threshold. A hypothetical resource or arithmetic derived from it cannot fill the affirmative observed survivability basis.

A submitted Reviewer record binds the exact analyst digest, distinct reviewer identity, all criteria, disposition and revision (0 or 1). For rejected/revision-required records, each finding provides a requirement, disputed judgment, inspected evidence, defect, impact and minimum correction. MR01–MR08 respectively concern source, arithmetic, scope/time/unit, material assumptions, counterevidence, policy consistency, material insufficiency, and authority/lineage/review. The validator checks the submission contract. A role label is not proof of trust or independence. Formal review acceptance and M1 adoption require an actual trusted receipt and existing formal authority.

Run from repository root with one ticker, cutoff and sector. The FPT paths below are historical inputs. For another authorized case supply its own pinned analyst packet, universe and values.

```sh
D=docs/fundamental-data-engine/fpt-m1-reasoned-risk-assessment/v1.0
python3 -B tools/scoring/vn30_m1_reasoned_risk.py \
  --ticker FPT --cutoff 2026-11-13 --sector INDUSTRIAL \
  --universe-version vn30-20260803-reviewed-20261115 \
  --analyst "$D/FPT_M1_ANALYST_ASSESSMENT.json"
```

Use the optional `--reviewer PATH` for an actual structured reviewer submission. Validation emits unadopted existing-shape external gate candidates, preserves the detailed Decision Framework state, and has no DB or production writer. Review the current and historical scope using the approved evidence, then stop on a defended outcome or a decisive missing dependency. FPT is the only actual pilot qualification in this package.
