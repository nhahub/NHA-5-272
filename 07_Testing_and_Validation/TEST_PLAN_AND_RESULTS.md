# Test plan and results

Develop in `08_Power_BI/Supply Chain.pbip`. Present the imported `08_Power_BI/Supply Chain.pbix`. [Final validation and release checks](FINAL_INTEGRATION.md).

The dated sections below retain the earlier validation history. The final validation record above covers the adopted implementation. "Static" means the files were checked without Power BI Desktop or a database connection. "Simulated" means a database connection was replaced by a mock or stub.


## Current release validation, 30 November 2026

All 71 measures belong to Model Measures, including 14 in UI Measures. The reopened submission PBIX passed 213 result comparisons. The model folders, report definitions, custom visual packages and imported row counts passed verification. See [release evidence](FINAL_INTEGRATION.md).

## Adopted PBIX — 28 November 2026

57 analytical measures executed at full context. Seven CSV-to-DAX comparisons passed. All six fact keys are unique and complete. All 32 relationship endpoint checks found zero unmatched nonblank values. All 82 explicit report field references resolved. Local warehouse refresh passed. The release record distinguishes engine tests and observed interactions. See [results and source contract](../08_Power_BI/README.md).

## Historical test record

All Power BI tests below concern the retired implementation.

## 1. Test plan
| ID | Area | Test | How | Expected |
|---|---|---|---|---|
| T1 | Integrity | CSV/schema set, 5 planning docs, provenance SHA-256, notebook and Python syntax, Silver write guard | `python -B 07_Testing_and_Validation/test_project_integrity.py` | 4/4 pass |
| T2 | Cleaning | Focused regressions on corrections, contracts and the Silver planner | `python -B 03_Data_Cleaning/candidate/tests/test_candidate.py` | 17/17 pass |
| T3 | ETL loader | Protected-database refusal, exact decimals/NULLs, no writes on repeat | `python -B 03_Data_Cleaning/candidate/tests/test_etl_loader.py` | 10/10 pass |
| T4 | ETL (database) | 14 components → 31 Silver tables, 18 Gold views, FKs, financial reconciliation in `WWI_Cleaning_Test` | `test_etl.py` (guarded; approved runs only) | All checks pass |
| T5 | KPIs (SQL) | 22 benchmark KPIs on `candidate_gold` | Read-only SQL with a non-privileged login | Match the benchmark values |
| T6 | Power BI (static) | Relationships, DAX references, visual fields, navigation, drillthrough, canvas bounds | Static PBIP audit | 0 errors |
| T7 | Power BI (runtime) | Refresh, row counts, measure values vs. SQL, slicers, navigation, drillthrough/Back, save/reopen | Power BI Desktop, on a copy | Matches SQL; no errors |

## 2. Results
| ID | Result | Evidence level |
|---|---|---|
| T1 | 4/4 PASS | VERIFIED 2026-11-21 |
| T2 | 17/17 PASS | VERIFIED 2026-11-21, **simulated**: the modules import `pyodbc`, which is not installed, so a non-connecting stub was used; no database contact |
| T3 | 10/10 PASS | VERIFIED 2026-11-21, **simulated**: mocked connection, plus the same `pyodbc` stub |
| T4 | PASS: committed 2026-11-11; SELECT-only re-verification 2026-11-13 | PREVIOUSLY RECORDED (`03_Data_Cleaning/candidate/tests/etl_test_result.json`) |
| T5 | 12 of 22 KPIs re-computed and all 12 matched; the other 10 are quoted from earlier records | VERIFIED 2026-11-21 (read-only SQL) / PREVIOUSLY RECORDED |
| T6 | ERROR 0 · WARN 1 · INFO 1; 14 tables, 26 relationships, 33 measures, 11 pages, 229 visuals | VERIFIED 2026-11-21 (static) |
| T7 | — | **NOT TESTED** |

## 2a. Latest results (2026-11-22 model fixes, re-checked 2026-11-24)
On 2026-11-22 the model gained 9 fulfillment and supplier-performance measures (33 → 42) and three measure fixes. The defects are listed in [`BUG_REPORTS.md`](BUG_REPORTS.md) as BUG-03 to BUG-05. The checks below supersede the T5–T7 rows above where they overlap.

