/*========================================================
  Project: Supply Chain Data Analytics
  Phase: Data Profiling
  Module: Categorical Profiling
  Purpose: Show how values are spread across category columns
========================================================*/

USE WideWorldImporters;
GO


/*========================================================
  Section 1: Stock Groups
  Purpose: See which product groups carry the demand
========================================================*/

SELECT sg.StockGroupName,
       COUNT(sisg.StockItemID) AS ItemsInGroup
FROM Warehouse.StockGroups AS sg
LEFT JOIN Warehouse.StockItemStockGroups AS sisg
    ON sisg.StockGroupID = sg.StockGroupID
GROUP BY sg.StockGroupName
ORDER BY ItemsInGroup DESC;



/*========================================================
  Section 2: Categories per Item
  Purpose: Count distinct values in the short category columns
========================================================*/

SELECT 'Brand' AS ColumnName,
       COUNT(DISTINCT Brand) AS DistinctValues,
       COUNT(Brand) AS RowsWithValue,
       COUNT(*) AS TotalRows
FROM Warehouse.StockItems
UNION ALL
SELECT 'Size',
       COUNT(DISTINCT Size),
       COUNT(Size),
       COUNT(*)
FROM Warehouse.StockItems
UNION ALL
SELECT 'IsChillerStock',
       COUNT(DISTINCT IsChillerStock),
       COUNT(IsChillerStock),
       COUNT(*)
FROM Warehouse.StockItems
UNION ALL
SELECT 'SupplierID',
       COUNT(DISTINCT SupplierID),
       COUNT(SupplierID),
       COUNT(*)
FROM Warehouse.StockItems;



/*========================================================
  Section 3: Chiller versus Dry Stock
  Purpose: Split the catalogue between the two storage types
========================================================*/

SELECT CASE WHEN IsChillerStock = 1 THEN 'Chiller' ELSE 'Dry' END AS StockType,
       COUNT(*) AS Items,
       ROUND(AVG(CAST(UnitPrice AS float)), 2) AS AverageUnitPrice
FROM Warehouse.StockItems
GROUP BY CASE WHEN IsChillerStock = 1 THEN 'Chiller' ELSE 'Dry' END;



/*========================================================
  Section 4: Suppliers Used by Sales Demand
  Purpose: Show how the order lines split across suppliers
========================================================*/

SELECT s.SupplierName,
       COUNT(ol.OrderLineID) AS OrderLines,
       SUM(ol.Quantity) AS UnitsSold
FROM Sales.OrderLines AS ol
INNER JOIN Warehouse.StockItems AS si
    ON si.StockItemID = ol.StockItemID
INNER JOIN Purchasing.Suppliers AS s
    ON s.SupplierID = si.SupplierID
GROUP BY s.SupplierName
ORDER BY UnitsSold DESC;



/*========================================================
  Section 5: Suppliers Never Used
  Purpose: Find catalogue suppliers with no sales activity
========================================================*/

SELECT s.SupplierName
FROM Purchasing.Suppliers AS s
LEFT JOIN Warehouse.StockItems AS si
    ON si.SupplierID = s.SupplierID
LEFT JOIN Sales.OrderLines AS ol
    ON ol.StockItemID = si.StockItemID
GROUP BY s.SupplierName
HAVING COUNT(ol.OrderLineID) = 0
ORDER BY s.SupplierName;



/*========================================================
  Section 6: Customer Categories and Buying Groups
  Purpose: Check how the customer base is classified
========================================================*/

SELECT cc.CustomerCategoryName,
       COUNT(c.CustomerID) AS Customers
FROM Sales.CustomerCategories AS cc
LEFT JOIN Sales.Customers AS c
    ON c.CustomerCategoryID = cc.CustomerCategoryID
GROUP BY cc.CustomerCategoryName
ORDER BY Customers DESC;

SELECT bg.BuyingGroupName,
       COUNT(c.CustomerID) AS Customers
FROM Sales.BuyingGroups AS bg
LEFT JOIN Sales.Customers AS c
    ON c.BuyingGroupID = bg.BuyingGroupID
GROUP BY bg.BuyingGroupName
ORDER BY Customers DESC;



/*========================================================
  Section 7: Customer Countries and Territories
  Purpose: Confirm the geographic spread of the customer base
========================================================*/

