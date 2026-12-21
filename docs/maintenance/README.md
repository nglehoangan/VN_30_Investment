# Maintenance records

See [shared tools and storage conventions](../../tools/maintenance/README.md),
[script retirement and retained commands](2026-11-19/SCRIPT_RETIREMENT.md), and the [2026-11-18 cleanup report](2026-11-18/REFACTOR_REPORT.md).

This directory records engineering cleanup. Approved research, source authority, scoring authority and publication evidence retain their original identities and locations.

## System Maintenance backlog

[TD01–TD04](SYSTEM_MAINTENANCE_BACKLOG.json) have separate maintenance entries under the 2026-11-30 FPT closure. The original records remain unlocated, so their descriptions, severity, dependencies and original references are pending. The routing entries trace to the FPT lifecycle approval.

## Owner backup removal — 2026-11-19

The owner explicitly requested deletion of existing backups and archives. `backups/` and `data/deployment-backups/`, including the cold presentation ZIP and its manifest, were removed. The 2026-11-18 archive recovery instructions are historical; those copies are no longer available. Live database and source PDF/JSON were preserved. See [removal receipt](2026-11-19/BACKUP_REMOVAL.json). This records removal of existing copies and does not waive backup prerequisites for a separately authorized future deployment.

For ticker-facing failures use the [VN30 lifecycle maintenance classifications](../fundamental-data-engine/wp5-bank-v30-release/VN30_SCORING_LIFECYCLE_SIMPLIFICATION_v1.0.md#system-maintenance). Preserve any unchanged reviewed scorecard and resume at the affected checkpoint.

Current Snapshot Scoring has a separate provisional preparation and host-verified receipt consumer. See the [policy and enrollment boundary](../fundamental-data-engine/wp5-bank-v30-release/VN30_CURRENT_SNAPSHOT_SCORING.md).

Validate snapshot mutation and website replay with `VN30_RUN_SNAPSHOT_HTTP_TEST=1 python3 -B -m unittest discover -s tests/unit -p 'test_vn30_snapshot_release_e2e.py'`. The test launches a temporary loopback Next.js server and writes only to a disposable SQLite backup. The app keeps the historical Company reader when no snapshot registration exists. The user-space release verifies its signed registration and receipt derivation before serving a score. User approvals remain subject to expiry and revocation on replay.

### Local publication website cutover

The canonical website origin is `http://127.0.0.1:3000`. Start it from the retained repository or a durable qualified build directory using the pinned Node release and the existing production SQLite destination. Use a user-level launchd job with a durable working directory and absolute executable paths. A disposable worktree or temporary wrapper is not a restartable deployment.

Before replacing the listener, stage the updated reader on a separate loopback port. Verify the dashboard, holdings and transactions, each existing issuer's publication content, and the expected API identities. Retain the exact prior launch configuration, executable and runtime files and verify they can restart. Do not unload the only running job when its wrapper is missing or the replacement fails legacy publication replay.

When a release is already committed, use the read-only Company publication replay and the configured website readback. Verify the existing publication hash at the approved origin before closing the lifecycle. A staging-port response does not change the authorized origin.

### Active canonical website

The installed user LaunchAgent is `local.vn30.website` in `~/Library/LaunchAgents/local.vn30.website.plist`. It runs `scripts/start-vn30-website.py --port 3000` with a durable Node 22.23.2 executable in `~/Library/Application Support/VN30/website`. Inspect with `launchctl print gui/$(id -u)/local.vn30.website` and restart with `launchctl kickstart -k gui/$(id -u)/local.vn30.website`. The retired TCB-only job must remain unloaded.

The unified reader dispatches the original FPT and TCB contracts to their recovered read-only verifier trees and checks their retained publication hashes. ACB verifies the original CA02/CA03 registration, runtime pins and catalog, resolving the recovered reader's local SQLite path to the registered production file before replay. VNM uses its archived PUB-04 reader. Current Snapshot publications use the existing signed snapshot release consumer. ACB/FPT/TCB remain distinct from Current Snapshot scoring.

Retain the recovered source trees under `~/Library/Application Support/VN30/website/legacy`. The ten ACB runtime artifacts are retained by their existing SHA-256 under `acb-qualified-assets` in the same directory. Startup verifies the retained bytes and restores missing copies at the exact original release paths; drift stops startup rather than accepting a different build. The rollback LaunchAgent profile is retained in that directory. Its restartability was tested on port 3002 with the same read-only database and publication checks before unloading the old wrapper.

A committed Current Snapshot requires read-only replay: load the host registry, call `vn30_snapshot_release.execute(entry, PRODUCTION, write=False)`, and verify the result with `verify_website(entry["registration"]["websiteOrigin"], ticker, publication)`. The canonical site must match the full publication object from SQLite. A deployment retry must not rerun receipt issuance or publication.

The ACB `Clock`/`Instant` diagnostics remain in the [maintenance backlog](SYSTEM_MAINTENANCE_BACKLOG.json). They block a clean repository typecheck and builds that require it. Approved website readback replays the retained releases without invoking the affected admission adapter. The next issuer's evidence preparation and registered snapshot publication reader do not depend on those two assignments.

### Blocker prevention audit

The [existing maintenance registry](SYSTEM_MAINTENANCE_BACKLOG.json) records the MBB blocker history, exact recovery contracts, automated coverage and open limitations. The [audit and replay evidence](MBB_BLOCKER_PREVENTION_AUDIT.md) distinguish live read-only verification, actual fixture results and future issuer prerequisites. Failed identity, grant, clock, executable and source checks remain fail-closed.

## Unified Trusted Operator v1.0

[Operator enrollment, scope and recovery](uto-v1/README.md) · [VCB intake](uto-v1/wr01-VCB-2026-11-30.subject.json) · [Validation record](uto-v1/ACCEPTANCE.json). Track shared host enrollment and independent platform acceptance under VN30-UTO-01 in the maintenance backlog.
