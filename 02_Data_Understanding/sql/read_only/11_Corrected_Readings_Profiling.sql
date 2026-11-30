/*========================================================
  Project: Supply Chain Data Analytics
  Phase: Data Profiling
  Module: Corrected Readings Profiling
  Purpose: Re-measure the numbers of Phase 2 that a later
           reading disagreed with, and keep the evidence of
           both the original test and the corrected one.
  Note:  Run order matters for the reader, not for SQL:
         every statement here is a plain SELECT and nothing
         in this file writes to the source database.
========================================================*/

USE WideWorldImporters;
GO


/*========================================================
  Section 1: On-Time Delivery, Original Test Then Corrected
  Purpose: the promise is a date but the confirmation is a
           timestamp, so comparing them directly scores a
           noon delivery as late
========================================================*/

SELECT 'Original test - timestamp against midnight' AS TestName,
       SUM(CASE WHEN i.ConfirmedDeliveryTime <= CAST(o.ExpectedDeliveryDate AS datetime)
                THEN 1 ELSE 0 END) AS OnTime,
       SUM(CASE WHEN i.ConfirmedDeliveryTime > CAST(o.ExpectedDeliveryDate AS datetime)
                THEN 1 ELSE 0 END) AS Late,
       ROUND(SUM(CASE WHEN i.ConfirmedDeliveryTime <= CAST(o.ExpectedDeliveryDate AS datetime)
                      THEN 1 ELSE 0 END) * 100.0 / COUNT(*), 2) AS PctOnTime
FROM Sales.Invoices AS i
INNER JOIN Sales.Orders AS o
    ON o.OrderID = i.OrderID;


SELECT 'Date to date - every confirmed delivery' AS TestName,
       COUNT(*) AS Measurable,
       SUM(CASE WHEN CAST(i.ConfirmedDeliveryTime AS date) <= o.ExpectedDeliveryDate
                THEN 1 ELSE 0 END) AS OnTime,
       ROUND(SUM(CASE WHEN CAST(i.ConfirmedDeliveryTime AS date) <= o.ExpectedDeliveryDate
                      THEN 1 ELSE 0 END) * 100.0 / COUNT(*), 2) AS PctOnTime
FROM Sales.Invoices AS i
INNER JOIN Sales.Orders AS o
    ON o.OrderID = i.OrderID
WHERE i.ConfirmedDeliveryTime IS NOT NULL;


SELECT 'Date to date - observable promises only' AS TestName,
       COUNT(*) AS Measurable,
       SUM(CASE WHEN CAST(i.ConfirmedDeliveryTime AS date) <= o.ExpectedDeliveryDate
                THEN 1 ELSE 0 END) AS OnTime,
       ROUND(SUM(CASE WHEN CAST(i.ConfirmedDeliveryTime AS date) <= o.ExpectedDeliveryDate
                      THEN 1 ELSE 0 END) * 100.0 / COUNT(*), 2) AS PctOnTime
FROM Sales.Invoices AS i
INNER JOIN Sales.Orders AS o
    ON o.OrderID = i.OrderID
WHERE i.ConfirmedDeliveryTime IS NOT NULL
    AND o.ExpectedDeliveryDate <= '2016-05-31';



/*========================================================
  Section 2: Where the Lost Day Sits
  Purpose: the rows the original test called late are
           mostly delivered on the promised calendar day
========================================================*/

SELECT CASE
           WHEN CAST(i.ConfirmedDeliveryTime AS date) = o.ExpectedDeliveryDate
                THEN 'a. same calendar day as the promise'
           WHEN CAST(i.ConfirmedDeliveryTime AS date) < o.ExpectedDeliveryDate
                THEN 'b. earlier than the promise'
           ELSE 'c. a later calendar day than the promise'
       END AS WhereTheDeliveryLanded,
       COUNT(*) AS Invoices,
       MIN(DATEDIFF(SECOND, CAST(o.ExpectedDeliveryDate AS datetime),
                    i.ConfirmedDeliveryTime)) AS ShortestSecondsPastMidnight,
       MAX(DATEDIFF(SECOND, CAST(o.ExpectedDeliveryDate AS datetime),
                    i.ConfirmedDeliveryTime)) AS LongestSecondsPastMidnight
FROM Sales.Invoices AS i
INNER JOIN Sales.Orders AS o
    ON o.OrderID = i.OrderID
