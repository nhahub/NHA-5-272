# Final integration and submission audit

The owner refreshed the renamed trial in Desktop. Its live engine matched the release baseline for all 213 measure results (71 measures in three contexts), all 27 table counts, 32 relationships and eight measure folders. Mugs billed 3,172,130.00. Mugs and Novelty Items together billed 34,880,309.65 across 91 distinct items.

The local warehouse is `SupplyChainWarehouse` on `OMAR\SQLEXPRESS` (database ID 12). The authoritative model uses 14 direct SQL imports and nine supporting queries. The development PBIP and submission PBIX both reopened successfully on this connection.

**30 November 2026. The packaged import is ready for the offline presentation.** Open `08_Power_BI/Supply Chain.pbix` in Power BI Desktop. Develop in `08_Power_BI/Supply Chain.pbip`. Both open on Main Page. The local refresh passed. The cutover was published to [the official DEPI repository](https://github.com/nhahub/NHA-5-272), branch `main`, commit `548418270a0fb3e9c76eaadac673ce20d9f5d9a0`.

## Current release: all 71 measures in Model Measures

The development PBIP and imported submission PBIX in `08_Power_BI` contain the same eight-page report. All 71 measures belong to Model Measures. The 57 analytical measures retain their seven display folders and the remaining 14 belong to UI Measures.

On 30 November the promoted PBIX reopened in a separate Desktop engine. All 213 baseline comparisons passed across full context, Mugs, and the Mugs/Novelty Items union in 2015. Engine measure dependencies, home tables and display folders matched the validated trial. All six fact counts and the membership bridge count matched their benchmarks. All 342 report definitions matched the PBIP. The six original package members for the three custom visuals were restored after native export and verified byte for byte. Bookmarks and layout passed definition comparison. Interactive playback and animation were not rerun for this release.

Submission PBIX SHA-256: `845d745cde026fea178f9bb3a11ec151c1a1897339a6cf53e1129fa690c5681e`. Both installed formats passed 213 measure comparisons, all 27 row counts, eight folder checks and 23 source connection checks after reopening. The local PBIP import cache was synchronized from the verified export. Git excludes this cache. Use the PBIX for offline presentation.

## Previous release verification after restart

| Check | Result | Evidence |
|---|---|---|
| Installed PBIX | PASS | SHA-256 `170a645326d7bd7117b8a2b5223aa255364e22414b2017e43916810b04cedfcb` matches the file that passed Desktop reopen and DAX checks on 29 November. The package CRC and embedded DataModel passed inspection on 30 November. |
| Installed PBIP | PASS | Descriptor links resolve. Active TMDL files match the migrated trial and the import cache matches the native project save. One active PBIP and one PBIX were found. |
| Report parity | PASS | All 342 report JSON definitions match as parsed JSON, including layout, opening page, bookmarks and bindings. All registered assets match. Six PBIX members for three public custom visuals match Ahmed's packages byte for byte. Desktop resolves the declared public visual IDs in the development project. |
| Model structure | PASS | 27 tables, 275 declared columns, 302 engine column records including internal columns, 71 measures, 27 partitions and 32 relationships. Of these, 29 are active and one is bidirectional. Eight pages contain 316 visuals. |
| Measure migration | PASS | All 71 measure definitions and properties matched after excluding the intended folder and home-table changes. Engine dependency comparison matched after mapping the new home table. The 26 pre-existing partition definitions and relationships were preserved. |
| Measure results | PASS | PREVIOUSLY RECORDED on 29 November in the baseline, migrated trial and reopened final package. On 30 November the 71 recorded outputs matched across all three, and the seven release KPI values matched the independent CSV benchmarks. |
| Grain and keys | PASS | Reopened-release evidence records six fact keys and the membership bridge key as unique and nonblank. All 32 relationship checks returned zero unmatched nonblank values and zero duplicate target keys. |
| Date and Stock Group | PASS | Four years of billed value, profit, ordered units and picked units matched earlier annual reconciliation. Cleared Billed Value was 172,261,341.20. Mugs was 3,172,130.00 (42 items). Novelty Items and its union with Mugs both returned 34,880,309.65 (91 items). Every Mugs item belongs to the union. Group subtotals overlap. |
| Desktop rendering and interaction | PARTIAL | PREVIOUSLY RECORDED on 29 November. All eight pages rendered. Executive Overview page-tab navigation, filter and view bookmarks, the Mugs selection and clear were exercised. Fill moved from 96.13% to 100.00% and back. Stock Value moved from 475.28M to 12.24M and back. Remaining individual navigation buttons and bookmark pairs have no exhaustive click record. |
| Offline integrity | PASS | Four project-integrity tests passed after restart. Static PBIP audit reported zero errors, ten warnings and eight informational findings. Warning codes and counts: VISUAL_OUT_OF_BOUNDS (10). No clipping defect is inferred solely from a boundary warning. |
| Live SQL refresh | NOT TESTED | The configured hostname did not resolve after restart. The local SQL service was running. No restricted SQL credential pair was configured in the session. |
| Different-machine playback | NOT TESTED | The PBIX contains imported data and packaged custom visuals. The runtime evidence covers the project machine. |

## Previous release measure organization

The disconnected table has one hidden placeholder column. Its 57 analytical measures are organized into Orders & Fulfillment (14), Purchasing & Suppliers (12), Delivery Performance (9), Inventory & Stock (9), Profitability & Pricing (7), Financial Transactions (5) and Sales & Revenue (1). Components and Dim BuyingGroup retain the 14 UI and presentation measures.

## Refresh dependency

The release connection is `OMAR\SQLEXPRESS` / `SupplyChainWarehouse`. The 14 direct import partitions select 11 Gold views and three Silver tables. Supporting expressions declare nine additional source objects. The archived warehouse catalog contains all 23 named objects. The local Desktop refresh is recorded as passed above; that does not document a restricted-principal permission preflight or prove a reproducible OLTP rebuild. The November 9 restore into `WWI_Ahmed_Audit` remains historical evidence, not the current report endpoint.

The extensionless `data/final/SupplyChainWarehouse` backup in Ahmed's deliverables measures 451,608,576 bytes and matches SHA-256 `0bc88ec290a8206c3177eb6686e4658faa1ab7e83fe32cdbb69d4a00c23d7d10`. Recorded evidence shows it was restored without `REPLACE` as `WWI_Cleaning_Test`; the cutover record identifies database ID 12 as `SupplyChainWarehouse` after the rename. This is a backup-based setup, not a verified clean rebuild from `WideWorldImporters`. The checked-in implementation references target the active warehouse, and the candidate Silver loader remains blocked. The local Power BI Desktop refresh is recorded as passed above; a restricted-principal, repeatable source-to-Bronze rebuild remains **NOT TESTED**. See [technical documentation §6](../docs/TECHNICAL_DOCUMENTATION.md#6-warehouse-and-gold-layer).

## Manual acceptance and publication

On a disposable PBIX, Ctrl+click each Main Page tile and its return button. Open and close each remaining analytical page's filter overlay through the on-canvas buttons. Confirm that the intended page and overlay appear, the report remains usable and clear restores the baseline. Record results by page. The adopted report defines zero drillthrough pages. The earlier two-drillthrough checklist belongs to the retired implementation.

The requested repository handoff completed on 30 November 2026 (branch `main`, commit `548418270a0fb3e9c76eaadac673ce20d9f5d9a0`). Publication does not by itself establish team-wide approval of the project scope or semantic model; `config/inputs.json` continues to record `team_approval: false`. The team checklist still tracks the presentation rehearsal and instructor infographic handover. Keep local caches, source backups, private tooling and personal assets out of future unreviewed publications.

## Previous release rollback and evidence

The private validation directory `Final_Integration_20261128_200008/Native_Integration` contains `post-restart-checks.json`, `post-restart-pbip.json`, `inventory.json`, `before.json`, `after.json`, `release.json`, `release-checks.json` and the page captures. Extract `Post_restart_active_pair.zip` into a separate directory and verify the PBIX hash above before reinstating the pair. The snapshot archive SHA-256 is `6faccb973cac852f3febb416c6918db2a3ba63e755a2fe20eaf33112ea41d3dc`. The external `Release/Supply Chain.pbix` working copy has since diverged. Use the verified snapshot for an exact rollback.

`Verified_Submission` preserves the corrected pair before measure organization. `Before_office_and_pdf.zip` and `Before_post_restart_docs.zip` preserve earlier deliverables. Earlier retired model files remain in the external integration archive.

## Deliverables checked after restart

The 20-slide presentation, one-page infographic and 15-page system-design PDF contain the updated model count. Their Office source packages passed archive integrity checks. The infographic PNG is 2560 by 1440. The technical documentation, checklist, user manual, test plan and bug report PDF editions were synchronized with their Markdown sources and rendered in a background process. Local Markdown links in the root README, Power BI README, technical documentation, checklist and this release record resolved. The private post-restart manifest identifies the audited files by SHA-256.


The December consolidation placed the delivered warehouse image at _Validation/Recovery/Databases/SupplyChainWarehouse-Delivered.bak, alongside the distinct pre-rename image. Cutover records are in 07_Testing_and_Validation/Warehouse_Cutover/. Earlier dated references identify original locations.

### Cutover export filenames

Each pair below matched byte-for-byte. The original stage filenames are also indexed in private historical recovery.

| Earlier export | Retained export under Warehouse_Cutover | SHA-256 |
|---|---|---|
| live.json | installed-pbix-results.json | F3945712C08692295EA649D6CA8894EEB39849F139AEFD06C12093DD09BE487C |
| renamed-live.json | installed-pbix-results.json | F3945712C08692295EA649D6CA8894EEB39849F139AEFD06C12093DD09BE487C |
| renamed-scopes.json | installed-pbix-scopes.json | 74A46B252871AFFBB1A3835985C703A6AA7EE3EEA704C608275674B402868B2C |
| renamed-structure.json | structure.json | 625690625941E8AB3A3C0D2C52EFCED60204901520A985843A6DEBDCA87D1E45 |
| scopes.json | installed-pbix-scopes.json | 74A46B252871AFFBB1A3835985C703A6AA7EE3EEA704C608275674B402868B2C |
