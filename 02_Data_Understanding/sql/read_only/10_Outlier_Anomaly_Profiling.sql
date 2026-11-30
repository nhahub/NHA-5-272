/*========================================================
  Project: Supply Chain Data Analytics
  Phase: Data Profiling
  Module: Outlier & Anomaly Profiling
  Purpose: Flag unusual values for investigation, not as errors
========================================================*/

USE WideWorldImporters;
GO


/*========================================================
  Section 1: Order Line Quantity Bands
  Purpose: Group the lines the warehouse handles by size
========================================================*/

SELECT CASE
           WHEN Quantity = 1 THEN 'a. 1 unit'
           WHEN Quantity BETWEEN 2 AND 5 THEN 'b. 2 to 5 units'
           WHEN Quantity BETWEEN 6 AND 20 THEN 'c. 6 to 20 units'
           WHEN Quantity BETWEEN 21 AND 100 THEN 'd. 21 to 100 units'
           WHEN Quantity BETWEEN 101 AND 500 THEN 'e. 101 to 500 units'
           ELSE 'f. above 500 units'
       END AS QuantityBand,
       COUNT(*) AS OrderLines,
       ROUND(COUNT(*) * 100.0 / (SELECT COUNT(*) FROM Sales.OrderLines), 2) AS PctOfLines
FROM Sales.OrderLines
GROUP BY CASE
           WHEN Quantity = 1 THEN 'a. 1 unit'
           WHEN Quantity BETWEEN 2 AND 5 THEN 'b. 2 to 5 units'
           WHEN Quantity BETWEEN 6 AND 20 THEN 'c. 6 to 20 units'
           WHEN Quantity BETWEEN 21 AND 100 THEN 'd. 21 to 100 units'
           WHEN Quantity BETWEEN 101 AND 500 THEN 'e. 101 to 500 units'
           ELSE 'f. above 500 units'
       END
ORDER BY QuantityBand;



/*========================================================
  Section 2: Unit Price Bands
  Purpose: Group the selling prices into readable ranges
========================================================*/

SELECT CASE
           WHEN UnitPrice < 10 THEN 'a. under 10'
           WHEN UnitPrice < 50 THEN 'b. 10 to 49'
           WHEN UnitPrice < 100 THEN 'c. 50 to 99'
           WHEN UnitPrice < 300 THEN 'd. 100 to 299'
           ELSE 'e. 300 and above'
       END AS PriceBand,
       COUNT(*) AS OrderLines,
       ROUND(COUNT(*) * 100.0 / (SELECT COUNT(*) FROM Sales.OrderLines), 2) AS PctOfLines
FROM Sales.OrderLines
GROUP BY CASE
           WHEN UnitPrice < 10 THEN 'a. under 10'
           WHEN UnitPrice < 50 THEN 'b. 10 to 49'
           WHEN UnitPrice < 100 THEN 'c. 50 to 99'
           WHEN UnitPrice < 300 THEN 'd. 100 to 299'
           ELSE 'e. 300 and above'
       END
ORDER BY PriceBand;



/*========================================================
  Section 3: Values Above the Upper Statistical Limit
  Purpose: Flag lines sitting more than two standard deviations above the average
========================================================*/

SELECT 'Quantity' AS ColumnName,
       ROUND(AVG(ol.Quantity * 1.0), 2) AS AverageValue,
       ROUND(AVG(ol.Quantity * 1.0) + 2 * STDEV(ol.Quantity * 1.0), 2) AS UpperLimit,
       SUM(CASE WHEN ol.Quantity > stats.UpperLimit THEN 1 ELSE 0 END) AS LinesAboveLimit,
       MAX(ol.Quantity) AS HighestValue
FROM Sales.OrderLines AS ol
CROSS JOIN (
    SELECT AVG(Quantity * 1.0) + 2 * STDEV(Quantity * 1.0) AS UpperLimit
    FROM Sales.OrderLines
) AS stats
GROUP BY stats.UpperLimit;

SELECT 'UnitPrice' AS ColumnName,
       ROUND(AVG(ol.UnitPrice * 1.0), 2) AS AverageValue,
       ROUND(AVG(ol.UnitPrice * 1.0) + 2 * STDEV(ol.UnitPrice * 1.0), 2) AS UpperLimit,
       SUM(CASE WHEN ol.UnitPrice > stats.UpperLimit THEN 1 ELSE 0 END) AS LinesAboveLimit,
       MAX(ol.UnitPrice) AS HighestValue
