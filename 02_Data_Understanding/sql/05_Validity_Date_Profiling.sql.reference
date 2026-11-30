/*========================================================
  Project: Supply Chain Data Analytics
  Phase: Data Profiling
  Module: Validity & Date Profiling
  Purpose: Check date ranges and impossible date sequences
========================================================*/

USE WideWorldImporters;
GO


/*========================================================
  Section 1: Date Range per Column
  Purpose: Find the first and last date in each key date field
========================================================*/

SELECT 'Orders.OrderDate' AS DateColumn,
       MIN(OrderDate) AS MinDate,
       MAX(OrderDate) AS MaxDate,
       DATEDIFF(DAY, MIN(OrderDate), MAX(OrderDate)) + 1 AS DaySpan
FROM Sales.Orders
UNION ALL
SELECT 'Orders.ExpectedDeliveryDate',
       MIN(ExpectedDeliveryDate),
       MAX(ExpectedDeliveryDate),
       DATEDIFF(DAY, MIN(ExpectedDeliveryDate), MAX(ExpectedDeliveryDate)) + 1
FROM Sales.Orders
UNION ALL
SELECT 'Orders.PickingCompletedWhen',
       MIN(PickingCompletedWhen),
       MAX(PickingCompletedWhen),
       DATEDIFF(DAY, MIN(PickingCompletedWhen), MAX(PickingCompletedWhen)) + 1
FROM Sales.Orders
UNION ALL
SELECT 'Invoices.InvoiceDate',
       MIN(InvoiceDate),
       MAX(InvoiceDate),
       DATEDIFF(DAY, MIN(InvoiceDate), MAX(InvoiceDate)) + 1
FROM Sales.Invoices
UNION ALL
SELECT 'Invoices.ConfirmedDeliveryTime',
       MIN(ConfirmedDeliveryTime),
       MAX(ConfirmedDeliveryTime),
       DATEDIFF(DAY, MIN(ConfirmedDeliveryTime), MAX(ConfirmedDeliveryTime)) + 1
FROM Sales.Invoices
UNION ALL
SELECT 'PurchaseOrders.OrderDate',
       MIN(OrderDate),
       MAX(OrderDate),
       DATEDIFF(DAY, MIN(OrderDate), MAX(OrderDate)) + 1
FROM Purchasing.PurchaseOrders
UNION ALL
SELECT 'PurchaseOrders.ExpectedDeliveryDate',
       MIN(ExpectedDeliveryDate),
       MAX(ExpectedDeliveryDate),
       DATEDIFF(DAY, MIN(ExpectedDeliveryDate), MAX(ExpectedDeliveryDate)) + 1
FROM Purchasing.PurchaseOrders
UNION ALL
SELECT 'PurchaseOrderLines.LastReceiptDate',
       MIN(LastReceiptDate),
       MAX(LastReceiptDate),
       DATEDIFF(DAY, MIN(LastReceiptDate), MAX(LastReceiptDate)) + 1
FROM Purchasing.PurchaseOrderLines
UNION ALL
SELECT 'StockItemTransactions.TransactionOccurredWhen',
       MIN(TransactionOccurredWhen),
       MAX(TransactionOccurredWhen),
       DATEDIFF(DAY, MIN(TransactionOccurredWhen), MAX(TransactionOccurredWhen)) + 1
FROM Warehouse.StockItemTransactions
ORDER BY DateColumn;



/*========================================================
  Section 2: Impossible Date Sequences - Sales
  Purpose: Count orders whose dates contradict each other
========================================================*/

SELECT 'Expected before Order' AS RuleCheck,
       COUNT(*) AS Violations
FROM Sales.Orders
WHERE ExpectedDeliveryDate < OrderDate
UNION ALL
SELECT 'Invoiced before Ordered',
       COUNT(*)
FROM Sales.Invoices AS i
INNER JOIN Sales.Orders AS o
    ON o.OrderID = i.OrderID
WHERE i.InvoiceDate < o.OrderDate
UNION ALL
SELECT 'Picked before Order',
       COUNT(*)
FROM Sales.Orders
WHERE PickingCompletedWhen < OrderDate
UNION ALL
SELECT 'Delivery Confirmed before Invoice',
       COUNT(*)
FROM Sales.Invoices
WHERE ConfirmedDeliveryTime < InvoiceDate;



/*========================================================
  Section 3: Impossible Date Sequences - Purchasing
  Purpose: Count purchase order lines received or promised wrongly
========================================================*/

SELECT 'Expected before PO Order' AS RuleCheck,
       COUNT(*) AS Violations
