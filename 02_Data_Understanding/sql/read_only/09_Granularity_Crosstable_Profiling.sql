/*========================================================
  Project: Supply Chain Data Analytics
  Phase: Data Profiling
  Module: Granularity & Cross-Table Profiling
  Purpose: Confirm what one row means and whether the tables agree
========================================================*/

USE WideWorldImporters;
GO


/*========================================================
  Section 1: Row Counts of the Spine Tables
  Purpose: State the size of every table used for the KPIs
========================================================*/

SELECT 'Sales.Orders' AS TableName, COUNT(*) AS RowsInTable
FROM Sales.Orders
UNION ALL
SELECT 'Sales.OrderLines', COUNT(*) FROM Sales.OrderLines
UNION ALL
SELECT 'Sales.Invoices', COUNT(*) FROM Sales.Invoices
UNION ALL
SELECT 'Sales.InvoiceLines', COUNT(*) FROM Sales.InvoiceLines
UNION ALL
SELECT 'Purchasing.PurchaseOrders', COUNT(*) FROM Purchasing.PurchaseOrders
UNION ALL
SELECT 'Purchasing.PurchaseOrderLines', COUNT(*) FROM Purchasing.PurchaseOrderLines
UNION ALL
SELECT 'Warehouse.StockItems', COUNT(*) FROM Warehouse.StockItems
UNION ALL
SELECT 'Warehouse.StockItemHoldings', COUNT(*) FROM Warehouse.StockItemHoldings
UNION ALL
SELECT 'Warehouse.StockItemTransactions', COUNT(*) FROM Warehouse.StockItemTransactions
UNION ALL
SELECT 'Sales.Customers', COUNT(*) FROM Sales.Customers
UNION ALL
SELECT 'Purchasing.Suppliers', COUNT(*) FROM Purchasing.Suppliers
ORDER BY TableName;



/*========================================================
  Section 2: Lines per Document
  Purpose: Show the average number of lines sitting under one order or invoice
========================================================*/

SELECT 'OrderLines per Order' AS GranularityCheck,
       MIN(LinesPerOrder) AS Minimum,
       MAX(LinesPerOrder) AS Maximum,
       ROUND(AVG(CAST(LinesPerOrder AS float)), 2) AS Average
FROM (
    SELECT OrderID, COUNT(*) AS LinesPerOrder
    FROM Sales.OrderLines
    GROUP BY OrderID
) AS PerOrder;

SELECT 'InvoiceLines per Invoice' AS GranularityCheck,
       MIN(LinesPerInvoice) AS Minimum,
       MAX(LinesPerInvoice) AS Maximum,
       ROUND(AVG(CAST(LinesPerInvoice AS float)), 2) AS Average
FROM (
    SELECT InvoiceID, COUNT(*) AS LinesPerInvoice
    FROM Sales.InvoiceLines
    GROUP BY InvoiceID
) AS PerInvoice;

SELECT 'PO lines per Purchase Order' AS GranularityCheck,
       MIN(LinesPerOrder) AS Minimum,
       MAX(LinesPerOrder) AS Maximum,
       ROUND(AVG(CAST(LinesPerOrder AS float)), 2) AS Average
FROM (
    SELECT PurchaseOrderID, COUNT(*) AS LinesPerOrder
    FROM Purchasing.PurchaseOrderLines
    GROUP BY PurchaseOrderID
) AS PerOrder;



/*========================================================
  Section 3: Orders per Customer
  Purpose: Show the customer grain of the sales history
========================================================*/

SELECT MIN(OrdersPerCustomer) AS Minimum,
       MAX(OrdersPerCustomer) AS Maximum,
       ROUND(AVG(CAST(OrdersPerCustomer AS float)), 2) AS Average
FROM (
    SELECT CustomerID, COUNT(*) AS OrdersPerCustomer
    FROM Sales.Orders
    GROUP BY CustomerID
) AS PerCustomer;



/*========================================================
  Section 4: Sales Orders versus Sales Invoices
  Purpose: Check the two tables describe the same volume of trade
========================================================*/

SELECT COUNT(DISTINCT o.OrderID) AS Orders,
       COUNT(ol.OrderLineID) AS OrderLines,
       SUM(ol.Quantity) AS UnitsOrdered,
       SUM(ol.Quantity * ol.UnitPrice) AS ValueOrdered
FROM Sales.Orders AS o
INNER JOIN Sales.OrderLines AS ol
    ON ol.OrderID = o.OrderID;

SELECT COUNT(DISTINCT i.InvoiceID) AS Invoices,
       COUNT(il.InvoiceLineID) AS InvoiceLines,
       SUM(il.Quantity) AS UnitsBilled,
       SUM(il.ExtendedPrice) AS ValueBilled
