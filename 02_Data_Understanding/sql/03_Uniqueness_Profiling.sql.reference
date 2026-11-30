/*========================================================
  Project: Supply Chain Data Analytics
  Phase: Data Profiling
  Module: Uniqueness Profiling
  Purpose: Prove that each row is what it claims to be,
           that nothing is stored twice, and that repeated
           lines inside one document are normal detail and
           not duplication.
  Note:  TotalRows = DistinctKeys means the key is unique.
========================================================*/



/*========================================================
  Section 1: Primary key uniqueness on the main tables
  Purpose: The declared key must actually be unique
========================================================*/

SELECT
    'Sales.Orders' AS TableName,
    COUNT(*) AS TotalRows,
    COUNT(DISTINCT OrderID) AS DistinctKeys,
    COUNT(*) - COUNT(DISTINCT OrderID) AS DuplicateKeys
FROM Sales.Orders
UNION ALL
SELECT 'Sales.OrderLines', COUNT(*), COUNT(DISTINCT OrderLineID),
    COUNT(*) - COUNT(DISTINCT OrderLineID)
FROM Sales.OrderLines
UNION ALL
SELECT 'Sales.Invoices', COUNT(*), COUNT(DISTINCT InvoiceID),
    COUNT(*) - COUNT(DISTINCT InvoiceID)
FROM Sales.Invoices
UNION ALL
SELECT 'Sales.InvoiceLines', COUNT(*), COUNT(DISTINCT InvoiceLineID),
    COUNT(*) - COUNT(DISTINCT InvoiceLineID)
FROM Sales.InvoiceLines
UNION ALL
SELECT 'Purchasing.PurchaseOrders', COUNT(*), COUNT(DISTINCT PurchaseOrderID),
    COUNT(*) - COUNT(DISTINCT PurchaseOrderID)
FROM Purchasing.PurchaseOrders
UNION ALL
SELECT 'Purchasing.PurchaseOrderLines', COUNT(*), COUNT(DISTINCT PurchaseOrderLineID),
    COUNT(*) - COUNT(DISTINCT PurchaseOrderLineID)
FROM Purchasing.PurchaseOrderLines
UNION ALL
SELECT 'Warehouse.StockItemTransactions', COUNT(*), COUNT(DISTINCT StockItemTransactionID),
    COUNT(*) - COUNT(DISTINCT StockItemTransactionID)
FROM Warehouse.StockItemTransactions
UNION ALL
SELECT 'Warehouse.StockItemHoldings', COUNT(*), COUNT(DISTINCT StockItemID),
    COUNT(*) - COUNT(DISTINCT StockItemID)
FROM Warehouse.StockItemHoldings
UNION ALL
SELECT 'Warehouse.StockItems', COUNT(*), COUNT(DISTINCT StockItemID),
    COUNT(*) - COUNT(DISTINCT StockItemID)
FROM Warehouse.StockItems;



/*========================================================
  Section 2: Is one invoice issued per order?
  Purpose: Invoices carry OrderID, so a repeated OrderID
           here would mean a double billed order
========================================================*/

SELECT
    COUNT(*) AS InvoiceRows,
    COUNT(DISTINCT OrderID) AS DistinctOrdersBilled,
    COUNT(*) - COUNT(DISTINCT OrderID) AS OrdersBilledTwice
FROM Sales.Invoices;



/*========================================================
  Section 3: The same item repeated inside one sales order
  Purpose: If this happens, fill rate must be aggregated
           per item before it is compared to anything
========================================================*/

SELECT COUNT(*) AS ItemRepeatedInOneOrder
FROM (
    SELECT OrderID, StockItemID
    FROM Sales.OrderLines
    GROUP BY OrderID, StockItemID
    HAVING COUNT(*) > 1
) AS Repeats;

SELECT TOP (20)
    OrderID,
    StockItemID,
    COUNT(*) AS LinesForThisItem,
    SUM(Quantity) AS TotalQuantity
FROM Sales.OrderLines
GROUP BY OrderID, StockItemID
HAVING COUNT(*) > 1
ORDER BY LinesForThisItem DESC;



/*========================================================
  Section 4: The same item repeated inside one purchase order
  Purpose: Same question on the inbound side
========================================================*/

SELECT COUNT(*) AS ItemRepeatedInOnePurchaseOrder
FROM (
    SELECT PurchaseOrderID, StockItemID
    FROM Purchasing.PurchaseOrderLines
    GROUP BY PurchaseOrderID, StockItemID
    HAVING COUNT(*) > 1
) AS Repeats;

