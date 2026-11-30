/*========================================================
  Project: Supply Chain Data Analytics
  Phase: Data Profiling
  Module: Statistical Profiling
  Purpose: Describe the numeric columns of the supply chain tables
========================================================*/

USE WideWorldImporters;
GO


/*========================================================
  Section 1: Summary Statistics - Sales Order Lines
  Purpose: Show size and spread of demand figures
========================================================*/

SELECT 'Quantity' AS ColumnName,
       COUNT(*) AS RowsChecked,
       MIN(Quantity) AS MinValue,
       MAX(Quantity) AS MaxValue,
       ROUND(AVG(CAST(Quantity AS float)), 2) AS AverageValue,
       ROUND(STDEV(CAST(Quantity AS float)), 2) AS StdDev,
       ROUND(STDEV(CAST(Quantity AS float)) * 100.0 / AVG(CAST(Quantity AS float)), 2) AS VariationPct
FROM Sales.OrderLines
UNION ALL
SELECT 'UnitPrice',
       COUNT(*),
       MIN(UnitPrice),
       MAX(UnitPrice),
       ROUND(AVG(CAST(UnitPrice AS float)), 2),
       ROUND(STDEV(CAST(UnitPrice AS float)), 2),
       ROUND(STDEV(CAST(UnitPrice AS float)) * 100.0 / AVG(CAST(UnitPrice AS float)), 2)
FROM Sales.OrderLines
UNION ALL
SELECT 'PickedQuantity',
       COUNT(*),
       MIN(PickedQuantity),
       MAX(PickedQuantity),
       ROUND(AVG(CAST(PickedQuantity AS float)), 2),
       ROUND(STDEV(CAST(PickedQuantity AS float)), 2),
       ROUND(STDEV(CAST(PickedQuantity AS float)) * 100.0 / AVG(CAST(PickedQuantity AS float)), 2)
FROM Sales.OrderLines
UNION ALL
SELECT 'LineValue (Quantity x UnitPrice)',
       COUNT(*),
       MIN(Quantity * UnitPrice),
       MAX(Quantity * UnitPrice),
       ROUND(AVG(CAST(Quantity * UnitPrice AS float)), 2),
       ROUND(STDEV(CAST(Quantity * UnitPrice AS float)), 2),
       ROUND(STDEV(CAST(Quantity * UnitPrice AS float)) * 100.0 / AVG(CAST(Quantity * UnitPrice AS float)), 2)
FROM Sales.OrderLines;



/*========================================================
  Section 2: Summary Statistics - Purchasing
  Purpose: Describe what the company buys and pays
========================================================*/

SELECT 'OrderedOuters' AS ColumnName,
       COUNT(*) AS RowsChecked,
       MIN(OrderedOuters) AS MinValue,
       MAX(OrderedOuters) AS MaxValue,
       ROUND(AVG(CAST(OrderedOuters AS float)), 2) AS AverageValue,
       ROUND(STDEV(CAST(OrderedOuters AS float)), 2) AS StdDev
FROM Purchasing.PurchaseOrderLines
UNION ALL
SELECT 'ReceivedOuters',
       COUNT(*),
       MIN(ReceivedOuters),
       MAX(ReceivedOuters),
       ROUND(AVG(CAST(ReceivedOuters AS float)), 2),
       ROUND(STDEV(CAST(ReceivedOuters AS float)), 2)
FROM Purchasing.PurchaseOrderLines
UNION ALL
SELECT 'ExpectedUnitPricePerOuter',
       COUNT(*),
       MIN(ExpectedUnitPricePerOuter),
       MAX(ExpectedUnitPricePerOuter),
       ROUND(AVG(CAST(ExpectedUnitPricePerOuter AS float)), 2),
       ROUND(STDEV(CAST(ExpectedUnitPricePerOuter AS float)), 2)
FROM Purchasing.PurchaseOrderLines
UNION ALL
SELECT 'LinePurchaseValue',
       COUNT(*),
       MIN(OrderedOuters * ExpectedUnitPricePerOuter),
       MAX(OrderedOuters * ExpectedUnitPricePerOuter),
       ROUND(AVG(CAST(OrderedOuters * ExpectedUnitPricePerOuter AS float)), 2),
       ROUND(STDEV(CAST(OrderedOuters * ExpectedUnitPricePerOuter AS float)), 2)
