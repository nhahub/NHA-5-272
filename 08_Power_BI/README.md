# Ahmed’s final Power BI report

For a teammate?s local instance, open a working copy in Power BI Desktop. Under **File ? Options and settings ? Data source settings ? Data sources in current file**, select the SQL source and choose **Change Source**. Enter your instance and the database `SupplyChainWarehouse`. Authenticate with a local account that can read the required Gold and Silver objects, then select **Home ? Refresh**. Keep credentials on your machine. The submission PBIX can present its saved import offline.



Develop in `08_Power_BI/Supply Chain.pbip`. Present the imported `08_Power_BI/Supply Chain.pbix`. [Final validation and release checks](../07_Testing_and_Validation/FINAL_INTEGRATION.md).

Model Measures holds all 71 measures. Its 57 analytical measures use seven display folders: Sales & Revenue (1), Orders & Fulfillment (14), Delivery Performance (9), Purchasing & Suppliers (12), Inventory & Stock (9), Profitability & Pricing (7) and Financial Transactions (5). The 14 interface measures use the UI Measures folder in the same table. The new table has one hidden placeholder and no relationships.

## Report

Open `08_Power_BI/Supply Chain.pbix` in Power BI Desktop to use the saved import. Open Main Page and select the analytical section. Check the active filters before reading totals. Refresh uses OMAR\SQLEXPRESS / SupplyChainWarehouse. For another instance, choose Change Source in Data source settings and authenticate locally.

27 engine tables including seven automatic date tables, 275 declared columns (302 engine column records including internal columns), 71 measures, 32 relationships (29 active, one bidirectional), eight report pages and 316 visual containers.

## Data lineage

WideWorldImporters → SupplyChainWarehouse (Bronze → Silver → Gold) → imported Power BI model. The local warehouse is `SupplyChainWarehouse` on `OMAR\SQLEXPRESS` (database ID 12). The authoritative model uses 14 direct SQL imports and nine supporting queries. The development PBIP and submission PBIX both reopened successfully on this connection.

| Partition | SQL source (schema, object) |
|---|---|
| Dim BuyingGroup | gold, vw_BuyingGroups |
| Dim CustomerCategory | gold, vw_CustomerCategories |
| Fact CustomerLedger | gold, vw_CustomerLedger |
| Dim CustomerGeography | gold, vw_Geography |
| Fact InvoiceLine | gold, vw_InvoiceLine |
| Dim Item | gold, vw_ItemMaster |
| Fact OrderLine | gold, vw_OrderLine |
| Fact PurchaseLine | gold, vw_PurchaseLine |
| Dim StockGroup | gold, vw_StockGroups |
| Fact StockMovement | gold, vw_StockMovement |
| Fact SupplierLedger | gold, vw_SupplierLedger |
| Dim Customer | silver, Customers |
| Bridge ItemStockGroup | silver, StockItemStockGroups |
| Dim Supplier | silver, Suppliers |

## Report pages

- Main Page
- 1. Executive Overview
- 2. Services And Access
- 3. On-Time Delivery
- 4. Sourcing & Suppliers
- 5. Inventory And Capital
- 6. Margin And Pricing
- 7. Money And Collection

## Model grain

| Fact or bridge | Unique identifier | Rows |
|---|---|---:|
| Fact CustomerLedger | CustomerTransactionID | 97,147 |
| Fact InvoiceLine | InvoiceLineID | 228,265 |
| Fact OrderLine | OrderLineID | 231,412 |
| Fact PurchaseLine | PurchaseOrderLineID | 8,367 |
| Fact StockMovement | StockItemTransactionID | 236,667 |
| Fact SupplierLedger | SupplierTransactionID | 2,438 |
| Bridge ItemStockGroup | StockItemStockGroupID | 442 |

The item–stock-group bridge has 442 unique item/group pairs. A product can belong to multiple groups. Adding group subtotals requires a verified allocation rule. Current stock is a snapshot. The operating year 2016 is partial.

## Reconciliation

57 analytical measures executed at full context. Seven CSV-to-DAX comparisons passed. All six fact keys are unique and complete. All 32 relationship endpoint checks found zero unmatched nonblank values. All 82 explicit report field references resolved. The renamed trial subsequently passed refresh validation. The release record distinguishes engine tests and observed interactions.

| Measure | Independent CSV | Imported DAX | Result |
|---|---:|---:|---|
| Billed Value | 172261341.20 | 172261341.20000002 | PASS |
| Line Profit | 85729180.90 | 85729180.90000002 | PASS |
| Margin % | 49.76692988850361975470326827 | 49.766929888503626 | PASS |
| Picked Units | 8950628 | 8950628 | PASS |
| Ordered Units | 9310904 | 9310904 | PASS |
| Unmet Units | 360276 | 360276 | PASS |
| Fill % | 96.13060128210966410995108531 | 96.13060128210967 | PASS |


## Analytical review points

Open Balance sums the last visible transaction’s outstanding balance for each customer. Confirm with the finance owner whether this represents account receivables. Date filtering changes the last visible row. Stock-group subtotals may overlap. On-Time % excludes unobservable invoices. Snapshot stock and historical movement quantities answer different questions. Retain these business definitions until reviewed.

Bronze, Silver and Gold SQL definition files in phase 06 match Ahmed’s supplied versions by SHA-256. His 11 Gold and three Silver SQL imports are listed above. The remaining tables are calculated or auxiliary objects.


## Submission gate

Executive Overview filters distinct items through the bidirectional StockItemID relationship. Cleared Billed Value is 172,261,341.20. Mugs returns 3,172,130.00. Novelty Items and its union with Mugs both return 34,880,309.65 because all 42 Mugs items belong to the 91-item union. Group subtotals overlap. The Inventory page filters exact item labels.

## Historical refresh assessment before cutover

The archive contains the extensionless warehouse backup and evidence of its earlier restore as `OMAR\SQLEXPRESS` / `WWI_Ahmed_Audit`. The model declares 14 direct SQL imports plus nine supporting SQL queries. All 23 object names occur in the recorded warehouse catalog. Endpoint access and a fresh refresh using a restricted principal remain unverified. See [release evidence](../07_Testing_and_Validation/FINAL_INTEGRATION.md).
