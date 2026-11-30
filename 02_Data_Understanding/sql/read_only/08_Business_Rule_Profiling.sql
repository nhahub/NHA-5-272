/*========================================================
  Project: Supply Chain Data Analytics
  Phase: Data Profiling
  Module: Business Rule Profiling
  Purpose: Test the documented business rules before treating any value as an error
========================================================*/

USE WideWorldImporters;
GO


/*========================================================
  Rules tested here, as numbered in the Phase 2 report
  R01 picking never above ordering          -> Section 5
  R02 extended price = quantity x price     -> Section 1
  R03 tax amount = gross minus net          -> Section 2
  R04 receipt never above ordering          -> Section 6
  R05 receipt movement = outers x units     -> Section 15
  R06 issue movement = invoiced units       -> Section 16
  R07 reorder level below target level      -> Section 17
  R08 stock on hand = ledger balance        -> Section 18
  R09 backorder flag discriminates          -> Section 7
  R10 planned lead time explains receipts   -> Section 10
  R11 line price follows the item master    -> Section 19
  R12 invoice item counts follow the lines  -> Section 20
  R13 line profit uses the current cost     -> Section 3
========================================================*/


/*========================================================
  Section 1: Price Identity on Invoice Lines
  Purpose: Confirm ExtendedPrice = Quantity x UnitPrice incl. tax
========================================================*/

SELECT COUNT(*) AS InvoiceLinesChecked,
       SUM(CASE WHEN ExtendedPrice <> ROUND(Quantity * UnitPrice * (1 + TaxRate / 100.0), 2)
                THEN 1 ELSE 0 END) AS PriceRuleViolations
FROM Sales.InvoiceLines;



/*========================================================
  Section 2: Tax Identity on Invoice Lines
  Purpose: Confirm TaxAmount is the difference between gross and net
========================================================*/

SELECT COUNT(*) AS InvoiceLinesChecked,
       SUM(CASE WHEN TaxAmount <> ExtendedPrice - (Quantity * UnitPrice)
                THEN 1 ELSE 0 END) AS TaxRuleViolations
FROM Sales.InvoiceLines;



/*========================================================
  Section 3: Profit Identity on Invoice Lines
  Purpose: Confirm LineProfit uses the current item cost price
========================================================*/

SELECT COUNT(*) AS InvoiceLinesChecked,
       SUM(CASE WHEN il.LineProfit <> ROUND(il.Quantity * il.UnitPrice, 2)
                                        - (il.Quantity * si.LastCostPrice)
                THEN 1 ELSE 0 END) AS ProfitRuleViolations
FROM Sales.InvoiceLines AS il
INNER JOIN Warehouse.StockItemHoldings AS si
    ON si.StockItemID = il.StockItemID;



/*========================================================
  Section 4: Order Lines versus Invoices
  Purpose: Rule - every order is invoiced in full
========================================================*/

SELECT 'Orders without any invoice' AS BusinessRule,
       COUNT(*) AS OrdersAffected,
       ROUND(COUNT(*) * 100.0 / (SELECT COUNT(*) FROM Sales.Orders), 2) AS PctOfOrders
FROM Sales.Orders AS o
LEFT JOIN Sales.Invoices AS i
    ON i.OrderID = o.OrderID
WHERE i.OrderID IS NULL;



/*========================================================
  Section 5: Picking versus Ordering
  Purpose: Rule - the warehouse never picks more than was ordered
========================================================*/

SELECT 'Lines picked above ordered quantity' AS BusinessRule,
       COUNT(*) AS LinesAffected
FROM Sales.OrderLines
WHERE PickedQuantity > Quantity
UNION ALL
SELECT 'Lines with zero picked quantity',
       COUNT(*)
FROM Sales.OrderLines
WHERE PickedQuantity = 0
UNION ALL
SELECT 'Lines partially picked',
       COUNT(*)
FROM Sales.OrderLines
WHERE PickedQuantity < Quantity
    AND PickedQuantity > 0;



/*========================================================
  Section 6: Receiving versus Ordering
  Purpose: Rule - the warehouse never receives more than was ordered
========================================================*/

SELECT 'PO lines received above ordered outers' AS BusinessRule,
       COUNT(*) AS LinesAffected
FROM Purchasing.PurchaseOrderLines
WHERE ReceivedOuters > OrderedOuters
UNION ALL
SELECT 'PO lines with nothing received',
       COUNT(*)
FROM Purchasing.PurchaseOrderLines
WHERE ReceivedOuters = 0
UNION ALL
SELECT 'PO lines short received',
       COUNT(*)
FROM Purchasing.PurchaseOrderLines
WHERE ReceivedOuters < OrderedOuters
    AND ReceivedOuters > 0;



/*========================================================
  Section 7: Backorder Flag
  Purpose: Rule - the backorder flag must mean something in the data
========================================================*/

SELECT IsUndersupplyBackordered,
       COUNT(*) AS Orders,
       SUM(CASE WHEN PickingCompletedWhen IS NULL THEN 1 ELSE 0 END) AS NotYetPicked
FROM Sales.Orders
GROUP BY IsUndersupplyBackordered;