FROM Purchasing.PurchaseOrderLines;



/*========================================================
  Section 3: Summary Statistics - Stock Holdings
  Purpose: Describe inventory levels set by the business
========================================================*/

SELECT 'QuantityOnHand' AS ColumnName,
       COUNT(*) AS ItemsChecked,
       MIN(sh.QuantityOnHand) AS MinValue,
       MAX(sh.QuantityOnHand) AS MaxValue,
       ROUND(AVG(CAST(sh.QuantityOnHand AS float)), 2) AS AverageValue,
       ROUND(STDEV(CAST(sh.QuantityOnHand AS float)), 2) AS StdDev
FROM Warehouse.StockItemHoldings AS sh
UNION ALL
SELECT 'ReorderLevel',
       COUNT(*),
       MIN(sh.ReorderLevel),
       MAX(sh.ReorderLevel),
       ROUND(AVG(CAST(sh.ReorderLevel AS float)), 2),
       ROUND(STDEV(CAST(sh.ReorderLevel AS float)), 2)
FROM Warehouse.StockItemHoldings AS sh
UNION ALL
SELECT 'TargetStockLevel',
       COUNT(*),
       MIN(sh.TargetStockLevel),
       MAX(sh.TargetStockLevel),
       ROUND(AVG(CAST(sh.TargetStockLevel AS float)), 2),
       ROUND(STDEV(CAST(sh.TargetStockLevel AS float)), 2)
FROM Warehouse.StockItemHoldings AS sh
UNION ALL
SELECT 'LastCostPrice',
       COUNT(*),
       MIN(sh.LastCostPrice),
       MAX(sh.LastCostPrice),
       ROUND(AVG(CAST(sh.LastCostPrice AS float)), 2),
       ROUND(STDEV(CAST(sh.LastCostPrice AS float)), 2)
FROM Warehouse.StockItemHoldings AS sh
UNION ALL
SELECT 'LeadTimeDays',
       COUNT(*),
       MIN(si.LeadTimeDays),
       MAX(si.LeadTimeDays),
       ROUND(AVG(CAST(si.LeadTimeDays AS float)), 2),
       ROUND(STDEV(CAST(si.LeadTimeDays AS float)), 2)
FROM Warehouse.StockItems AS si
UNION ALL
SELECT 'QuantityPerOuter',
       COUNT(*),
       MIN(si.QuantityPerOuter),
       MAX(si.QuantityPerOuter),
       ROUND(AVG(CAST(si.QuantityPerOuter AS float)), 2),
       ROUND(STDEV(CAST(si.QuantityPerOuter AS float)), 2)
FROM Warehouse.StockItems AS si;



/*========================================================
  Section 4: Quartiles of Order Line Quantity
  Purpose: Split the demand into four equal groups
========================================================*/

SELECT QuantityQuartile,
       MIN(Quantity) AS QuartileMin,
       MAX(Quantity) AS QuartileMax,
       COUNT(*) AS LinesInQuartile
FROM (
    SELECT Quantity,
           NTILE(4) OVER (ORDER BY Quantity) AS QuantityQuartile
    FROM Sales.OrderLines
) AS Quartiles
GROUP BY QuantityQuartile
ORDER BY QuantityQuartile;



/*========================================================
  Section 5: Quartiles of Unit Price
  Purpose: Show how skewed the price range is
========================================================*/

SELECT PriceQuartile,
       MIN(UnitPrice) AS QuartileMin,
       MAX(UnitPrice) AS QuartileMax,
       COUNT(*) AS LinesInQuartile
FROM (
    SELECT UnitPrice,
           NTILE(4) OVER (ORDER BY UnitPrice) AS PriceQuartile
    FROM Sales.OrderLines
) AS PriceBands
GROUP BY PriceQuartile
ORDER BY PriceQuartile;