WHERE i.ConfirmedDeliveryTime > CAST(o.ExpectedDeliveryDate AS datetime)
GROUP BY CASE
           WHEN CAST(i.ConfirmedDeliveryTime AS date) = o.ExpectedDeliveryDate
                THEN 'a. same calendar day as the promise'
           WHEN CAST(i.ConfirmedDeliveryTime AS date) < o.ExpectedDeliveryDate
                THEN 'b. earlier than the promise'
           ELSE 'c. a later calendar day than the promise'
       END
ORDER BY WhereTheDeliveryLanded;


SELECT CASE
           WHEN DATEDIFF(DAY, o.ExpectedDeliveryDate, CAST(i.ConfirmedDeliveryTime AS date)) <= 0
                THEN 'a. on or before the promise'
           WHEN DATEDIFF(DAY, o.ExpectedDeliveryDate, CAST(i.ConfirmedDeliveryTime AS date)) <= 7
                THEN 'b. up to a week past'
           WHEN DATEDIFF(DAY, o.ExpectedDeliveryDate, CAST(i.ConfirmedDeliveryTime AS date)) <= 30
                THEN 'c. up to a month past'
           ELSE 'd. beyond a month'
       END AS Outcome,
       COUNT(*) AS Invoices
FROM Sales.Invoices AS i
INNER JOIN Sales.Orders AS o
    ON o.OrderID = i.OrderID
WHERE i.ConfirmedDeliveryTime IS NOT NULL
GROUP BY CASE
           WHEN DATEDIFF(DAY, o.ExpectedDeliveryDate, CAST(i.ConfirmedDeliveryTime AS date)) <= 0
                THEN 'a. on or before the promise'
           WHEN DATEDIFF(DAY, o.ExpectedDeliveryDate, CAST(i.ConfirmedDeliveryTime AS date)) <= 7
                THEN 'b. up to a week past'
           WHEN DATEDIFF(DAY, o.ExpectedDeliveryDate, CAST(i.ConfirmedDeliveryTime AS date)) <= 30
                THEN 'c. up to a month past'
           ELSE 'd. beyond a month'
       END
ORDER BY Outcome;



/*========================================================
  Section 3: What the Invoice Header Counts Really Count
  Purpose: test TotalDryItems plus TotalChillerItems against
           billed units and against the number of lines
========================================================*/

SELECT COUNT(*) AS InvoicesChecked,
       SUM(CASE WHEN i.TotalDryItems + i.TotalChillerItems <> il.UnitsBilled THEN 1 ELSE 0 END) AS DoesNotTieToUnits,
       SUM(CASE WHEN i.TotalDryItems + i.TotalChillerItems <> il.LineCount THEN 1 ELSE 0 END) AS DoesNotTieToLineCount
FROM Sales.Invoices AS i
INNER JOIN (
    SELECT InvoiceID,
           SUM(Quantity) AS UnitsBilled,
           COUNT(*) AS LineCount
    FROM Sales.InvoiceLines
    GROUP BY InvoiceID
) AS il
    ON il.InvoiceID = i.InvoiceID;


SELECT TOP (10)
       i.InvoiceID,
       i.TotalDryItems,
       i.TotalChillerItems,
       il.LineCount,
       il.UnitsBilled
FROM Sales.Invoices AS i
INNER JOIN (
    SELECT InvoiceID,
           COUNT(*) AS LineCount,
           SUM(Quantity) AS UnitsBilled
    FROM Sales.InvoiceLines
    GROUP BY InvoiceID
) AS il
    ON il.InvoiceID = i.InvoiceID
ORDER BY i.InvoiceID;


SELECT COUNT(*) AS InvoicesChecked,
       SUM(CASE WHEN i.TotalChillerItems <> ISNULL(ch.ChillerLines, 0) THEN 1 ELSE 0 END) AS ChillerCountNotEqualToChillerLines,
       SUM(CASE WHEN i.TotalDryItems <> il.LineCount - ISNULL(ch.ChillerLines, 0) THEN 1 ELSE 0 END) AS DryCountNotEqualToDryLines
FROM Sales.Invoices AS i
INNER JOIN (
    SELECT InvoiceID,
           COUNT(*) AS LineCount
    FROM Sales.InvoiceLines
    GROUP BY InvoiceID
) AS il
    ON il.InvoiceID = i.InvoiceID