SELECT ct.CountryName,
       COUNT(c.CustomerID) AS Customers
FROM Sales.Customers AS c
INNER JOIN Application.Cities AS cm
    ON cm.CityID = c.DeliveryCityID
INNER JOIN Application.StateProvinces AS sp
    ON sp.StateProvinceID = cm.StateProvinceID
INNER JOIN Application.Countries AS ct
    ON ct.CountryID = sp.CountryID
GROUP BY ct.CountryName
ORDER BY Customers DESC;

SELECT sp.SalesTerritory,
       COUNT(c.CustomerID) AS Customers
FROM Sales.Customers AS c
INNER JOIN Application.Cities AS cm
    ON cm.CityID = c.DeliveryCityID
INNER JOIN Application.StateProvinces AS sp
    ON sp.StateProvinceID = cm.StateProvinceID
GROUP BY sp.SalesTerritory
ORDER BY Customers DESC;



/*========================================================
  Section 8: Delivery Methods
  Purpose: Show which delivery methods are actually used
========================================================*/

SELECT dm.DeliveryMethodName,
       COUNT(i.InvoiceID) AS Invoices
FROM Application.DeliveryMethods AS dm
LEFT JOIN Sales.Invoices AS i
    ON i.DeliveryMethodID = dm.DeliveryMethodID
GROUP BY dm.DeliveryMethodName
ORDER BY Invoices DESC;



/*========================================================
  Section 9: Packages Used on Order Lines
  Purpose: See the packaging mix the warehouse handles
========================================================*/

SELECT p.PackageTypeName,
       COUNT(ol.OrderLineID) AS OrderLines,
       SUM(ol.Quantity) AS Units
FROM Warehouse.PackageTypes AS p
LEFT JOIN Sales.OrderLines AS ol
    ON ol.PackageTypeID = p.PackageTypeID
GROUP BY p.PackageTypeName
ORDER BY OrderLines DESC;



/*========================================================
  Section 10: Transaction Types
  Purpose: Describe the movements recorded in the stock ledger
========================================================*/

SELECT tt.TransactionTypeName,
       COUNT(st.StockItemTransactionID) AS Movements,
       MIN(st.TransactionOccurredWhen) AS FirstMovement,
       MAX(st.TransactionOccurredWhen) AS LastMovement
FROM Application.TransactionTypes AS tt
LEFT JOIN Warehouse.StockItemTransactions AS st
    ON st.TransactionTypeID = tt.TransactionTypeID
GROUP BY tt.TransactionTypeName
ORDER BY Movements DESC;



/*========================================================
  Section 11: Supplier Categories
  Purpose: Show what type of suppliers serve the catalogue
========================================================*/

SELECT sc.SupplierCategoryName,
       COUNT(s.SupplierID) AS Suppliers,
       COUNT(si.StockItemID) AS ItemsSupplied
FROM Purchasing.SupplierCategories AS sc
LEFT JOIN Purchasing.Suppliers AS s
    ON s.SupplierCategoryID = sc.SupplierCategoryID
LEFT JOIN Warehouse.StockItems AS si
    ON si.SupplierID = s.SupplierID
GROUP BY sc.SupplierCategoryName
ORDER BY ItemsSupplied DESC;



/*========================================================
  Section 12: Long Text Columns
  Purpose: Measure how often the free-text fields carry content
========================================================*/

SELECT 'Orders.Comments' AS ColumnName,
       COUNT(*) AS TotalRows,
       COUNT(Comments) AS RowsWithValue
FROM Sales.Orders
UNION ALL
SELECT 'Orders.DeliveryInstructions',
       COUNT(*),
       COUNT(DeliveryInstructions)
FROM Sales.Orders
UNION ALL
SELECT 'Orders.InternalComments',
       COUNT(*),
       COUNT(InternalComments)
FROM Sales.Orders
UNION ALL
SELECT 'StockItems.MarketingComments',
       COUNT(*),
       COUNT(MarketingComments)
FROM Warehouse.StockItems
UNION ALL
SELECT 'StockItems.InternalComments',
       COUNT(*),
       COUNT(InternalComments)
FROM Warehouse.StockItems
UNION ALL
SELECT 'StockItems.Tags',
       COUNT(*),
       COUNT(Tags)
FROM Warehouse.StockItems;