/*========================================================
  Section 6: Median Without Percentile Functions
  Purpose: Get the middle value by numbering the rows from
           both ends and keeping the rows that meet in the middle
========================================================*/

SELECT 'Quantity' AS ColumnName,
       ROUND(AVG(CAST(Quantity AS float)), 2) AS MedianValue
FROM (
    SELECT Quantity,
           ROW_NUMBER() OVER (ORDER BY Quantity ASC, OrderLineID ASC) AS RowAsc,
           ROW_NUMBER() OVER (ORDER BY Quantity DESC, OrderLineID DESC) AS RowDesc
    FROM Sales.OrderLines
) AS Sorted
WHERE ABS(RowAsc - RowDesc) <= 1
UNION ALL
SELECT 'UnitPrice',
       ROUND(AVG(CAST(UnitPrice AS float)), 2)
FROM (
    SELECT UnitPrice,
           ROW_NUMBER() OVER (ORDER BY UnitPrice ASC, OrderLineID ASC) AS RowAsc,
           ROW_NUMBER() OVER (ORDER BY UnitPrice DESC, OrderLineID DESC) AS RowDesc
    FROM Sales.OrderLines
) AS Sorted
WHERE ABS(RowAsc - RowDesc) <= 1
UNION ALL
SELECT 'LineValue',
       ROUND(AVG(CAST(LineValue AS float)), 2)
FROM (
    SELECT Quantity * UnitPrice AS LineValue,
           ROW_NUMBER() OVER (ORDER BY Quantity * UnitPrice ASC, OrderLineID ASC) AS RowAsc,
           ROW_NUMBER() OVER (ORDER BY Quantity * UnitPrice DESC, OrderLineID DESC) AS RowDesc
    FROM Sales.OrderLines
) AS Sorted
WHERE ABS(RowAsc - RowDesc) <= 1;



/*========================================================
  Section 7: Top 10 Largest Order Lines
  Purpose: Show the biggest single lines placed on the warehouse
========================================================*/

SELECT TOP (10)
       ol.OrderLineID,
       ol.OrderID,
       si.StockItemName,
       ol.Quantity,
       ol.UnitPrice,
       ol.Quantity * ol.UnitPrice AS LineValue
FROM Sales.OrderLines AS ol
INNER JOIN Warehouse.StockItems AS si
    ON si.StockItemID = ol.StockItemID
ORDER BY ol.Quantity * ol.UnitPrice DESC;



/*========================================================
  Section 8: Top 10 Highest Priced Order Lines
  Purpose: Show the most expensive unit prices actually sold
========================================================*/

SELECT TOP (10)
       ol.OrderLineID,
       ol.OrderID,
       si.StockItemName,
       ol.Quantity,
       ol.UnitPrice
FROM Sales.OrderLines AS ol
INNER JOIN Warehouse.StockItems AS si
    ON si.StockItemID = ol.StockItemID
ORDER BY ol.UnitPrice DESC;



/*========================================================
  Section 9: Negative and Zero Values
  Purpose: Find quantities or prices that should never be non-positive
========================================================*/

SELECT 'OrderLines with Quantity <= 0' AS CheckName,
       COUNT(*) AS RowsFound
FROM Sales.OrderLines
WHERE Quantity <= 0
UNION ALL
SELECT 'OrderLines with UnitPrice <= 0',
       COUNT(*)
FROM Sales.OrderLines
WHERE UnitPrice <= 0
UNION ALL
SELECT 'InvoiceLines with negative LineProfit',
       COUNT(*)
FROM Sales.InvoiceLines
WHERE LineProfit < 0
UNION ALL
SELECT 'StockItemTransactions with negative Quantity',
       COUNT(*)
FROM Warehouse.StockItemTransactions
WHERE Quantity < 0
UNION ALL
SELECT 'StockItemHoldings with negative QuantityOnHand',
       COUNT(*)
FROM Warehouse.StockItemHoldings
WHERE QuantityOnHand < 0
UNION ALL
SELECT 'PurchaseOrderLines with zero OrderedOuters',
       COUNT(*)
FROM Purchasing.PurchaseOrderLines
WHERE OrderedOuters <= 0;
