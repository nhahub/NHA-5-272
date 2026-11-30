# Ahmed Cleaning candidate ? validation status

Ahmed's 14 guarded notebooks are the primary technical candidate. Omar's notebook and `../scripts/` remain an independent reference. **No team approval or database publication is implied.**

## Phase 5: controlled SQL integration ? PASS

The approved restore created **WWI_Cleaning_Test** on `OMAR\SQLEXPRESS`, using separate MDF/LDF files and no REPLACE. The successful integration committed on 2026-11-11. Restored `bronze`, `silver` and `gold` remain the baseline; new results are in `candidate_silver`, `candidate_gold` and `candidate_evidence`.

- All **14 components / 31 Silver outputs** passed typed SQL loading and complete key-ordered value/hash reconciliation, including NULLs, Decimal precision, temporal sentinels and composite keys.
- **80 applicable foreign keys** were created WITH CHECK and verified enabled/trusted. The 18 relationships outside the projection remain outside this test's claim.
- All **18 candidate Gold views** executed with expected row counts and unique, non-null grain keys. Twelve source/financial reconciliations passed. Matching arithmetic does not approve business definitions.
- The eight extra invoice fields were loaded as keyed evidence for all **70,510 invoices**; the canonical source information is retained.
- All 14 transformations were replayed from unchanged inputs; all 31 outputs matched. Identical reload requests were verified as no-ops, not appended or replaced. This is not an incremental production ETL implementation.
- Complete before/after fingerprints confirmed the 31 baseline Silver tables and 18 Gold definitions were unchanged before commit.
- **Fresh read-only verification passed on 2026-11-13:** all persisted hashes, SQL schemas/collations, primary keys, trusted foreign keys, Gold definitions/counts and invoice evidence matched. Seven additional quantity reconciliations passed, including 8,950,628 issued/invoiced units and 139,418,326 received units (outer packs converted using current item factors). This does not establish historical conversion factors or reconcile inventory balances.
- **17 existing regression tests, 10 loader tests and 4 project-integrity tests passed.** Two earlier full attempts rolled back: NumPy booleans needed explicit scalar support, and Decimal negative zero caused a false hash difference. For example, OrderLineID 80's `UnmetMarginEstimate` was `-0.0000` versus SQL `0.0000`. Canonical comparison treats those numerically equal zeros identically, without changing formulas or accepting nonzero differences.

Evidence, per-table hashes/counts, view grains, exact metric values and failed-attempt history: [etl_test_result.json](tests/etl_test_result.json).

For a **read-only** check of the committed candidate from a fresh connection:

```powershell
python -B 03_Data_Cleaning/candidate/test_etl.py --verify
```

`test_etl.py --execute` is the separately approved isolated writer. It checks the exact server/database, creates only new candidate schemas, uses typed parameterized inserts in one transaction, and refuses an existing candidate schema. Do not rerun write mode to replace the committed results. The general loader and notebook stop guards remain blocked. Neither original project nor the three protected databases received writes.

**READY FOR TEAM REVIEW for this tested 31-table snapshot; not TEAM APPROVED.** The 20-table proposal, metric policies, publication choices and 227 inventory discrepancies still require team decisions. Actual source-to-Bronze extraction, complete sequential notebook/legacy SQLAlchemy execution, production deployment and historical-archive repair were not tested by this run.

## Reproduce the safe checks

Use the existing trusted Python environment (pandas, nbformat, pyodbc). From the active project root:

```powershell
python -B 03_Data_Cleaning/candidate/tests/test_candidate.py
python -B 03_Data_Cleaning/candidate/tests/validate_components.py
```

The integration check uses Windows authentication and SELECT queries against `WWI_Ahmed_Audit` plus source metadata. Each component receives fresh copies of its Bronze inputs, as Ahmed's original setup does. It runs transformation cells only, collects each output once, and checks the combined outputs. It never runs setup/save cells, removes stop guards, loads SQL tables or exports datasets. The 31-table implementation is tested as implemented; it does not approve the proposed 20-table team scope.

## Executed results

- **PASS:** 17 focused regression tests, including Decimal/NumPy comparison, composite-key validation, exact financial values, missing versus zero invoice amounts, lossless invoice projection, SQL temporal sentinels and write blockers.
- **PASS:** all 14 transformation components; 31 distinct Silver-compatible outputs, with no missing/extra columns or declared-type violations on the restored snapshot. Keys, rows and retained-source NULL masks/values passed; only PackageTypes ID 13 changes `Tub ` to `Tub`.
- **PASS:** remaining nine components: Orders, People, Suppliers, StockItems, StockItemHoldings, StockItemStockGroups, StockItemTransactions, support dimensions and pass-through tables. The other five also passed the combined run.
- **PASS:** 80 applicable source foreign-key checks; 18 source relationships are outside the projected output contract, not claimed as checked. All 224 checked Gold column dependencies are available. The item/group bridge has a unique `(StockItemID, StockGroupID)` key and per-item weights sum to one; this does not approve revenue allocation.
- **PASS:** inventory cost arithmetic is exactly 475,279,296.3500; outbound sale units 8,950,628.000 match invoice units; receipt units 139,418,326.000 match received outer quantities converted using the current item factor. All 227 holdings-versus-movement discrepancies remain unresolved, with no balancing correction.
- **FAIL:** none in the final component/regression run. Earlier failures were harness assumptions: pandas nanosecond conversion of year-9999 values, a single-column bridge key, and comparison of Decimal with a NumPy integer total. These were corrected and retested, not bypassed.
- **NOT TESTED:** complete sequential notebook execution and the legacy SQLAlchemy engine/setup path. SQLAlchemy is absent in the tested environment. Actual isolated loading, driver roundtrips and candidate Gold execution were subsequently tested in Phase 5 above.