LEFT JOIN (
    SELECT inv.InvoiceID,
           COUNT(*) AS ChillerLines
    FROM Sales.InvoiceLines AS inv
    INNER JOIN Warehouse.StockItems AS si
        ON si.StockItemID = inv.StockItemID
    WHERE si.IsChillerStock = 1
    GROUP BY inv.InvoiceID
) AS ch
    ON ch.InvoiceID = i.InvoiceID;



/*========================================================
  Section 4: Rows Held by the Database
  Purpose: the headline 'total rows' and the share held by
           the largest history table
========================================================*/

SELECT COUNT(*) AS TablesInScope,
       SUM(p.row_count) AS TotalRows
FROM sys.tables AS t
INNER JOIN (
    SELECT object_id, SUM(rows) AS row_count
    FROM sys.partitions
    WHERE index_id IN (0, 1)
    GROUP BY object_id
) AS p
    ON p.object_id = t.object_id;


SELECT t.name AS TableName,
       p.row_count AS Rows
FROM sys.tables AS t
INNER JOIN (
    SELECT object_id, SUM(rows) AS row_count
    FROM sys.partitions
    WHERE index_id IN (0, 1)
    GROUP BY object_id
) AS p
    ON p.object_id = t.object_id
WHERE t.name LIKE '%_Archive'
ORDER BY p.row_count DESC;



/*========================================================
  Section 5: System-Versioned Masters and the Open End
  Purpose: how many masters carry history, and how many of
           their current rows still say ValidTo 9999
========================================================*/

SELECT SCHEMA_NAME(t.schema_id) AS SchemaName,
       t.name AS TableName,
       OBJECT_NAME(t.history_table_id) AS HistoryTable,
       p.row_count AS CurrentRows
FROM sys.tables AS t
INNER JOIN (
    SELECT object_id, SUM(rows) AS row_count
    FROM sys.partitions
    WHERE index_id IN (0, 1)
    GROUP BY object_id
) AS p
    ON p.object_id = t.object_id
WHERE t.is_ms_shipped = 0
    AND t.temporal_type = 2
ORDER BY p.row_count DESC;


SELECT 'Application.Cities' AS MasterTable, COUNT(*) AS CurrentRows,
       SUM(CASE WHEN ValidTo = '9999-12-31 23:59:59.9999999' THEN 1 ELSE 0 END) AS OpenEndedSentinel
FROM Application.Cities
UNION ALL
SELECT 'Application.People', COUNT(*),
       SUM(CASE WHEN ValidTo = '9999-12-31 23:59:59.9999999' THEN 1 ELSE 0 END)
FROM Application.People
UNION ALL
SELECT 'Application.Countries', COUNT(*),
       SUM(CASE WHEN ValidTo = '9999-12-31 23:59:59.9999999' THEN 1 ELSE 0 END)
FROM Application.Countries
UNION ALL
SELECT 'Application.StateProvinces', COUNT(*),
       SUM(CASE WHEN ValidTo = '9999-12-31 23:59:59.9999999' THEN 1 ELSE 0 END)
FROM Application.StateProvinces
UNION ALL
SELECT 'Sales.Customers', COUNT(*),
       SUM(CASE WHEN ValidTo = '9999-12-31 23:59:59.9999999' THEN 1 ELSE 0 END)
FROM Sales.Customers
UNION ALL
SELECT 'Purchasing.Suppliers', COUNT(*),
       SUM(CASE WHEN ValidTo = '9999-12-31 23:59:59.9999999' THEN 1 ELSE 0 END)
FROM Purchasing.Suppliers
UNION ALL
SELECT 'Warehouse.StockItems', COUNT(*),
       SUM(CASE WHEN ValidTo = '9999-12-31 23:59:59.9999999' THEN 1 ELSE 0 END)
FROM Warehouse.StockItems
UNION ALL
SELECT 'Warehouse.PackageTypes', COUNT(*),
       SUM(CASE WHEN ValidTo = '9999-12-31 23:59:59.9999999' THEN 1 ELSE 0 END)
FROM Warehouse.PackageTypes;



/*========================================================
  Section 6: Structural Headlines Re-Stated
  Purpose: compatibility level, in-memory tables, and how
           many tables actually carry a primary key
========================================================*/

