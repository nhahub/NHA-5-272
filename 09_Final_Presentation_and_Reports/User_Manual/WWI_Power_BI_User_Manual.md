# Power BI user manual

Develop in `08_Power_BI/Supply Chain.pbip`. Present the imported `08_Power_BI/Supply Chain.pbix`. [Release validation](../../07_Testing_and_Validation/TEST_PLAN_AND_RESULTS.md).

Open `08_Power_BI/Supply Chain.pbix` in Power BI Desktop to use the saved import. Open Main Page and select the analytical section. Check the active filters before reading totals. Refresh uses OMAR\SQLEXPRESS / SupplyChainWarehouse. For another instance, choose Change Source in Data source settings and authenticate locally.

## Main Page

Use the landing page to enter the report.

## 1. Executive Overview

Review performance across the business before investigating an exception.

## 2. Services And Access

Compare ordered and picked units. Fill rate uses picked ÷ ordered units.

## 3. On-Time Delivery

Inspect late invoices within the observable population. Missing delivery evidence must stay outside the on-time denominator.

## 4. Sourcing & Suppliers

Compare expected ordered and received values. These are purchasing estimates, not cash payments.

## 5. Inventory And Capital

Read current stock separately from historical movements. Snapshot stock value uses item cost.

## 6. Margin And Pricing

Compare billed value, recorded line profit, and losses. Margin uses recorded profit divided by billed net.

## 7. Money And Collection

Inspect customer ledger activity and open balances. Signed ledger postings do not directly measure cash flow.

## Baseline values

Clear selections for the full dataset. Compare Billed Value (172,261,341.20), Line Profit (85,729,180.90) and Fill % (96.13). Dates cover a partial 2016. Record any unexpected result with the page, slicer selections and measure name.


## How overlapping stock groups affect totals

Executive Overview filters distinct items through the bidirectional StockItemID relationship. Cleared Billed Value is 172,261,341.20. Mugs returns 3,172,130.00. Novelty Items and its union with Mugs both return 34,880,309.65 because all 42 Mugs items belong to the 91-item union. Group subtotals overlap. The Inventory page filters exact item labels.