Machine-readable evidence: [component_validation.json](tests/component_validation.json). Existing Omar regressions previously passed all 16 tests; this run did not repeat them unnecessarily.

## Invoice schema decision

All eight fields exist in the original Sales.Invoices and match Bronze exactly on InvoiceID (bidirectional comparison; text compared as binary to avoid collation differences). None is consumed by the current Gold view definitions.

| Source field | Meaning and observed evidence | Candidate decision |
|---|---|---|
| Comments | Optional invoice comments; all NULL | Retain in keyed evidence; exclude from current Silver projection. |
| InternalComments | Internal explanatory notes; all NULL | Retain in evidence, not the reporting projection. |
| CreditNoteReason | Reason for a credit note; all NULL | Retain for future credit analysis; do not invent reasons. |
| IsCreditNote | Distinguishes credit notes; all 70,510 values false | Retain for future signed/credit analysis; no filtering or value change. |
| DeliveryMethodID | Delivery-method reference; all 70,510 values are 3 | Retain for future delivery segmentation. |
| LastEditedBy | Source editor identifier; 19 distinct values | Preserve audit lineage; not an analytical measure. |
| LastEditedWhen | Source last-edit timestamp; 1,069 distinct values | Preserve exact audit timing; not a delivery date. |
| ReturnedDeliveryData | Delivery payload, populated on all 70,510 invoices | Retain for traceability/future interpretation, not as a flattened measure. |

`contracts.py` returns a **27-column Silver-compatible copy** plus `InvoiceID` and these eight evidence fields. The 35-column canonical invoice frame remains unchanged. Joining the two copies reconstructs every canonical column/value exactly; both real-data and fixture tests passed. Unknown extra/missing columns fail rather than disappearing silently. No SQL schema extension is needed for current Gold compatibility. Future direct Silver use of these fields would require an approved extension or related evidence table. Publication must retain the canonical/source evidence; the projection alone is not a complete archival deliverable.

## Corrections and execution boundary

The candidate retains the corrected BuyingGroups domain, unknown supplier invoice amounts (POs 2073/2074), exact Decimal arithmetic, one invoice-cleaning path and the order-line column check. Negative profits, missing pickers, backorder dates and stock balances are not rewritten.

SQL datetime2 values, including `9999-12-31T23:59:59.9999999`, are read as lossless ISO text; only appropriate business dates are parsed for calculations. The dry planner validates calendar and scale without truncating the seventh digit. Integer quantity totals are Python integers for exact Decimal comparison; source columns remain unchanged. The shared key validator and dry planner now accept declared composite keys.

`silver_plan.py` plans typed inserts only; `execute_load()` and the existing `save_silver()` remain blocked. The current audit schema has 31 primary-key constraints but no FK constraints. Phase 5 tested an explicitly isolated target, typed/indexed tables, transactional rollback and exact roundtrips. Publishing to any other database remains blocked pending approval. Column compatibility is not proof that business KPIs or the Gold semantic model are approved.

## Omar's individual reference notebook

The saved ValueError was raised by `load_table()` because `WWI_INDIVIDUAL_CLEANED_REFERENCE` was unset, before `.equals()` compared data. The unified notebook now configures the existing sibling original-project `03_Data_Cleaning/cleaned_data/1.0.0` path explicitly; an environment override takes precedence. No data was duplicated and the loader's hash/schema/type checks remain intact.

The necessary input/conversion/C001 state and final assertions were executed: **all 16 tables match**, 852,074 rows, 139 columns, 557,283 preserved NULL cells and one corrected raw value. Final outputs are saved. Analytical cells and final assertions match the untouched original; only unified paths, configuration and a short explanatory note differ. The saved rerun changed the byte fingerprint; provenance retains the previous hashes and records the reviewed current version. Do not confuse this individual comparison with approval of Ahmed's outputs.

## Still pending

**BLOCKED for deployment/team approval:** agree scope, publication/evidence projection, derived metric meanings, staff-role inference, snapshot date and threshold policies, and the six-member consolidation. The 227 inventory discrepancies still require business confirmation. Historical ColdRoom archive incompleteness is outside this current-table validation. No original project, protected source/audit database, raw/cleaned reference CSV, GitHub repository or notebook guard was changed. Phase 5 writes were restricted to the approved test database. No Power BI work was started.
