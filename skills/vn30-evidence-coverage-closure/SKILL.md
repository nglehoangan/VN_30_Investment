---
name: vn30-evidence-coverage-closure
description: Close one VN30 ticker's research coverage after one evidence-improvement pass. Record supported bands, N/R, coverage bounds and future evidence without granting formal authority.
---

# VN30 evidence coverage closure

## Contract

- Accept exactly one ticker, sector, cutoff and approved universe version.
- Use `../vn30-rollout-orchestrator/references/single-ticker-contract.md` and qualified sector route.
- Reject identity, sector or coverage mismatches and ticker lists.
- Submit multi-ticker work individually through the sequential orchestrator.
- Reuse admitted facts and S1-S5 evidence. This pass grants no formal score or publication authority.

## Review once

1. Pin admitted dataset, cutoff, sector, methodology and evidence hashes.
2. Review every applicable rubric once.
3. Reuse retained evidence before public search.
4. Apply approved public-data route/stopping rule in `docs/03 SCORING/PUBLIC_DATA_PROXY_SPECIFICATION_23_RUBRICS.md`.
5. Allow at most one evidence-improvement round where an eligible disclosure could change a band.
6. Record source, SHA-256, date, scope, locator, rationale, counterevidence, confidence, missing fields and reassessment trigger.
7. Preserve private-data optionality; public proxies do not become certain private facts.

For BANK estimates, separate direct facts, estimates, funding assumptions, RWA/capital sensitivity and observed versus potential losses.

## Dispositions

- `VERIFIED`: evidence supports band and point under exact rule.
- `CONSERVATIVE`: evidence supports bounded range and approved lower supported point.
- `NOT_RATED`: null points when neither band nor point is defensible.
- Real zero requires evidence for the zero-point band.
- Preserve genuine `N/R` when missing uncertainty could reverse the conclusion.
- Keep economic conclusions separate from formal closure.

For partial research:

- confirmed points = sum rated points;
- rated coverage = rated maxima/applicable maxima;
- remaining N/R weight = sum unrated maxima;
- bounds = confirmed points through confirmed points plus unrated maxima;
- no full official total for incomplete result.

## Category routes

Load only the relevant approved baseline:

- `docs/03 SCORING/WP2_FINANCIAL_HEALTH_AMENDMENT_v1.0.json`
- `docs/03 SCORING/WP2_FINANCIAL_HEALTH_ANALYST_RISK_v1.2.json`
- `docs/03 SCORING/WP3_GROWTH_QUALITY_AMENDMENT_v1.0.json`
- `docs/03 SCORING/WP4_INDUSTRY_COMPETITIVE_POSITION_AMENDMENT_v1.0.json`
- `docs/03 SCORING/WP7_CAPITAL_ALLOCATION_AMENDMENT_v1.1.json`
- `docs/03 SCORING/REASONED_ECONOMIC_JUDGMENT_v1.0.md`
- `docs/03 SCORING/PUBLIC_INFORMATION_FINANCIAL_ANALYST_STANDARD_v1.0.json`
- `docs/fundamental-data-engine/vn30-research-consolidation/fa01-fa05-v1.0/VN30_UNIFIED_RESEARCH_METHODOLOGY_v1.0.md`

Preserve direct N/R, analyst Method A/B, historical points and current applicability separately.

## Handoff

Save one immutable closure and compact evidence index under execution ID. Report supported bands, coverage/bounds, verified evidence, unresolved dependencies, future reassessment trigger and remaining authority gates.

Use `../vn30-structural-nr-remediation/SKILL.md` only for repeated structural `N/R`. A later report starts a separate reassessment.
