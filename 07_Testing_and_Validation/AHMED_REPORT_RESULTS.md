# Adopted Power BI validation — 28 November 2026

Historical results from the 28 November snapshot. See the [final integration record](FINAL_INTEGRATION.md) for the submitted release.

Develop in `08_Power_BI/Supply Chain.pbip`. Present the imported `08_Power_BI/Supply Chain.pbix`. [Final validation and release checks](FINAL_INTEGRATION.md). The dated entries below record earlier runs and superseded blockers.

| Check | Result | Evidence |
|---|---|---|
| Copy integrity | PASS | SHA-256 `bd0c56e9d4423c24275c08d61b84032ce590ab648dffb5fb0a740b13cf761a5f`; source and active PBIX match |
| Desktop open and imported engine | PASS | 26 engine tables (including seven automatic date tables), 71 measures, 32 single-direction relationships (29 active), 8 pages and 316 visual containers |
| Fact grain | PASS | Six distinct, nonblank fact keys match row counts |
| Bridge | PASS | 442 unique item/group pairs across 227 items. Group totals can overlap |
| Relationship endpoints | PASS | All 32 passed a nonblank distinct-key anti-join. 29 are active |
| Analytical DAX smoke test | PASS | 57 measures evaluated at full context |
| Financial and operating reconciliation | PASS | Seven measures checked against raw CSVs; four annual slices × four measures matched within 0.00001 |
| Direct visual references | PASS | 82 unique explicit table/column or table/measure references resolved |
| Navigation target IDs | PASS | 41 literal page/bookmark targets checked; unresolved: [] |
| Report controls and rendering | PARTIAL | Definitions inspected; Desktop click-through, bookmark states, all visual renders and cross-highlighting NOT TESTED |
| Refresh and portability | NOT TESTED | Uses Ahmed’s configured SQL host; importing and opening cached data require no source refresh |
| Receivables interpretation | PARTIAL | Open Balance selects the latest visible transaction per customer. Finance confirmation required before describing it as receivables |

The report calendar ends 20 June 2016. Calendar coverage and the last recorded invoice date are separate concepts. No validation from the retired semantic model is counted here.


## Submission gate

Stock-group filter propagation — FAIL. In the imported model, all nine populated selections of the actual slicer field Bridge ItemStockGroup[StockGroupName] (also all ten Dim StockGroup categories) returned full billed value (172,261,341.20) and ordered units (9,310,904). For Mugs, applying the bridge item IDs explicitly returned billed value 3,172,130.00. Do not present the ordinary billed or ordered totals as group-specific. Group memberships overlap, so allocating additive totals requires a team decision.


## Historical Stock Group follow-up — 29 November

Inventory And Capital’s filtering bookmark exposes Dim Item[StockGroupNames], an exact item-label selection. It directly restricts inventory and propagates via StockItemID to order and movement facts. Its other group slicer is hidden. Packaging Materials selects 67 items. Holding and order CSV calculations using those imported IDs reconcile all five cards: 122,705,976.85 stock value, 12,512,904 units, 5,838,043 ordered units / 41 = 142,391.29 monthly demand, 7.323074 years and one item at/below reorder. Baseline values: 475,279,296.35; 30,343,296; 227,095.22; 11.134572; two. User observed responsive inventory charts; chart-by-chart numerical reconciliation is outstanding.

Executive Overview’s filtering bookmark exposes Bridge ItemStockGroup[StockGroupName]. In the saved model that filters memberships but cannot propagate back to the item dimension. This affects its item-related stock, invoice, order and purchasing visuals (including Fill %, Unmet Value, On-Time %, buying vs demand, yearly and monthly trends). Bridge slicers on the other five analytical pages remain hidden in their own filtering bookmarks. The per-visual IDs and bound fields are recorded privately in visual-scope.json. Exact item label sets and individual bridge memberships have different multi-selection semantics.

Trial correction: both-direction cross-filter on the existing StockItemID membership relationship (Bridge ItemStockGroup[StockItemID] to Dim Item[StockItemID]) only. All other relationships and all visual definitions retained. Seven quantities checked across five scopes against independent CSV aggregation; no-change checks for all 57 analytical measures in the full context. Mugs billed 3,172,130.00, Packaging Materials 100,664,171.55. Mugs plus Novelty Items has 91 unique items with 42 overlapping. Union billed 34,880,309.65; 2015 subset 10,802,831.00. Cleared selections preserve baseline; empty group returns BLANK. Group subtotals remain non-additive.

Promotion pending. Two authoritative Desktop sessions report unsaved changes. The tested relationship is present in the trial engine; StockGroup.tmdl persists its definition separately. Preserve desired unsaved report changes before applying the patch to one chosen version. Save, reopen, rerun the Mugs and cleared checks, and verify the Executive bookmark interactively. Ahmed’s SQL host did not resolve here; source refresh NOT TESTED.
Trial engine and numerical validation COMPLETED. All eight trial pages captured through Desktop Bridge; seven analytical page renders visually reviewed. Bookmark click-through and fresh SQL refresh NOT TESTED. Saved PBIX promotion BLOCKED: both authoritative Desktop instances report unsaved changes. Next: preserve and select the desired unsaved version, apply tested StockGroup.tmdl, save/reopen, confirm Executive Mugs and cleared state. No SQL writes.


## Native save and reopen

Saved/reopened corrected PBIX — PASS. The disposable Desktop file already contained the tested relationship fix on disk. One direction changed (68891201-fc74-c840-0bcb-6814ad604c37); 26 partition definitions matched, 71 measures present, all nonredacted DAX expressions compared equal. All page and visual definitions, bookmarks, custom visual packages and registered assets are byte-identical. Desktop updated report schema metadata, active landing page and diagram layout. Runtime recheck: cleared billed 172,261,341.20; Mugs 3,172,130.00; Mugs + Novelty Items 34,880,309.65. The saved correction is staged in the external integration validation folder. The active PBIX and proposed PBIP have not been promoted.
