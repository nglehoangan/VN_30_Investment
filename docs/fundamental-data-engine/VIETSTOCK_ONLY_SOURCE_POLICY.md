# Vietstock-only financial document acquisition

Owner reconfirmed on 2026-10-22: financial PDF/document discovery and collection use only `finance.vietstock.vn` and `static2.vietstock.vn`. Do not use issuer or exchange websites, fallback URLs or external redirect destinations. `issuer-sources.json` and `issuer-document-routes.json` are the current configuration. The old `issuerDiscoveryUrl`, `officialDiscoveryUrl` and issuer verification records have been removed from these configurations.

The TypeScript collector validates configuration, seeds, discovered links and each redirect before requesting them. The restored Python policy in scripts/lib/vietstock_source_policy.py used by tools/maintenance/download.py also validates every redirect and does not let curl auto-follow. Historical resource parsing remains available solely to replay preserved provenance; parsing a URL does not authorize fetching it. Do not execute old evidence acquisition scripts as a current collection workflow.

Use the [single-issuer evidence stage](../../skills/vn30-rollout-orchestrator/SKILL.md#capital-allocation-evidence--research-only) for retained route reconciliation and exact missing bytes. Its checks do not certify publication, complete discovery or admission. Historical Python rebuild, direct OCR and coverage commands are unavailable. Preserve existing variants and review the source page before using any OCR cell.

Coverage distinguishes retained-document coverage, original-publication evidence and formal admission. Vietstock is a third-party mirror. Its listing dates are not automatically issuer publication dates, and the user's acquisition-source choice does not activate D2 or relax AS_KNOWN/approval contracts. Current reports must not add prior issuer/HOSE evidence into Vietstock-only coverage. The 2026-10-21 PE1 package is preserved history and is superseded for current source-policy coverage by `evidence/2026-10-22-vietstock-only-source-correction/`.

Previously captured CafeF reference data and TCBS market/account APIs are separately governed and are not used as PDF collection fallbacks or counted in this coverage.