SELECT TOP (20)
    PurchaseOrderID,
    StockItemID,
    COUNT(*) AS LinesForThisItem
FROM Purchasing.PurchaseOrderLines
GROUP BY PurchaseOrderID, StockItemID
HAVING COUNT(*) > 1
ORDER BY LinesForThisItem DESC;



/*========================================================
  Section 5: Fully duplicated order lines
  Purpose: Two lines with the same item, quantity and price
           inside one order would be a real duplicate
========================================================*/

SELECT COUNT(*) AS FullyDuplicatedLineGroups
FROM (
    SELECT OrderID, StockItemID, Quantity, UnitPrice
    FROM Sales.OrderLines
    GROUP BY OrderID, StockItemID, Quantity, UnitPrice
    HAVING COUNT(*) > 1
) AS Duplicates;

SELECT TOP (20)
    OrderID,
    StockItemID,
    Quantity,
    UnitPrice,
    COUNT(*) AS TimesRepeated
FROM Sales.OrderLines
GROUP BY OrderID, StockItemID, Quantity, UnitPrice
HAVING COUNT(*) > 1
ORDER BY TimesRepeated DESC;



/*========================================================
  Section 6: Customer purchase order number reuse
  Purpose: The same reference from the same customer on more
           than one order makes document matching ambiguous
========================================================*/

SELECT COUNT(*) AS ReusedCustomerReferences
FROM (
    SELECT CustomerID, CustomerPurchaseOrderNumber
    FROM Sales.Orders
    GROUP BY CustomerID, CustomerPurchaseOrderNumber
    HAVING COUNT(*) > 1
) AS Reused;

SELECT TOP (20)
    CustomerID,
    CustomerPurchaseOrderNumber,
    COUNT(*) AS OrdersWithSameReference
FROM Sales.Orders
GROUP BY CustomerID, CustomerPurchaseOrderNumber
HAVING COUNT(*) > 1
ORDER BY OrdersWithSameReference DESC;



/*========================================================
  Section 7: How many orders share one customer reference
  in total
  Purpose: Turn Section 6 into one headline percentage
========================================================*/

SELECT
    COUNT(*) AS TotalOrders,
    SUM(CASE WHEN OrdersWithSameReference > 1 THEN 1 ELSE 0 END) AS OrdersSharingReference,
    ROUND(SUM(CASE WHEN OrdersWithSameReference > 1 THEN 1 ELSE 0 END) * 100.0 / COUNT(*), 2) AS SharingPct
FROM (
    SELECT
        OrderID,
        COUNT(*) OVER (PARTITION BY CustomerID, CustomerPurchaseOrderNumber) AS OrdersWithSameReference
    FROM Sales.Orders
) AS d;



/*========================================================
  Section 8: Natural repetition, lines per document
  Purpose: Multiple lines per order is the intended grain,
           so it must not be treated as duplication
========================================================*/

SELECT
    'Sales order lines per order' AS DocumentType,
    COUNT(*) AS Documents,
    MIN(Lines) AS MinLines,
    MAX(Lines) AS MaxLines,
    ROUND(AVG(Lines * 1.0), 2) AS AvgLines
FROM (
    SELECT OrderID, COUNT(*) AS Lines
    FROM Sales.OrderLines
    GROUP BY OrderID
) AS d
UNION ALL
SELECT 'Purchase order lines per purchase order', COUNT(*), MIN(Lines), MAX(Lines),
    ROUND(AVG(Lines * 1.0), 2)
FROM (
    SELECT PurchaseOrderID, COUNT(*) AS Lines
    FROM Purchasing.PurchaseOrderLines
    GROUP BY PurchaseOrderID
) AS d;



/*========================================================
  Section 9: Candidate natural keys in the item master
  Purpose: Can an item be identified by something other
           than StockItemID, such as its barcode or name?
========================================================*/

SELECT
    COUNT(*) AS TotalItems,
    COUNT(Barcode) AS ItemsWithBarcode,
    COUNT(DISTINCT Barcode) AS DistinctBarcodes,
    COUNT(DISTINCT StockItemName) AS DistinctItemNames,
    COUNT(DISTINCT SupplierID) AS DistinctSuppliers,
    COUNT(DISTINCT Brand) AS DistinctBrands
FROM Warehouse.StockItems;