/*========================================================
  Section 8: Credit Notes
  Purpose: Rule - credit notes must be marked and explained
========================================================*/

SELECT 'Credit notes flagged' AS BusinessRule,
       COUNT(*) AS RowsFound
FROM Sales.Invoices
WHERE IsCreditNote = 1
UNION ALL
SELECT 'Credit notes with a reason',
       COUNT(*)
FROM Sales.Invoices
WHERE IsCreditNote = 1
    AND CreditNoteReason IS NOT NULL
UNION ALL
SELECT 'Invoices with negative totals',
       COUNT(*)
FROM Sales.InvoiceLines
WHERE ExtendedPrice < 0;



/*========================================================
  Section 9: Delivery Promise versus Actual Delivery
  Purpose: Rule - orders delivered after the promise are late
========================================================*/

SELECT 'Delivered on or before promise' AS DeliveryOutcome,
       COUNT(*) AS Invoices
FROM Sales.Invoices AS i
INNER JOIN Sales.Orders AS o
    ON o.OrderID = i.OrderID
WHERE i.ConfirmedDeliveryTime <= CAST(o.ExpectedDeliveryDate AS datetime)
UNION ALL
SELECT 'Delivered after promise',
       COUNT(*)
FROM Sales.Invoices AS i
INNER JOIN Sales.Orders AS o
    ON o.OrderID = i.OrderID
WHERE i.ConfirmedDeliveryTime > CAST(o.ExpectedDeliveryDate AS datetime)
UNION ALL
SELECT 'Delivery never confirmed',
       COUNT(*)
FROM Sales.Invoices AS i
INNER JOIN Sales.Orders AS o
    ON o.OrderID = i.OrderID
WHERE i.ConfirmedDeliveryTime IS NULL;



/*========================================================
  Section 10: Realised versus Planned Supplier Lead Time
  Purpose: Rule - items arrive within the lead time the catalogue promises
========================================================*/

SELECT COUNT(*) AS PurchaseOrderLinesChecked,
       SUM(CASE WHEN DATEDIFF(DAY, po.OrderDate, pol.LastReceiptDate) > si.LeadTimeDays
                THEN 1 ELSE 0 END) AS ArrivedAfterPlannedLeadTime,
       ROUND(AVG(CAST(DATEDIFF(DAY, po.OrderDate, pol.LastReceiptDate) AS float)), 2) AS AverageDaysTaken,
       MAX(si.LeadTimeDays) AS LongestPlannedLeadTime
FROM Purchasing.PurchaseOrderLines AS pol
INNER JOIN Purchasing.PurchaseOrders AS po
    ON po.PurchaseOrderID = pol.PurchaseOrderID
INNER JOIN Warehouse.StockItems AS si
    ON si.StockItemID = pol.StockItemID
WHERE pol.LastReceiptDate IS NOT NULL;



/*========================================================
  Section 11: Reorder Policy
  Purpose: Rule - stock on hand should sit at or above the reorder level
========================================================*/

SELECT 'Items below reorder level' AS BusinessRule,
       COUNT(*) AS Items
FROM Warehouse.StockItemHoldings
WHERE QuantityOnHand < ReorderLevel
UNION ALL
SELECT 'Items below target stock level',
       COUNT(*)
FROM Warehouse.StockItemHoldings
WHERE QuantityOnHand < TargetStockLevel
UNION ALL
SELECT 'Items above target stock level',
       COUNT(*)
FROM Warehouse.StockItemHoldings
WHERE QuantityOnHand > TargetStockLevel
UNION ALL
SELECT 'Items with no reorder level set',
       COUNT(*)
FROM Warehouse.StockItemHoldings
WHERE ReorderLevel = 0;



/*========================================================
  Section 12: Pricing Rule
  Purpose: Rule - selling price should sit at or below the recommended retail price
========================================================*/

SELECT 'Items priced above recommended retail' AS BusinessRule,
       COUNT(*) AS Items
FROM Warehouse.StockItems
WHERE UnitPrice > RecommendedRetailPrice
UNION ALL
SELECT 'Items with zero cost price',
       COUNT(*)
FROM Warehouse.StockItemHoldings
WHERE LastCostPrice = 0
UNION ALL
SELECT 'Items with zero unit price',
       COUNT(*)
FROM Warehouse.StockItems
WHERE UnitPrice = 0;



/*========================================================
  Section 13: Invoices without Lines
  Purpose: Rule - every invoice must carry at least one line
========================================================*/

SELECT 'Invoices with no invoice lines' AS BusinessRule,
       COUNT(*) AS InvoicesAffected
FROM Sales.Invoices AS i
LEFT JOIN Sales.InvoiceLines AS il
    ON il.InvoiceID = i.InvoiceID
WHERE il.InvoiceID IS NULL
UNION ALL
SELECT 'Orders invoiced more than once',
       COUNT(*)
FROM (
    SELECT OrderID
    FROM Sales.Invoices
    GROUP BY OrderID
    HAVING COUNT(*) > 1
) AS Repeated;