| ID | Result | Evidence level |
|---|---|---|
| T1 | 4/4 PASS | VERIFIED 2026-11-24 |
| T5 | **22/22 KPIs PASS**: DAX on the refreshed model vs SQL benchmarks, on both the PBIP and the reopened PBIX | VERIFIED 2026-11-22 at runtime (ADOMD against the open Desktop model). Of the 22 benchmarks, 12 were re-run in SQL on 2026-11-21 and 10 are quoted from `INSIGHTS_CATALOG.md` |
| T6 | ERROR 0 · WARN 2 (`PQ_LAST_RESULT_EXCEPTION`, and `VALIDATION_STALE`, which this update resolves) · INFO 0. Totals: 14 tables, 135 columns, 26 relationships (23 active, 3 inactive), 42 measures, 11 pages, 229 visuals | VERIFIED 2026-11-24 (static) |
| T7 (partial) | **Data checks — 81/81 visual field queries PASS** (PBIP and PBIX); **row counts** match §4 step 2; **26/26 relationships** have no invalid keys (4 have only expected blank keys); **12/12** YearMonth charts have no (Blank) category | VERIFIED 2026-11-22 at runtime (DAX queries). Raw files are in the handoff package `06_Validation_Results/` |
| T7 (refresh) | Refresh succeeded | PREVIOUSLY RECORDED (reported by the project owner) |
| T7 (interaction) | Slicer clicks, sidebar navigation, drillthrough/Back, save/reopen | **NOT TESTED**: run §4 steps 5–7 by hand |

A runtime DAX pass verifies measure and visual-query results. It does not verify rendering or clicks.

**T6 warning:** three unloaded staging queries carry a stale `PBI_ResultType=Exception` annotation, although the underlying SQL views run. **Info:** relationship auto-detect is enabled in the editor settings.

## 3. Earlier Power BI checks (PREVIOUSLY RECORDED, 2026-11-18)
**Model promotion checks:**
- Microsoft TOM read 14 tables and 26 relationships (23 active, 3 inactive, single-direction).
- All 27 business measure expressions resolved to real fields.
- `DimDate` has 1,461 days, is marked as a date table, and automatic time intelligence is disabled.
- **ADOMD: 21 DAX-vs-SQL comparisons passed** on the open model before the report pages were added. These included net revenue 172,261,341.20, recorded profit 85,729,180.90, invoiced quantity 8,950,628, 663 customer groups and 227 product groups.

**Report acceptance:**
- The Microsoft report-author CLI reported 0 errors and 0 warnings.
- TOM read 33 measures.
- Drillthrough parameters and Back actions were matched, and product and customer names are unique.
- The text contrast of the primary, selected and sidebar pairs exceeds 4.5:1.

At that time 227 visuals were checked. The final save (2026-11-18 18:59) contains 229, which the 2026-11-21 static audit covers.

## 4. Outstanding runtime validation (T7)
Run these steps in Power BI Desktop on a **copy** of `08_Power_BI/WWI/`. Saving rewrites the project files.
1. Open the project. The Welcome page should render.
2. Refresh. Record the row counts: FactSales 228,265 · FactOrders 231,412 · FactPurchases 8,367 · FactInventoryMovements 236,667 · FactInventorySnapshot 227 · DimProduct 227 · DimDate 1,461.
3. Confirm 26 relationships, none added by auto-detect.
4. Check the unfiltered totals: Net Revenue 172,261,341.20 and profit 85,729,180.90. Then filter to 2014 (expect net 49,929,487.20) and to 2015 (expect net 53,991,490.45).
5. Snapshot cards should be BLANK under a year filter (by design).
6. Visit all 9 pages. Test the sidebar navigation (Ctrl-click in edit mode) and both drillthroughs with Back.
7. Save, reopen, and re-run the static audit.

## 5. Not tested (outside the current scope)
- Source → Bronze extraction.
- A full sequential notebook run.
- Incremental or production deployment.
- Concurrency.