FROM Sales.Invoices AS i
INNER JOIN Sales.InvoiceLines AS il
    ON il.InvoiceID = i.InvoiceID;



/*========================================================
  Section 5: Ordered Units versus Billed Units per Item
  Purpose: Compare the same item across the two document flows
========================================================*/

SELECT TOP (15)
       si.StockItemName,
       ol.UnitsOrdered,
       il.UnitsBilled,
       ol.UnitsOrdered - il.UnitsBilled AS Gap
FROM Warehouse.StockItems AS si
INNER JOIN (
    SELECT StockItemID, SUM(Quantity) AS UnitsOrdered
    FROM Sales.OrderLines
    GROUP BY StockItemID
) AS ol
    ON ol.StockItemID = si.StockItemID
INNER JOIN (
    SELECT StockItemID, SUM(Quantity) AS UnitsBilled
    FROM Sales.InvoiceLines
    GROUP BY StockItemID
) AS il
    ON il.StockItemID = si.StockItemID
ORDER BY Gap DESC;



/*========================================================
  Section 6: Stock Issues versus Billed Units
  Purpose: Check the sales movements recorded in the ledger
========================================================*/

SELECT 'Stock Issue movements' AS MovementType,
       COUNT(*) AS Movements,
       SUM(ABS(st.Quantity)) AS Units
FROM Warehouse.StockItemTransactions AS st
WHERE st.TransactionTypeID = 10
UNION ALL
SELECT 'Units on invoice lines',
       COUNT(*),
       SUM(il.Quantity)
FROM Sales.InvoiceLines AS il;



/*========================================================
  Section 7: Purchase Receipts versus Stock Movements
  Purpose: Check receiving is recorded in the ledger
========================================================*/

SELECT 'Outers received on purchase orders' AS MovementType,
       COUNT(*) AS RowsChecked,
       SUM(pol.ReceivedOuters) AS Outers
FROM Purchasing.PurchaseOrderLines AS pol
WHERE pol.ReceivedOuters > 0
UNION ALL
SELECT 'Stock Receipt movements',
       COUNT(*),
       SUM(st.Quantity)
FROM Warehouse.StockItemTransactions AS st
WHERE st.TransactionTypeID = 11;



/*========================================================
  Section 8: Ledger Balance versus Stock on Hand
  Purpose: Show that stock on hand is a snapshot, not a running total
========================================================*/

SELECT TOP (10)
       si.StockItemName,
       sh.QuantityOnHand,
       SUM(st.Quantity) AS NetMovementsInLedger,
       sh.QuantityOnHand - SUM(st.Quantity) AS Difference
FROM Warehouse.StockItemHoldings AS sh
INNER JOIN Warehouse.StockItems AS si
    ON si.StockItemID = sh.StockItemID
INNER JOIN Warehouse.StockItemTransactions AS st
    ON st.StockItemID = sh.StockItemID
GROUP BY si.StockItemName, sh.QuantityOnHand
ORDER BY ABS(sh.QuantityOnHand - SUM(st.Quantity)) DESC;



/*========================================================
  Section 9: Items Never Traded
  Purpose: Find catalogue rows with no sales or movement activity
========================================================*/

SELECT COUNT(DISTINCT si.StockItemID) AS ItemsInCatalogue,
       COUNT(DISTINCT ol.StockItemID) AS ItemsTradedOnAnOrder
FROM Warehouse.StockItems AS si
LEFT JOIN Sales.OrderLines AS ol
    ON ol.StockItemID = si.StockItemID;

SELECT COUNT(DISTINCT si.StockItemID) AS ItemsInCatalogue,
       COUNT(DISTINCT st.StockItemID) AS ItemsWithLedgerActivity
FROM Warehouse.StockItems AS si
LEFT JOIN Warehouse.StockItemTransactions AS st
    ON st.StockItemID = si.StockItemID;



/*========================================================
  Section 10: Date Coverage per Table
  Purpose: Confirm every table spans the same analysis window
========================================================*/

SELECT 'Orders' AS TableName,
       MIN(OrderDate) AS FirstDate,
       MAX(OrderDate) AS LastDate
FROM Sales.Orders
UNION ALL
SELECT 'Invoices', MIN(InvoiceDate), MAX(InvoiceDate) FROM Sales.Invoices
UNION ALL
SELECT 'PurchaseOrders', MIN(OrderDate), MAX(OrderDate) FROM Purchasing.PurchaseOrders
UNION ALL
SELECT 'StockItemTransactions', MIN(TransactionOccurredWhen), MAX(TransactionOccurredWhen)
FROM Warehouse.StockItemTransactions;
