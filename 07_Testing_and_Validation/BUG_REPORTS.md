# Bug reports and issue log

Develop in `08_Power_BI/Supply Chain.pbip`. Present the imported `08_Power_BI/Supply Chain.pbix`. [Final validation and release checks](FINAL_INTEGRATION.md).

Executive Overview filters distinct items through the bidirectional StockItemID relationship. Cleared Billed Value is 172,261,341.20. Mugs returns 3,172,130.00. Novelty Items and its union with Mugs both return 34,880,309.65 because all 42 Mugs items belong to the 91-item union. Group subtotals overlap. The Inventory page filters exact item labels.

The earlier Power BI findings below belong to the retired PBIP. For Ahmed’s adopted report see [current validation](AHMED_REPORT_RESULTS.md).


**DEPI Graduation Project · Wide World Importers — Supply Chain Analytics**
Compiled 24 November 2026 from the project's recorded test evidence. Required by DEPI Project Documentation §6 (Testing & Quality Assurance → Bug Reports).

Every entry cites its evidence. Evidence levels:
- **VERIFIED:** re-checked on the stated date.
- **PREVIOUSLY RECORDED:** quoted from an earlier record.
- **SIMULATED:** run against a stub or mock connection.

Severity: **High** (wrong numbers or a failed load) · **Medium** (misleading output) · **Low** (cosmetic or tooling).

## 1. Summary

| Status | Count |
|---|---|
| Fixed and retested | 6 |
| Open: low-severity defects | 2 |
| Open: enhancements / decisions | 3 |
| Not a defect: preserved source-data findings | 5 |

## 2. Defects

| ID | Date found | Component | Severity | Description | Root cause | Resolution | Status / evidence |
|---|---|---|---|---|---|---|---|
| BUG-01 | Nov 2026 (ETL test) | Candidate ETL loader | High | The first full test load failed and rolled back. The loader rejected pandas/NumPy Boolean values. | The validator accepted only Python `bool` scalars. | The validator was extended to accept NumPy and nullable Booleans. Retested against the real SQL driver. | **Fixed.** Committed run 2026-11-11; re-verified 2026-11-13 (PREVIOUSLY RECORDED, `03_Data_Cleaning/candidate/tests/etl_test_result.json`) |
| BUG-02 | Nov 2026 (ETL test) | Candidate ETL reconciliation | Medium | The second full attempt rolled back on a false hash mismatch. Example: OrderLineID 80 `UnmetMarginEstimate` `-0.0000` vs SQL `0.0000`. | Decimal negative zero hashed differently from positive zero. | Canonical comparison now treats numerically equal zeros as identical. No formula was changed, and nonzero differences are still rejected. | **Fixed.** Same evidence as BUG-01; loader tests 10/10 (SIMULATED, 2026-11-21) |
| BUG-03 | 2026-11-22 | Power BI: Purchasing & Suppliers | Medium | The line chart *Received Value by Receipt Date* by month showed a **(Blank)** category with value 0. | 9 purchase lines have no `LastReceiptDate` (not yet received). | The measure now excludes lines without a receipt date (`NOT ISBLANK(FactPurchases[LastReceiptDate])`). | **Fixed.** YearMonth blank-category check 12/12 PASS (VERIFIED at runtime 2026-11-22, handoff `06_Validation_Results/10_…csv`; before-fix evidence `11_…csv`) |
| BUG-04 | 2026-11-22 | Power BI measure `Late Receipt Lines` | Low | The measure returned BLANK instead of 0. The dataset has no late receipts. | `CALCULATE(COUNTROWS…)` returns BLANK when no rows match. | `IF([Observed Receipt Lines] > 0, COALESCE(…, 0))`. `On-Time Receipt %` now returns 100 %. | **Fixed.** VERIFIED at runtime 2026-11-22 |
| BUG-05 | 2026-11-22 | Power BI measure `Late Deliveries` | Low | Same BLANK-vs-0 pattern as BUG-04. Corrected for consistency. | As BUG-04 | Same pattern. Result 4,470 = 70,426 observed − 65,956 on time. | **Fixed.** VERIFIED at runtime 2026-11-22 |
| BUG-06 | 2026-11-24 | Final presentation, slide 15 | Low (documentation) | The slide said "No orphan keys". The runtime check shows 4 relationships with a **blank** foreign-key member:<br>• `FactPurchases[LastReceiptDate]` (9 rows)<br>• `FactInventoryMovements[CustomerID]` (8,402)<br>• `FactInventoryMovements[SupplierID]` (228,309)<br>• `FactCustomerLedger[PaymentMethodID]` (70,510) | Wording. The blanks are legitimate: unreceived lines, and movements or ledger rows without that party or method. | Reworded to "No invalid keys — only expected blank keys (4 relationships)". Deck PPTX/PDF regenerated. | **Fixed** 2026-11-24 (VERIFIED: slide re-rendered) |
| BUG-07 | 2026-11-21 | Power BI staging queries | Low | The static audit warns `PQ_LAST_RESULT_EXCEPTION`. Three unloaded staging queries (`vw_People`, `vw_PurchaseLine`, `vw_SpecialDeals`) carry a stale "Exception" result annotation. | The annotation is left over from an earlier Desktop evaluation. The underlying SQL views run. | None yet. Refreshing in Desktop and saving should clear it. | **Open** (VERIFIED by static audit 2026-11-24: ERROR 0, WARN 2) |
| BUG-08 | 2026-11-21 | EDA notebooks / `config/inputs.json` | Medium | The EDA notebooks cannot run. They point to database `WWI_Unified_Candidate`, which does not exist. | The planned unified cleaned dataset has not been built or approved by the team. | Team decision required: approve a unified dataset, or repoint the notebooks. | **Open.** Recorded in `PROJECT_STATUS.md` row 9 |

## 3. Open enhancements and decisions

| ID | Description | Owner / next step |
|---|---|---|
| ENH-01 | *Fill Rate %* (96.13 %), *On-Time Delivery %* (93.65 %) and *On-Time Receipt %* (100 %) are validated measures. **No report page displays them** (checked 2026-11-24). | Power BI owner: decide whether to add cards to *Orders & Fulfillment* and *Purchasing & Suppliers*. This is a report change and needs team approval. |
| ENH-02 | The interactive behaviour has not been tested by a manual click-through: slicers, sidebar navigation, both drillthroughs and Back, and save/reopen (test T7). | Before the final discussion: follow `TEST_PLAN_AND_RESULTS.md` §4 on a copy of the project and record the results. |
| ENH-03 | The 20-table scope, the cleaning rules and the semantic model are not yet formally team-approved. | Team Leader: record the approval. |

## 4. Preserved source-data findings (not defects)

These are genuine characteristics of the Microsoft sample data. They are reported, not corrected away, unless the team decides otherwise.

| ID | Finding |
|---|---|
| DATA-01 | 4,626 invoice lines with negative recorded profit (total loss 320,493.55) |
| DATA-02 | 227 inventory discrepancies between the snapshot and the movement history |
| DATA-03 | Purchase orders 2073/2074 have no matching supplier invoice |
| DATA-04 | Missing picker names and back-order dates on some order lines |
| DATA-05 | Incomplete historical ColdRoom temperature archive |

## 5. How to report a new issue

Add a row to section 2 with:
- the next ID;
- the date;
- the component (file, page or measure);
- the severity;
- the steps to reproduce, with expected vs actual result;
- the evidence file.

Once the team repository is available, open the issue there as well.
