# Single-issuer execution

`python3 -B -m tools.scoring.vn30_lifecycle --ticker VCB --cutoff 2026-11-30 --universe-version vn30-20260803-lifecycle-20261130`

The repository lock serializes execution. Reuse matching immutable packets only.
The last packet records the Owner decision boundary even when acceptance remains blocked.
No queue fan-out or other ticker is enabled in this release.
