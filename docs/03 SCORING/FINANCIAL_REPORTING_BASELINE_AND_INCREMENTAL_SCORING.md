# Financial reporting baseline and incremental scoring

Owner-approved prospective operating requirement, 2026-12-14. Applies to all VN30 constituents, 23 rubrics, seven work packages, purposes and sector routes. Read the FR01–FR12 clauses together with the governing rubric methodology and existing exact authorization. Historical workpapers and registered executable pins remain immutable.

### FR01 — Financial reporting baseline

For every requested cutoff T2, identify an eligible preceding financial reporting baseline T1.

Use an appropriate completed financial reporting period with sufficient eligible evidence to establish the initial assessment.

Prefer an existing valid assessment baseline where available.

Where the latest reporting period has not yet been publicly disclosed, use the preceding eligible financial report.

Do not require unavailable financial statements for the requested cutoff.

### FR02 — Actual disclosure date

Determine evidence eligibility using actual public disclosure dates.

Do not confuse the financial reporting period end with the date its information became available.

Never introduce look-ahead information.

### FR03 — Reuse existing baseline scores

Before initiating research or scoring, search for existing valid rubric assessments at or before the baseline.

Reuse eligible accepted scores, forecasts, calculations, evidence and methodology results.

Do not rerun a valid baseline merely because the requested cutoff has changed.

### FR04 — Establish missing baseline scores

Where no eligible baseline score exists, perform actual economic research and scoring at T1 using information available at that date.

Use approved calculations, estimates, forecasts, proxies and assumptions.

Execute every eligible approved method.

Do not stop at data readiness or evidence inventory.

Do not force unsupported numeric results.

### FR05 — Chronological incremental assessment

Identify all eligible financial disclosures and material events between T1 and T2.

Process them in chronological order.

Each assessment checkpoint must use the previous eligible assessment as its predecessor.

Do not skip the baseline and start an unrelated full assessment at T2.

### FR06 — Rubric-level incremental updates

Determine which rubrics are affected by each new disclosure or material event.

Reassess affected rubrics only.

Reuse unaffected eligible results.

Missing information for one rubric must not invalidate unrelated rubrics or stop independent eligible operations.

### FR07 — Qualified successor precedence

When a qualified new numeric result is obtained, including zero, use it as the successor to the preceding result within the applicable approved score semantics.

Preserve confirmed and provisional distinctions, methodology precedence and independent acceptance requirements.

Do not retain an older favorable score instead of a qualified adverse successor.

### FR08 — Mandatory historical inheritance

When an updated assessment cannot produce a qualified numeric result, the system must evaluate the most recent eligible preceding score for inheritance.

Historical applicability evaluation is mandatory, not optional.

Reuse the preceding result if it remains economically applicable, compatible with the governing methodology, unexpired and not materially invalidated.

Continue through eligible predecessor lineage where appropriate.

Do not require repeated research merely to reproduce an existing valid score.

### FR09 — OPEN does not erase valid historical scores

A current OPEN assessment must not automatically erase a valid preceding effective score.

Preserve both:

- Current assessment disposition.
- Applicable inherited effective score and its original provenance.

Do not convert OPEN into zero or genuine N/R.

### FR10 — Expiry, invalidation and market-sensitive updates

Never inherit a score that has expired, become economically invalid, or is contradicted by material new evidence.

Reevaluate adverse evidence, thesis invalidation, material business changes and methodology compatibility.

For market-sensitive rubrics, particularly WP5:

- Refresh eligible market price and share entitlement at the requested cutoff.
- Reuse applicable accepted valuation models and forecast assumptions.
- Recalculate price-sensitive outputs and scoring bands where possible.
- Do not blindly inherit a valuation band after a material market-price change.
- Preserve existing impairment, adverse-evidence and risk protections.

If no eligible current or inherited score exists, preserve the exact unresolved disposition.

### FR11 — Assessment lineage

Record:

- Requested cutoff T2.
- Financial reporting baseline T1.
- Reporting period and actual disclosure date.
- Intermediate assessment checkpoints.
- Original assessment identifier.
- Predecessor and successor identifiers.
- Original score date.
- Current assessment disposition.
- Effective score.
- Confirmed, provisional or inherited status.
- Evidence and methodology lineage.
- Applicability and expiry.
- Material invalidation conditions.
- Reason for replacement or inheritance.

Do not represent an inherited score as newly confirmed current-period evidence.

### FR12 — Universal mandatory execution

Enforce FR01–FR11 across every eligible scoring entry point.

The orchestrator must execute this process automatically.

The Analyst must not require a separate Owner instruction to activate baseline scoring or historical inheritance.

Preserve existing independent review, execution authorization, research coverage, official score, ranking and publication boundaries.

## Operating procedure

1. Use the single-ticker rollout entry point. The host resolves the security, sector and universe, pins the applicable rules, and discovers eligible accepted research and publication records by ticker, rubric, reporting period and actual availability. Use the latest eligible accepted reporting anchor. For initial assessment use the eligible final FY as the opening anchor, with the latest eligible interim as the opening report when no eligible final FY exists.
2. Resolve issuer reporting clocks and other material disclosure clocks using the existing source services. Index source identity, period/event date, public date, revision and reviewed dependency changes. Exclude unknown and out-of-cutoff availability. Treat an incomplete event inventory as a coverage blocker wherever it matters. Interim reports update the chronology while the audited annual anchor remains identifiable.
3. Use the chronological plan and dependency map in `tools/scoring/annual_reassessment.py`. The existing rollout queue host uses `run_financial_research` for isolated full research. Registered host adapters provide qualified evidence discovery, per-rubric economic assessment using approved native routes, exact receipt and review verification, and the rubric-specific applicability decision. The same operation binds the actual disclosure index to its identity and stores every checkpoint. A plan, trace or completed queue receipt conveys zero execution, independent acceptance or publication authority.
4. Keep successive qualified numeric results, including zero, ahead of historical carry. Carry requires affirmative compatibility, valid evidence and independent review where the route requires it. Record direct OPEN, the original accepted assessment, and a distinct inherited status. Deny expired, contradicted or materially invalidated history. Review or recalculate current market and entitlement dependencies through the approved valuation method.
5. Retain the approved method or authority blocker explicitly when an adapter cannot act. Continue independent rubrics. Existing scoped replays use their exact historical contracts. Prospective formal routes need an exact FR-bound executable and review subject before formal execution.

## Governing boundaries

The requirement makes historical applicability evaluation mandatory. Rubric contracts continue to determine when inheritance is eligible. VA24 still requires fresh price-sensitive valuation points on a changed market basis. A current provisional forecast and an inherited predecessor keep separate provenance. Undisclosed future actuals never become a prerequisite for a supported cutoff forecast.