FROM Sales.OrderLines AS ol
CROSS JOIN (
    SELECT AVG(UnitPrice * 1.0) + 2 * STDEV(UnitPrice * 1.0) AS UpperLimit
    FROM Sales.OrderLines
) AS stats
GROUP BY stats.UpperLimit;

SELECT 'LineValue' AS ColumnName,
       ROUND(AVG(ol.Quantity * ol.UnitPrice * 1.0), 2) AS AverageValue,
       ROUND(AVG(ol.Quantity * ol.UnitPrice * 1.0) + 2 * STDEV(ol.Quantity * ol.UnitPrice * 1.0), 2) AS UpperLimit,
       SUM(CASE WHEN ol.Quantity * ol.UnitPrice > stats.UpperLimit THEN 1 ELSE 0 END) AS LinesAboveLimit,
       MAX(ol.Quantity * ol.UnitPrice) AS HighestValue
FROM Sales.OrderLines AS ol
CROSS JOIN (
    SELECT AVG(Quantity * UnitPrice * 1.0) + 2 * STDEV(Quantity * UnitPrice * 1.0) AS UpperLimit
    FROM Sales.OrderLines
) AS stats
GROUP BY stats.UpperLimit;



/*========================================================
  Section 4: Order Cycle Time Bands
  Purpose: Measure the days between ordering and picking
========================================================*/

SELECT CASE
           WHEN PickingCompletedWhen IS NULL THEN 'a. never picked'
           WHEN DATEDIFF(DAY, OrderDate, PickingCompletedWhen) = 0 THEN 'b. same day'
           WHEN DATEDIFF(DAY, OrderDate, PickingCompletedWhen) <= 7 THEN 'c. within a week'
           WHEN DATEDIFF(DAY, OrderDate, PickingCompletedWhen) <= 30 THEN 'd. within a month'
           WHEN DATEDIFF(DAY, OrderDate, PickingCompletedWhen) <= 90 THEN 'e. within 90 days'
           ELSE 'f. over 90 days'
       END AS CycleBand,
       COUNT(*) AS Orders
FROM Sales.Orders
GROUP BY CASE
           WHEN PickingCompletedWhen IS NULL THEN 'a. never picked'
           WHEN DATEDIFF(DAY, OrderDate, PickingCompletedWhen) = 0 THEN 'b. same day'
           WHEN DATEDIFF(DAY, OrderDate, PickingCompletedWhen) <= 7 THEN 'c. within a week'
           WHEN DATEDIFF(DAY, OrderDate, PickingCompletedWhen) <= 30 THEN 'd. within a month'
           WHEN DATEDIFF(DAY, OrderDate, PickingCompletedWhen) <= 90 THEN 'e. within 90 days'
           ELSE 'f. over 90 days'
       END
ORDER BY CycleBand;



/*========================================================
  Section 5: The Longest Order Cycles
  Purpose: Name the orders that took the warehouse the most time
========================================================*/

SELECT TOP (10)
       OrderID,
       CustomerID,
       OrderDate,
       PickingCompletedWhen,
       DATEDIFF(DAY, OrderDate, PickingCompletedWhen) AS DaysToPick
FROM Sales.Orders
WHERE PickingCompletedWhen IS NOT NULL
ORDER BY DaysToPick DESC;



/*========================================================
  Section 6: Monthly Demand and Its Jumps
  Purpose: Compare each month with the month before
========================================================*/

SELECT MonthStart,
       OrdersPlaced,
       PreviousMonthOrders,
       OrdersPlaced - PreviousMonthOrders AS ChangeInOrders,
       ROUND((OrdersPlaced - PreviousMonthOrders) * 100.0 / NULLIF(PreviousMonthOrders, 0), 1) AS PctChange
FROM (
    SELECT DATEADD(MONTH, DATEDIFF(MONTH, 0, OrderDate), 0) AS MonthStart,
           COUNT(*) AS OrdersPlaced,
           LAG(COUNT(*), 1) OVER (ORDER BY DATEADD(MONTH, DATEDIFF(MONTH, 0, OrderDate), 0)) AS PreviousMonthOrders
    FROM Sales.Orders
    GROUP BY DATEADD(MONTH, DATEDIFF(MONTH, 0, OrderDate), 0)
) AS Monthly
ORDER BY MonthStart;



/*========================================================
  Section 7: Busiest Items
  Purpose: Find the items that carry most of the demand
========================================================*/

