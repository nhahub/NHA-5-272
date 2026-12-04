# Technical documentation: Wide World Importers Supply Chain Analytics

The owner refreshed the renamed trial in Desktop. Its live engine matched the release baseline for all 213 measure results (71 measures in three contexts), all 27 table counts, 32 relationships and eight measure folders. Mugs billed 3,172,130.00. Mugs and Novelty Items together billed 34,880,309.65 across 91 distinct items.

Develop in `08_Power_BI/Supply Chain.pbip`. Present the imported `08_Power_BI/Supply Chain.pbix`. [Final validation and release checks](../07_Testing_and_Validation/FINAL_INTEGRATION.md).

DEPI graduation project. This document describes the solution **as implemented**. Evidence levels:
- **VERIFIED**: re-checked by re-running a command, query or test, with the date given.
- **PREVIOUSLY RECORDED**: taken from an earlier validation file and not re-run.
- **NOT TESTED**: no evidence yet.

Nothing here implies team approval.

Contents: [1 Business problem](#1-business-problem) · [2 KPIs](#2-kpi-definitions) · [3 Architecture](#3-architecture) · [4 Source data](#4-source-data) · [5 Cleaning and ETL](#5-cleaning-and-etl) · [6 Warehouse and Gold layer](#6-warehouse-and-gold-layer) · [7 Semantic model and report](#7-semantic-model-and-report) · [8 Data quality](#8-data-quality-controls-and-preserved-findings) · [9 Limitations](#9-known-limitations)

## 1. Business problem
Wide World Importers (a Microsoft sample company) is a wholesale distributor of novelty goods. Its sales, purchasing and warehouse operations are recorded in the SQL Server OLTP database `WideWorldImporters`.

Sales, purchasing and inventory data use different **grains** (order line, invoice line, purchase-order line, stock transaction), **units** (eaches vs. outer packs) and **dates** (order, invoice, expected delivery, receipt). As a result, management cannot easily follow demand:
- from order → pick → invoice;
- through the products, suppliers and stock movements behind the financial results;
- alongside customer and supplier ledger activity.

The project reconciles these sources into one analytical model and a Power BI report.

**Users:** sales and inventory/purchasing analysts, operations management, the project team and the course evaluators.

**Analytical questions:**
1. How do revenue and recorded profit develop, and which products and customers drive them?
2. Where does profit leak (negative-profit lines)?
3. How much ordered demand is not picked?
4. Which suppliers have ordered but unreceived quantities?
5. What is the current stock position, and which items are at reorder level?
6. How do the customer and supplier ledgers break down?

Requirements, stakeholders, use cases and diagrams are in `01_Project_Planning_and_Documentation/04_Requirements_Gathering.docx` and `05_System_Analysis_and_Design/04_System_Analysis_and_Design.pdf`.

## 2. KPI definitions

See [actual DAX definitions](../08_Power_BI/MEASURES.md) and [CSV reconciliation](../08_Power_BI/README.md).

## 3. Architecture

The report uses `SupplyChainWarehouse` on `OMAR\SQLEXPRESS` (database ID 12). The recorded current setup is backup-based, not a demonstrated fresh build from `WideWorldImporters`; see [warehouse provenance and SQL status](#6-warehouse-and-gold-layer). The authoritative model uses 14 direct SQL imports and nine supporting queries. The development PBIP and submission PBIX both reopened successfully on this connection.

## 4. Source data
| Item | Location | Notes |
|---|---|---|
| OLTP source | `WideWorldImporters` (Full sample) | Protected; never written |
| 16 CSV exports | `00_Source_Data/CSV_Exports/` | NULL is `\N`; read as UTF-8-SIG; IDs are text. `Data_Dictionary.md` and `Customer_Export_Addendum.md` included. CSVs are not stored in Git |
| Database backups | `00_Source_Data/*.bak` | Local only, not stored in Git |
| Profiling | `02_Data_Understanding/` | Profiling notebooks, 11 read-only SQL scripts; see [section 6](#6-warehouse-and-gold-layer) |
| Exploratory analysis | `04_Exploratory_Data_Analysis/EDA/` | 7 notebooks plus `eda_common.py`. They depend on the planned `WWI_Unified_Candidate` database and are blocked until it exists |

## 5. Cleaning and ETL
- **Candidate pipeline** (`03_Data_Cleaning/candidate/`):
  - 14 cleaning components (notebooks by layer: Demand, Fulfilment, Inbound, Parties, Stock, Support, Load);
  - `corrections.py`, focused corrections;
  - `contracts.py`, output contracts;
  - `silver_plan.py`, which returns validated load parameters only;
  - `test_etl.py`, the ETL test harness, guarded to write **only** to `WWI_Cleaning_Test`.
  
  Details and evidence: `03_Data_Cleaning/candidate/README.md`.
- **Independent reference:** `03_Data_Cleaning/01_Full_Data_Cleaning.ipynb` and `03_Data_Cleaning/scripts/` (a 16-table CSV cleaning).
- **Safety guards (kept):** notebook stop cells (`raise RuntimeError`); `save_silver` and `execute_load` always raise.
- **Isolated ETL run:** two failed attempts rolled back. The successful run committed on 2026-11-11 and a SELECT-only re-verification passed on 2026-11-13 (`03_Data_Cleaning/candidate/tests/etl_test_result.json`).

## 6. Warehouse and Gold layer

The retained warehouse SQL is under `06_ETL_and_Data_Warehouse/sql`. See [partition lineage](../08_Power_BI/README.md).

The `.sql.reference` suffix is the repository's reference-only convention: it marks preserved SQL source that is not approved for direct execution. It is not a SQL Server restriction or a security control. Static review only; no script was executed.

The current local warehouse is backup-based. The recorded backup is Ahmed's extensionless `data/final/SupplyChainWarehouse` file (451,608,576 bytes; SHA-256 `0bc88ec290a8206c3177eb6686e4658faa1ab7e83fe32cdbb69d4a00c23d7d10`). Validation evidence records a no-`REPLACE` restore as `WWI_Cleaning_Test`; the cutover record then identifies database ID 12 as `SupplyChainWarehouse` after the rename. This is the documented lineage, not evidence that the checked-in SQL scripts performed a clean source-to-report rebuild. The backup remains outside the publication workspace.

| Classification | Files | Static role and status |
|---|---|---|
| Warehouse implementation candidates | `ddl_bronze_layer.sql.reference`, `loading_data_to_bronze.sql.reference`, `ddl_silver_layer.sql.reference`, `gold_layer.sql.reference` under `06_ETL_and_Data_Warehouse/sql/data warehouse/` | Source-preserved layer scripts, not an approved or verified full rebuild. Bronze and Silver DDL create missing tables; the Bronze loader inserts from `WideWorldImporters`; Gold drops and recreates 18 views. |
| Profiling validation | 11 scripts in `02_Data_Understanding/sql/read_only/` | Static review found SELECT-only queries. The original reference copies are preserved in the local archive. Any execution still requires the approved read-only workflow and data-handling review. |
| Historical/prepared restore | `05_System_Analysis_and_Design/RESTORE_WWI_Ahmed_Audit.sql.reference` and `06_ETL_and_Data_Warehouse/sql/restore_cleaning_test.sql.reference` | Prepared, guarded restore references for isolated audit/test targets; their headers say they were not executed. They contain `RESTORE DATABASE` and are not warehouse rebuild scripts. Keep them isolated and reference-only. |
| Exploratory | `02_Data_Understanding/Overview.sql` | Ad hoc SELECT inventory queries, not an implementation script. |

### Rebuild status and file organization

The four warehouse implementation references all select the existing `SupplyChainWarehouse`; they do not provision a database or schemas. The Bronze loader writes rows, and its empty-table checks are not a complete recovery contract for an interrupted or externally modified load. The Gold script drops and recreates 18 views. The approved candidate ETL remains isolated and guarded; it is not a production Silver writer. No end-to-end OLTP rebuild procedure is currently approved or verified.

The candidate transformation evidence is a technical test, not approval to replace the authoritative Silver layer. Its documented comparison includes a `PackageTypes` normalization (`Tub ` to `Tub`) that differs from the restored baseline. No production Silver loader or transformation pipeline was added in this review.

## 7. Semantic model and report

27 engine tables including seven automatic date tables, 275 declared columns (302 engine column records including internal columns), 71 measures, 32 relationships (29 active, one bidirectional), eight report pages and 316 visual containers. Open `08_Power_BI/Supply Chain.pbix` in Power BI Desktop to use the saved import. Open Main Page and select the analytical section. Check the active filters before reading totals. Refresh uses OMAR\SQLEXPRESS / SupplyChainWarehouse. For another instance, choose Change Source in Data source settings and authenticate locally.

## 8. Data quality controls and preserved findings
**Controls:**
- Write guards: stop cells, `save_silver`/`execute_load`, and the database allow-list in the harness.
- Transactional ETL runs.
- SHA-256 provenance (`07_Testing_and_Validation/provenance.json`).
- Model semantics: fixed-decimal money; no automatic NULL or outlier deletion; no zero-filling; purchasing values labelled *expected*.

**Preserved findings** (real source characteristics, deliberately not "corrected"):

| Finding | Detail |
|---|---|
| Negative-profit invoice lines | 4,626 lines; loss 320,493.55; concentrated in a few novelty SKUs |
| Inventory discrepancies | 227 items whose holdings do not reconcile with the movement ledger; needs business confirmation |
| Cold-room temperature history | Bronze archive loaded 0 of ~3.65 M source rows (incomplete; not used by the report) |
| Purchase orders 2073 / 2074 | Unfinalised; unknown supplier invoice amounts |
| Missing pickers / backorders | Kept as recorded |
| Credit notes | `IsCreditNote` = 0 on every invoice |
| Purchasing units | Outer packs, converted with current item factors |

**Privacy:** the source's hashed-password column (`Application.People`) is not exported, not modelled, and must never be surfaced.

## 9. Known limitations
- **Data coverage:**
  - The final year is partial: data ends 2016-05-31.
  - The inventory snapshot has no history.
  - Customer and supplier attributes are current only (no slowly changing dimensions).
- **Interpretation:**
  - Ledgers are not revenue.
  - Check geography roles and the selected date context before comparing markets.
- **Never tested end-to-end:** source → Bronze extraction, a full sequential notebook run, and deployment.
- **Power BI:** local refresh passed. Interactive playback coverage is partial.
- **Team approval pending:** the 20-table scope, the consolidated cleaning rules, the reporting database and the semantic model.


## Submission gate

Executive Overview filters distinct items through the bidirectional StockItemID relationship. Cleared Billed Value is 172,261,341.20. Mugs returns 3,172,130.00. Novelty Items and its union with Mugs both return 34,880,309.65 because all 42 Mugs items belong to the 91-item union. Group subtotals overlap. The Inventory page filters exact item labels.



The delivered warehouse image is now _Validation/Recovery/Databases/SupplyChainWarehouse-Delivered.bak. The catalogue in _Validation/Project_Consolidation/database-catalog.json distinguishes the five SQL recovery images.
