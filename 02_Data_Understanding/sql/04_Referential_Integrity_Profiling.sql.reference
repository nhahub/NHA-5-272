/*========================================================
  Project: Supply Chain Data Analytics
  Phase: Data Profiling
  Module: Referential Integrity Profiling
  Purpose: Prove that every stored reference points at a row
           that really exists, and find the business links
           that no foreign key protects.
  Method: LEFT JOIN the parent, then count the rows where
          the parent did not match. That count is the
          orphan count. Zero orphans means the link holds.
========================================================*/



/*========================================================
  Section 1: How many foreign keys does the model declare?
  Purpose: This is the safety net the database enforces
========================================================*/

SELECT
    COUNT(*) AS DeclaredForeignKeyCount
FROM sys.foreign_keys;



/*========================================================
  Section 2: Orphan check on the sales chain
  Purpose: Every line must belong to a real order, every
           invoice to a real order, every invoice line to a
           real invoice
========================================================*/

SELECT
    'OrderLines -> Orders' AS Relationship,
    COUNT(*) AS ChildRows,
    COUNT(*) - COUNT(o.OrderID) AS OrphanRows
FROM Sales.OrderLines AS ol
LEFT JOIN Sales.Orders AS o
    ON o.OrderID = ol.OrderID
UNION ALL
SELECT 'Invoices -> Orders', COUNT(*), COUNT(*) - COUNT(o.OrderID)
FROM Sales.Invoices AS i
LEFT JOIN Sales.Orders AS o
    ON o.OrderID = i.OrderID
UNION ALL
SELECT 'InvoiceLines -> Invoices', COUNT(*), COUNT(*) - COUNT(i.InvoiceID)
FROM Sales.InvoiceLines AS il
LEFT JOIN Sales.Invoices AS i
    ON i.InvoiceID = il.InvoiceID
UNION ALL
SELECT 'OrderLines -> StockItems', COUNT(*), COUNT(*) - COUNT(si.StockItemID)
FROM Sales.OrderLines AS ol
LEFT JOIN Warehouse.StockItems AS si
    ON si.StockItemID = ol.StockItemID
UNION ALL
SELECT 'Orders -> Customers', COUNT(*), COUNT(*) - COUNT(c.CustomerID)
FROM Sales.Orders AS o
LEFT JOIN Sales.Customers AS c
    ON c.CustomerID = o.CustomerID;



/*========================================================
  Section 3: Orphan check on the purchasing chain
  Purpose: Replenishment must reference a real supplier and
           a real item
========================================================*/

SELECT
    'PurchaseOrderLines -> PurchaseOrders' AS Relationship,
    COUNT(*) AS ChildRows,
    COUNT(*) - COUNT(po.PurchaseOrderID) AS OrphanRows
FROM Purchasing.PurchaseOrderLines AS pol
LEFT JOIN Purchasing.PurchaseOrders AS po
    ON po.PurchaseOrderID = pol.PurchaseOrderID
UNION ALL
SELECT 'PurchaseOrders -> Suppliers', COUNT(*), COUNT(*) - COUNT(s.SupplierID)
FROM Purchasing.PurchaseOrders AS po
LEFT JOIN Purchasing.Suppliers AS s
    ON s.SupplierID = po.SupplierID
UNION ALL
SELECT 'PurchaseOrderLines -> StockItems', COUNT(*), COUNT(*) - COUNT(si.StockItemID)
FROM Purchasing.PurchaseOrderLines AS pol
LEFT JOIN Warehouse.StockItems AS si
    ON si.StockItemID = pol.StockItemID
UNION ALL
SELECT 'StockItems -> Suppliers', COUNT(*), COUNT(*) - COUNT(s.SupplierID)
FROM Warehouse.StockItems AS si
LEFT JOIN Purchasing.Suppliers AS s
    ON s.SupplierID = si.SupplierID;



/*========================================================
  Section 4: Orphan check on the stock side
  Purpose: A movement without an item, or an item without a
           stock holding row, breaks every inventory KPI
========================================================*/

SELECT
    'StockItemTransactions -> StockItems' AS Relationship,
    COUNT(*) AS ChildRows,
    COUNT(*) - COUNT(si.StockItemID) AS OrphanRows
FROM Warehouse.StockItemTransactions AS t
LEFT JOIN Warehouse.StockItems AS si
    ON si.StockItemID = t.StockItemID
UNION ALL
SELECT 'StockItems -> StockItemHoldings', COUNT(*), COUNT(*) - COUNT(h.StockItemID)
FROM Warehouse.StockItems AS si
LEFT JOIN Warehouse.StockItemHoldings AS h
    ON h.StockItemID = si.StockItemID