FROM Purchasing.PurchaseOrders
WHERE ExpectedDeliveryDate < OrderDate
UNION ALL
SELECT 'Received before PO Order',
       COUNT(*)
FROM Purchasing.PurchaseOrderLines AS pol
INNER JOIN Purchasing.PurchaseOrders AS po
    ON po.PurchaseOrderID = pol.PurchaseOrderID
WHERE pol.LastReceiptDate < po.OrderDate
UNION ALL
SELECT 'Received after PO Expected',
       COUNT(*)
FROM Purchasing.PurchaseOrderLines AS pol
INNER JOIN Purchasing.PurchaseOrders AS po
    ON po.PurchaseOrderID = pol.PurchaseOrderID
WHERE pol.LastReceiptDate > po.ExpectedDeliveryDate;



/*========================================================
  Section 4: Dates Outside the Data Window
  Purpose: Show records that promise delivery beyond the last order
========================================================*/

SELECT 'Orders' AS TableName,
       COUNT(*) AS TotalRows,
       SUM(CASE WHEN o.ExpectedDeliveryDate > w.LastOrderDate THEN 1 ELSE 0 END) AS BeyondLastOrderDate
FROM Sales.Orders AS o
CROSS JOIN (SELECT MAX(OrderDate) AS LastOrderDate FROM Sales.Orders) AS w
UNION ALL
SELECT 'PurchaseOrders',
       COUNT(*),
       SUM(CASE WHEN po.ExpectedDeliveryDate > w.LastOrderDate THEN 1 ELSE 0 END)
FROM Purchasing.PurchaseOrders AS po
CROSS JOIN (SELECT MAX(OrderDate) AS LastOrderDate FROM Sales.Orders) AS w;



/*========================================================
  Section 5: Sentinel Dates
  Purpose: Find placeholder end dates meaning the row is still current
========================================================*/

SELECT 'StockItems' AS TableName,
       COUNT(*) AS RowsWithPlaceholderDate
FROM Warehouse.StockItems
WHERE ValidTo > '2099-12-31'
UNION ALL
SELECT 'StockGroups', COUNT(*)
FROM Warehouse.StockGroups
WHERE ValidTo > '2099-12-31'
UNION ALL
SELECT 'Suppliers', COUNT(*)
FROM Purchasing.Suppliers
WHERE ValidTo > '2099-12-31'
UNION ALL
SELECT 'Customers', COUNT(*)
FROM Sales.Customers
WHERE ValidTo > '2099-12-31';



/*========================================================
  Section 6: Monthly Order Volume
  Purpose: Confirm the data window and find thin months
========================================================*/

SELECT YEAR(OrderDate) AS OrderYear,
       MONTH(OrderDate) AS OrderMonth,
       COUNT(*) AS OrdersPlaced
FROM Sales.Orders
GROUP BY YEAR(OrderDate), MONTH(OrderDate)
ORDER BY OrderYear, OrderMonth;



/*========================================================
  Section 7: Last Month Compared to Normal
  Purpose: Show that the final month is incomplete
========================================================*/

SELECT COUNT(*) AS OrdersInLastMonth
FROM Sales.Orders
WHERE OrderDate >= '2016-05-01'
    AND OrderDate < '2016-06-01';

SELECT COUNT(*) AS AverageOrdersPerFullMonth
FROM Sales.Orders
WHERE OrderDate >= '2013-01-01'
    AND OrderDate < '2016-05-01';



/*========================================================
  Section 8: Text Validity
  Purpose: Check values that must only be 0 or 1
========================================================*/

SELECT 'IsUndersupplyBackordered' AS FlagColumn,
       COUNT(*) AS TotalRows,
       SUM(CASE WHEN IsUndersupplyBackordered NOT IN (0, 1) THEN 1 ELSE 0 END) AS InvalidValues,
       MIN(CAST(IsUndersupplyBackordered AS int)) AS MinValue,
       MAX(CAST(IsUndersupplyBackordered AS int)) AS MaxValue
FROM Sales.Orders
UNION ALL
SELECT 'IsOrderLineFinalized',
       COUNT(*),
       SUM(CASE WHEN IsOrderLineFinalized NOT IN (0, 1) THEN 1 ELSE 0 END),
       MIN(CAST(IsOrderLineFinalized AS int)),
       MAX(CAST(IsOrderLineFinalized AS int))
FROM Purchasing.PurchaseOrderLines
UNION ALL
SELECT 'IsChillerStock',
       COUNT(*),
       SUM(CASE WHEN IsChillerStock NOT IN (0, 1) THEN 1 ELSE 0 END),
       MIN(CAST(IsChillerStock AS int)),
       MAX(CAST(IsChillerStock AS int))
FROM Warehouse.StockItems;