/*========================================================
  Section 14: Invoice Value Built from Lines
  Purpose: Rebuild the invoice value from its lines for later use in Power BI
========================================================*/

SELECT TOP (10)
       i.InvoiceID,
       i.InvoiceDate,
       i.SalespersonPersonID,
       COUNT(il.InvoiceLineID) AS InvoiceLines,
       SUM(il.Quantity) AS UnitsBilled,
       SUM(il.Quantity * il.UnitPrice) AS NetValue,
       SUM(il.TaxAmount) AS TaxValue,
       SUM(il.ExtendedPrice) AS GrossValue
FROM Sales.Invoices AS i
INNER JOIN Sales.InvoiceLines AS il
    ON il.InvoiceID = i.InvoiceID
GROUP BY i.InvoiceID, i.InvoiceDate, i.SalespersonPersonID
ORDER BY GrossValue DESC;



/*========================================================
  Section 15: Rule R05 - Receipt Movement versus Ordered Outers
  Purpose: Check that receiving an outer puts the right number of units in stock
========================================================*/

SELECT COUNT(*) AS ReceiptMovementsChecked,
       SUM(CASE WHEN ABS(st.Quantity - (pol.ReceivedOuters * si.QuantityPerOuter)) > 0.01
                THEN 1 ELSE 0 END) AS RowsThatDoNotTie
FROM Warehouse.StockItemTransactions AS st
INNER JOIN Purchasing.PurchaseOrderLines AS pol
    ON pol.PurchaseOrderID = st.PurchaseOrderID
    AND pol.StockItemID = st.StockItemID
INNER JOIN Warehouse.StockItems AS si
    ON si.StockItemID = st.StockItemID
WHERE st.TransactionTypeID = 11;



/*========================================================
  Section 16: Rule R06 - Stock Issues versus Invoiced Units
  Purpose: Check that billing always relieves the stock ledger
========================================================*/

SELECT COUNT(*) AS IssueMovementsChecked,
       SUM(CASE WHEN ABS(st.Quantity) <> il.Quantity THEN 1 ELSE 0 END) AS RowsThatDoNotTie
FROM Warehouse.StockItemTransactions AS st
INNER JOIN Sales.InvoiceLines AS il
    ON il.InvoiceID = st.InvoiceID
    AND il.StockItemID = st.StockItemID
WHERE st.TransactionTypeID = 10;



/*========================================================
  Section 17: Rule R07 - Reorder Level below Target Stock Level
  Purpose: Check the replenishment parameters are set sensibly
========================================================*/

SELECT COUNT(*) AS ItemsChecked,
       SUM(CASE WHEN ReorderLevel >= TargetStockLevel THEN 1 ELSE 0 END) AS ItemsWithBadParameters
FROM Warehouse.StockItemHoldings;



/*========================================================
  Section 18: Rule R08 - Stock on Hand versus the Ledger
  Purpose: Show that the stock on hand snapshot is not the sum of movements
========================================================*/

SELECT COUNT(*) AS ItemsChecked,
       SUM(CASE WHEN ABS(sh.QuantityOnHand - ISNULL(m.NetMovement, 0)) > 0.01
                THEN 1 ELSE 0 END) AS ItemsThatDoNotReconcile
FROM Warehouse.StockItemHoldings AS sh
LEFT JOIN (
    SELECT StockItemID, SUM(Quantity) AS NetMovement
    FROM Warehouse.StockItemTransactions
    GROUP BY StockItemID
) AS m
    ON m.StockItemID = sh.StockItemID;



/*========================================================
  Section 19: Rule R11 - Line Price versus the Item Master Price
  Purpose: Count lines sold at a price different from the catalogue price
========================================================*/

SELECT COUNT(*) AS OrderLinesChecked,
       SUM(CASE WHEN ol.UnitPrice <> si.UnitPrice THEN 1 ELSE 0 END) AS LinesAtADifferentPrice,
       ROUND(SUM(CASE WHEN ol.UnitPrice <> si.UnitPrice THEN 1 ELSE 0 END) * 100.0 / COUNT(*), 2) AS PctOfLines
FROM Sales.OrderLines AS ol
INNER JOIN Warehouse.StockItems AS si
    ON si.StockItemID = ol.StockItemID;



/*========================================================
  Section 20: Rule R12 - Invoice Item Counts versus Invoice Lines
  Purpose: Test what TotalDryItems and TotalChillerItems actually count
========================================================*/

SELECT COUNT(*) AS InvoicesChecked,
       SUM(CASE WHEN i.TotalDryItems + i.TotalChillerItems <> il.UnitsBilled THEN 1 ELSE 0 END) AS InvoicesThatDoNotTie,
       SUM(CASE WHEN i.TotalDryItems + i.TotalChillerItems <> il.LineCount THEN 1 ELSE 0 END) AS TiesToLineCountInstead
FROM Sales.Invoices AS i
INNER JOIN (
    SELECT InvoiceID,
           SUM(Quantity) AS UnitsBilled,
           COUNT(*) AS LineCount
    FROM Sales.InvoiceLines
    GROUP BY InvoiceID
) AS il
    ON il.InvoiceID = i.InvoiceID;
