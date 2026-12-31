# Research only · 30 November 2026
Universe `vn30-20260803-lifecycle-20261130`. Each row is **BLOCKED_WITH_EXACT_DEPENDENCIES**. All 24 completed DATA_COLLECTION. Resume INPUT_VALIDATION. No later stage receipt exists.

For every row the annual baseline is unestablished. Assessed points, Effective Score and weighted coverage are unavailable. Numeric 0/23, inherited 0, genuine N/R 0, individually evaluated OPEN 0. All 23 are blocked before evaluation. Economic outcomes remain open. No methods were exhausted. No AI review ran, no Owner subject qualified and nothing was published. Counts describe this run only.

Posting dates below are reviewed issuer dates in 2026, not scoring dates. A = FY2025 audited annual, Q = quarter, H = reviewed interim. Match refers to retained FY25 manifest versus extraction. Links open exact run logs. [Per-rubric gates, checkpoint paths and dependencies](dependencies.json).

|Issuer|Registered sector|Postings|Match|Discovery entries|Prior issue|Seconds|
|---|---|---|---|---:|---|---:|
|[BID](BID.log)|BANK|A03-30, Q06-30→07-30, I08-18|True|14|Bank|1.47|
|[CTG](CTG.log)|BANK|—|True|14|Bank + CTG|0.46|
|[HDB](HDB.log)|BANK|—|True|13|Bank|0.46|
|[LPB](LPB.log)|BANK|—|False|10|Bank|0.46|
|[SHB](SHB.log)|BANK|—|True|10|Bank|0.46|
|[SSB](SSB.log)|BANK|—|True|13|Bank|0.47|
|[STB](STB.log)|BANK|—|True|13|Bank|0.47|
|[VIB](VIB.log)|BANK|—|True|28|Bank|0.46|
|[VPB](VPB.log)|BANK|—|True|11|Bank|0.49|
|[MCH](MCH.log)|RETAIL|A03-02, Q03-31→04-24, Q06-30→07-27, I08-07|True|11|Sector|0.5|
|[SAB](SAB.log)|RETAIL|A03-26, I08-28|True|7|Sector|0.53|
|[MWG](MWG.log)|RETAIL|—|False|9|Sector|0.48|
|[GAS](GAS.log)|UTILITIES|A03-04|True|8|Sector|0.48|
|[BSR](BSR.log)|ENERGY|—|True|7|Sector|0.47|
|[HPG](HPG.log)|MATERIALS|I08-28|True|7|Sector|0.55|
|[GVR](GVR.log)|MATERIALS|—|True|9|Sector|0.48|
|[SSI](SSI.log)|SECURITIES|—|False|3|Sector|0.54|
|[TCX](TCX.log)|SECURITIES|—|False|2|Sector|0.47|
|[VHM](VHM.log)|REAL_ESTATE|I08-29|False|21|Sector|0.48|
|[VRE](VRE.log)|REAL_ESTATE|—|True|7|Sector|0.47|
|[VJC](VJC.log)|INDUSTRIAL|A03-30, I08-28|True|9|Sector|0.47|
|[VPL](VPL.log)|REAL_ESTATE|—|True|7|Sector|0.46|
|[MSN](MSN.log)|RETAIL|A03-13, Q03-31→04-24, Q06-30→07-27, I08-07|True|21|Sector|0.48|
|[VIC](VIC.log)|REAL_ESTATE|—|False|9|Sector|0.48|

## Shared dependencies and Owner package

* All runs returned `FR_NATIVE_BUNDLE_REQUIRED`. The retained Vietstock discovery entries are candidates. No checkpoint contained bound documents. The separate financial planner returned `FR_INVENTORY_INCOMPLETE` for every issuer. Resolve issuer posting dates where absent, consolidated scope, hashes, revisions, Q3 and material events through cutoff. Use the [reviewed page references](../../../../docs/maintenance/vcb-20261130/root-production/disclosures/REPORT.md) and issuer paths in dependencies.json. Retrieval dates cannot establish publication.
* Six unmatched issuers need annual manifest reconciliation. Preserve original units and check extraction against the exact version. Retain [BID’s preliminary GQ-HIST 2/5](../resume-20261229/BID/SCORECARD.md) separately. Its challenged growth band has no eligible carry.
* Earlier [queue findings](../../../../docs/maintenance/vcb-20261130/root-production/QUEUE_RESULTS.json) require rechecking before execution. Bank denotes SG01_NATIVE_CATALOG_PIN_DRIFT. Sector denotes GOAL_SECTOR_NORMALIZATION_ADAPTER_UNREGISTERED. CTG also has PROVIDER_NORMALIZATION_INCOMPLETE. Prior market and actions collection windows were incomplete. Bind CafeF raw close and effective share events or document S4 limitations. No matching WR01 grant was registered for these issuers. Verify exact scope where required.
* Owner decisions ready **0**. No candidate hashes, signatures or approvals requested. Keep TCB separate. VNM has an archived [PUB-04 passing readback](../../../../docs/fundamental-data-engine/vnm-pub04/2026-11-18/GOVERNED_READBACK.json) but no entry in [current history](../../../../config/vn30-publication-history.json). Live display remains unverified.

## Resume

Evidence readiness uses reviewed annual posting first, then posting count, then manifest match, with original order breaking ties.

MCH → MSN → BID → SAB → VJC → GAS → HPG → VHM → CTG → HDB → SHB → SSB → STB → VIB → VPB → BSR → GVR → VRE → VPL → LPB → MWG → SSI → TCX → VIC

Bind a verified `vn30-fr-native-inputs-v1` bundle with disclosureIndex, indexHash and dated rubric evidence. Place inputs.json at the exact manifest path in dependencies.json with identity, analyst, sourceCheckpoint from the log, nativeBundle path and SHA-256, s4Review or explicit S4 limitations. Follow the [contract](../../../../skills/vn30-rollout-orchestrator/references/queue-contract.md). From repository root run separately in the order above, replacing MCH with one symbol each time.

```sh
python3 -B -m tools.scoring.vn30_lifecycle --ticker MCH --cutoff 2026-11-30 --universe-version vn30-20260803-lifecycle-20261130
```

Reuse unchanged checkpoints. Review the exact scoring digest independently before preparing any Owner subject.

## Measurement

24 successful CLI returns in 12.54 summed wall seconds, excluding the initial sandbox-denied BID attempt. No prior issuer-stage checkpoint reused. 24 retained annual research files and 24 disclosure inventories consulted. Provider session through 2026-12-30T15:29:24.854Z UTC snapshot, excluding finalization. 23 tool calls through sampling. No issuer attribution.

|Metric|Campaign|Compact benchmark|
|---|---:|---:|
|Fresh|33698|710|
|Cached|687560|716373|
|Input|721258|717083|
|Output|3788|63|
|Reasoning|52|0|

The [benchmark](../../../../docs/maintenance/token-efficiency-v1/live/REPORT.md) covers three bounded reads. Different workloads prevent a savings estimate.