UNION ALL
SELECT 'StockItems -> StockItemStockGroups', COUNT(*), COUNT(*) - COUNT(bridge.StockItemID)
FROM Warehouse.StockItems AS si
LEFT JOIN Warehouse.StockItemStockGroups AS bridge
    ON bridge.StockItemID = si.StockItemID
UNION ALL
SELECT 'StockItemTransactions -> TransactionTypes', COUNT(*), COUNT(*) - COUNT(tt.TransactionTypeId)
FROM Warehouse.StockItemTransactions AS t
LEFT JOIN Application.TransactionTypes AS tt
    ON tt.TransactionTypeId = t.TransactionTypeID;



/*========================================================
  Section 5: Orders that never produced an invoice
  Purpose: This is not a broken key, it is unfulfilled
           demand. It changes the fill rate denominator.
========================================================*/

SELECT
    COUNT(*) AS TotalOrders,
    SUM(CASE WHEN i.InvoiceID IS NULL THEN 1 ELSE 0 END) AS OrdersWithoutInvoice,
    ROUND(SUM(CASE WHEN i.InvoiceID IS NULL THEN 1 ELSE 0 END) * 100.0 / COUNT(*), 2) AS Pct
FROM Sales.Orders AS o
LEFT JOIN Sales.Invoices AS i
    ON i.OrderID = o.OrderID;



/*========================================================
  Section 6: Purchase order lines that were never received
  Purpose: Ordered supply that has no receipt date and no
           received outers is still open
========================================================*/

SELECT
    COUNT(*) AS TotalPurchaseOrderLines,
    SUM(CASE WHEN LastReceiptDate IS NULL THEN 1 ELSE 0 END) AS NeverReceived,
    SUM(CASE WHEN ReceivedOuters = 0 THEN 1 ELSE 0 END) AS ZeroOutersReceived,
    SUM(CASE WHEN ReceivedOuters < OrderedOuters THEN 1 ELSE 0 END) AS PartiallyReceived
FROM Purchasing.PurchaseOrderLines;



/*========================================================
  Section 7: Cross check against the stock movements
  Purpose: Every purchase order line that was received should
           have produced a Stock Receipt movement (type 11)
========================================================*/

SELECT
    COUNT(*) AS PurchaseOrderLines,
    SUM(CASE WHEN m.StockItemTransactionID IS NULL THEN 1 ELSE 0 END) AS LinesWithoutReceiptMovement
FROM Purchasing.PurchaseOrderLines AS pol
LEFT JOIN Warehouse.StockItemTransactions AS m
    ON m.PurchaseOrderID = pol.PurchaseOrderID
    AND m.StockItemID = pol.StockItemID
    AND m.TransactionTypeID = 11
    AND m.Quantity > 0;



/*========================================================
  Section 8: Every invoice line should have relieved stock
  Purpose: Billing without a stock issue means inventory is
           not being reduced when goods leave the warehouse
========================================================*/

SELECT
    COUNT(*) AS InvoiceLines,
    SUM(CASE WHEN m.StockItemTransactionID IS NULL THEN 1 ELSE 0 END) AS LinesWithoutStockIssue
FROM Sales.InvoiceLines AS il
LEFT JOIN Warehouse.StockItemTransactions AS m
    ON m.InvoiceID = il.InvoiceID
    AND m.StockItemID = il.StockItemID
    AND m.TransactionTypeID = 10;



/*========================================================
  Section 9: Identifier columns with no foreign key
  Purpose: These references are only protected by the way the
           application behaves, so a query has to keep
           checking them
========================================================*/

SELECT
    OBJECT_SCHEMA_NAME(c.object_id) AS SchemaName,
    OBJECT_NAME(c.object_id) AS TableName,
    c.name AS ColumnName
FROM sys.columns AS c
INNER JOIN sys.tables AS t
    ON t.object_id = c.object_id
WHERE (c.name LIKE '%ID' OR c.name LIKE '%Code' OR c.name LIKE '%Number')
  AND OBJECT_SCHEMA_NAME(c.object_id) IN ('Sales','Purchasing','Warehouse','Application')
  AND OBJECT_NAME(c.object_id) NOT LIKE '%_Archive'
  AND NOT EXISTS (
        SELECT 1
        FROM sys.foreign_key_columns AS fkc
        WHERE fkc.parent_object_id = c.object_id
          AND fkc.parent_column_id = c.column_id
      )
ORDER BY SchemaName, TableName, ColumnName;