SELECT DB_NAME() AS DatabaseName,
       compatibility_level AS CompatibilityLevel
FROM sys.databases
WHERE name = DB_NAME();


SELECT COUNT(*) AS MemoryOptimizedTables
FROM sys.tables
WHERE is_ms_shipped = 0
    AND is_memory_optimized = 1;


SELECT SUM(CASE WHEN pk.parent_object_id IS NOT NULL THEN 1 ELSE 0 END) AS TablesWithPrimaryKey,
       COUNT(*) AS AllTables
FROM sys.tables AS t
LEFT JOIN sys.key_constraints AS pk
    ON pk.parent_object_id = t.object_id
    AND pk.type = 'PK'
WHERE t.is_ms_shipped = 0;


SELECT COUNT(*) AS ViewsInDatabase
FROM sys.views;



/*========================================================
  Section 7: Fill Rate and the Heavy Tail Restated
  Purpose: the two identities the project rests on, in one
           place, with the tail that is not an error
========================================================*/

SELECT SUM(Quantity) AS UnitsOrdered,
       SUM(PickedQuantity) AS UnitsPicked,
       SUM(Quantity) - SUM(PickedQuantity) AS UnitsUnmet,
       ROUND(SUM(PickedQuantity) * 100.0 / SUM(Quantity), 2) AS PctUnitFill
FROM Sales.OrderLines;


SELECT COUNT(DISTINCT StockItemID) AS ItemsWithUnmetDemand
FROM Sales.OrderLines
WHERE PickedQuantity < Quantity;


SELECT COUNT(*) AS LinesAbove100Units,
       SUM(Quantity) AS UnitsOnThoseLines
FROM Sales.OrderLines
WHERE Quantity > 100;


SELECT SUM(Quantity) AS AllOrderedUnits
FROM Sales.OrderLines;


SELECT COUNT(*) AS InvoiceLinesBelowCost
FROM Sales.InvoiceLines
WHERE LineProfit < 0;



/*========================================================
  Section 8: Order to Invoice Compared with Order to Pick
  Purpose: the cycle measured in axis ten is order to pick;
           show whether order to invoice differs
========================================================*/

SELECT COUNT(*) AS InvoicesMeasured,
       ROUND(AVG(CAST(DATEDIFF(DAY, o.OrderDate, i.InvoiceDate) AS float)), 2) AS MeanDays,
       MIN(DATEDIFF(DAY, o.OrderDate, i.InvoiceDate)) AS ShortestDays,
       MAX(DATEDIFF(DAY, o.OrderDate, i.InvoiceDate)) AS LongestDays
FROM Sales.Invoices AS i
INNER JOIN Sales.Orders AS o
    ON o.OrderID = i.OrderID;


SELECT DATEDIFF(DAY, o.OrderDate, i.InvoiceDate) AS DaysToInvoice,
       COUNT(*) AS Invoices
FROM Sales.Invoices AS i
INNER JOIN Sales.Orders AS o
    ON o.OrderID = i.OrderID
GROUP BY DATEDIFF(DAY, o.OrderDate, i.InvoiceDate)
HAVING COUNT(*) > 30000
ORDER BY DaysToInvoice;


SELECT COUNT(*) AS OrdersMeasured,
       ROUND(AVG(CAST(DATEDIFF(DAY, OrderDate, PickingCompletedWhen) AS float)), 2) AS MeanDays,
       MAX(DATEDIFF(DAY, OrderDate, PickingCompletedWhen)) AS LongestDays
FROM Sales.Orders
WHERE PickingCompletedWhen IS NOT NULL;



/*========================================================
  Section 9: The Trading Calendar Behind the Demand Series
  Purpose: the weekday pattern, with the number of distinct
           dates each weekday actually used
========================================================*/

SELECT DATENAME(WEEKDAY, OrderDate) AS Weekday,
       COUNT(*) AS Orders,
       COUNT(DISTINCT OrderDate) AS DaysUsed
FROM Sales.Orders
GROUP BY DATENAME(WEEKDAY, OrderDate)
ORDER BY Orders DESC;


SELECT COUNT(DISTINCT OrderDate) AS DistinctOrderDates,
       MIN(OrderDate) AS FirstOrderDate,
       MAX(OrderDate) AS LastOrderDate
FROM Sales.Orders;