SELECT TOP (10)
       si.StockItemName,
       COUNT(ol.OrderLineID) AS TimesOrdered,
       SUM(ol.Quantity) AS UnitsOrdered
FROM Sales.OrderLines AS ol
INNER JOIN Warehouse.StockItems AS si
    ON si.StockItemID = ol.StockItemID
GROUP BY si.StockItemName
ORDER BY UnitsOrdered DESC;



/*========================================================
  Section 8: Supplier Concentration
  Purpose: Show how much buying sits with a few suppliers
========================================================*/

SELECT s.SupplierName,
       COUNT(pol.PurchaseOrderLineID) AS POLines,
       SUM(pol.OrderedOuters * pol.ExpectedUnitPricePerOuter) AS PurchaseValue,
       ROUND(SUM(pol.OrderedOuters * pol.ExpectedUnitPricePerOuter) * 100.0
             / (SELECT SUM(OrderedOuters * ExpectedUnitPricePerOuter) FROM Purchasing.PurchaseOrderLines), 2) AS PctOfPurchasing
FROM Purchasing.PurchaseOrderLines AS pol
INNER JOIN Purchasing.PurchaseOrders AS po
    ON po.PurchaseOrderID = pol.PurchaseOrderID
INNER JOIN Purchasing.Suppliers AS s
    ON s.SupplierID = po.SupplierID
GROUP BY s.SupplierName
ORDER BY PurchaseValue DESC;



/*========================================================
  Section 9: Stock Exposure
  Purpose: Compare stock on hand against the target the business set
========================================================*/

SELECT CASE
           WHEN sh.QuantityOnHand <= 0 THEN 'a. out of stock'
           WHEN sh.QuantityOnHand < sh.ReorderLevel THEN 'b. below reorder level'
           WHEN sh.QuantityOnHand < sh.TargetStockLevel THEN 'c. between reorder and target'
           WHEN sh.QuantityOnHand = sh.TargetStockLevel THEN 'd. exactly at target'
           ELSE 'e. above target'
       END AS StockBand,
       COUNT(*) AS Items
FROM Warehouse.StockItemHoldings AS sh
GROUP BY CASE
           WHEN sh.QuantityOnHand <= 0 THEN 'a. out of stock'
           WHEN sh.QuantityOnHand < sh.ReorderLevel THEN 'b. below reorder level'
           WHEN sh.QuantityOnHand < sh.TargetStockLevel THEN 'c. between reorder and target'
           WHEN sh.QuantityOnHand = sh.TargetStockLevel THEN 'd. exactly at target'
           ELSE 'e. above target'
       END
ORDER BY StockBand;



/*========================================================
  Section 10: Items furthest from their Target Level
  Purpose: Name the biggest overstocks and the biggest shortfalls
========================================================*/

SELECT TOP (10)
       si.StockItemName,
       sh.QuantityOnHand,
       sh.TargetStockLevel,
       sh.QuantityOnHand - sh.TargetStockLevel AS AgainstTarget,
       ROUND(sh.QuantityOnHand * 1.0 / NULLIF(sh.TargetStockLevel, 0), 2) AS CoverageRatio
FROM Warehouse.StockItemHoldings AS sh
INNER JOIN Warehouse.StockItems AS si
    ON si.StockItemID = sh.StockItemID
ORDER BY ABS(sh.QuantityOnHand - sh.TargetStockLevel) DESC;



/*========================================================
  Section 11: Unfilled Demand
  Purpose: Show the lines where the customer did not get the full quantity
========================================================*/

SELECT TOP (10)
       si.StockItemName,
       COUNT(*) AS ShortLines,
       SUM(ol.Quantity - ol.PickedQuantity) AS UnitsNotSupplied
FROM Sales.OrderLines AS ol
INNER JOIN Warehouse.StockItems AS si
    ON si.StockItemID = ol.StockItemID
WHERE ol.PickedQuantity < ol.Quantity
GROUP BY si.StockItemName
ORDER BY UnitsNotSupplied DESC;



/*========================================================
  Section 12: Days Without Orders
  Purpose: Check for silent gaps inside the trading calendar
========================================================*/

SELECT COUNT(*) AS TradingDaysWithOrders
FROM (
    SELECT DISTINCT OrderDate
    FROM Sales.Orders
) AS ActiveDays;

SELECT DATENAME(WEEKDAY, OrderDate) AS Weekday,
       COUNT(*) AS Orders
FROM Sales.Orders
GROUP BY DATENAME(WEEKDAY, OrderDate)
ORDER BY Orders DESC;
