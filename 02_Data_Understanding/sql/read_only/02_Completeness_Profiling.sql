/*========================================================
  Project: Supply Chain Data Analytics
  Phase: Data Profiling
  Module: Completeness Profiling
  Purpose: Find out how much of each important column is
           actually filled, and separate a NULL that is
           normal from a NULL that hides a problem.
  Note:  COUNT(*) - COUNT(Column) counts the NULL rows.
         COUNT(Column) ignores NULL by definition.
========================================================*/



/*========================================================
  Section 1: Sales Orders header completeness
  Purpose: These columns drive order dates and customer links
========================================================*/

SELECT
    'OrderDate' AS ColumnName,
    COUNT(*) AS TotalRows,
    COUNT(*) - COUNT(OrderDate) AS NullRows,
    ROUND((COUNT(*) - COUNT(OrderDate)) * 100.0 / COUNT(*), 2) AS NullPct
FROM Sales.Orders
UNION ALL
SELECT 'ExpectedDeliveryDate',
    COUNT(*),
    COUNT(*) - COUNT(ExpectedDeliveryDate),
    ROUND((COUNT(*) - COUNT(ExpectedDeliveryDate)) * 100.0 / COUNT(*), 2)
FROM Sales.Orders
UNION ALL
SELECT 'CustomerPurchaseOrderNumber',
    COUNT(*),
    COUNT(*) - COUNT(CustomerPurchaseOrderNumber),
    ROUND((COUNT(*) - COUNT(CustomerPurchaseOrderNumber)) * 100.0 / COUNT(*), 2)
FROM Sales.Orders
UNION ALL
SELECT 'PickingCompletedWhen',
    COUNT(*),
    COUNT(*) - COUNT(PickingCompletedWhen),
    ROUND((COUNT(*) - COUNT(PickingCompletedWhen)) * 100.0 / COUNT(*), 2)
FROM Sales.Orders
UNION ALL
SELECT 'Comments',
    COUNT(*),
    COUNT(*) - COUNT(Comments),
    ROUND((COUNT(*) - COUNT(Comments)) * 100.0 / COUNT(*), 2)
FROM Sales.Orders
UNION ALL
SELECT 'DeliveryInstructions',
    COUNT(*),
    COUNT(*) - COUNT(DeliveryInstructions),
    ROUND((COUNT(*) - COUNT(DeliveryInstructions)) * 100.0 / COUNT(*), 2)
FROM Sales.Orders;



/*========================================================
  Section 2: Sales Order lines completeness
  Purpose: These columns drive quantity and fill rate
========================================================*/

SELECT
    'Quantity' AS ColumnName,
    COUNT(*) AS TotalRows,
    COUNT(*) - COUNT(Quantity) AS NullRows,
    ROUND((COUNT(*) - COUNT(Quantity)) * 100.0 / COUNT(*), 2) AS NullPct
FROM Sales.OrderLines
UNION ALL
SELECT 'PickedQuantity',
    COUNT(*),
    COUNT(*) - COUNT(PickedQuantity),
    ROUND((COUNT(*) - COUNT(PickedQuantity)) * 100.0 / COUNT(*), 2)
FROM Sales.OrderLines
UNION ALL
SELECT 'PickingCompletedWhen',
    COUNT(*),
    COUNT(*) - COUNT(PickingCompletedWhen),
    ROUND((COUNT(*) - COUNT(PickingCompletedWhen)) * 100.0 / COUNT(*), 2)
FROM Sales.OrderLines
UNION ALL
SELECT 'UnitPrice',
    COUNT(*),
    COUNT(*) - COUNT(UnitPrice),
    ROUND((COUNT(*) - COUNT(UnitPrice)) * 100.0 / COUNT(*), 2)
FROM Sales.OrderLines
UNION ALL
SELECT 'StockItemID',
    COUNT(*),
    COUNT(*) - COUNT(StockItemID),
    ROUND((COUNT(*) - COUNT(StockItemID)) * 100.0 / COUNT(*), 2)
FROM Sales.OrderLines;



/*========================================================
  Section 3: Purchase order lines completeness
  Purpose: LastReceiptDate is the supplier delivery evidence
========================================================*/

SELECT
    'OrderedOuters' AS ColumnName,
    COUNT(*) AS TotalRows,
    COUNT(*) - COUNT(OrderedOuters) AS NullRows,
    ROUND((COUNT(*) - COUNT(OrderedOuters)) * 100.0 / COUNT(*), 2) AS NullPct
FROM Purchasing.PurchaseOrderLines
UNION ALL
SELECT 'ReceivedOuters',
    COUNT(*),
    COUNT(*) - COUNT(ReceivedOuters),
    ROUND((COUNT(*) - COUNT(ReceivedOuters)) * 100.0 / COUNT(*), 2)
FROM Purchasing.PurchaseOrderLines
UNION ALL
SELECT 'LastReceiptDate',
    COUNT(*),
    COUNT(*) - COUNT(LastReceiptDate),
    ROUND((COUNT(*) - COUNT(LastReceiptDate)) * 100.0 / COUNT(*), 2)
FROM Purchasing.PurchaseOrderLines
UNION ALL
SELECT 'ExpectedUnitPricePerOuter',
    COUNT(*),
    COUNT(*) - COUNT(ExpectedUnitPricePerOuter),
    ROUND((COUNT(*) - COUNT(ExpectedUnitPricePerOuter)) * 100.0 / COUNT(*), 2)
FROM Purchasing.PurchaseOrderLines;



/*========================================================
  Section 4: Stock item master and holdings completeness
  Purpose: Replenishment parameters must exist for every item
========================================================*/

SELECT
    'StockItems.LeadTimeDays' AS ColumnName,
    COUNT(*) AS TotalRows,
    COUNT(*) - COUNT(LeadTimeDays) AS NullRows,
    ROUND((COUNT(*) - COUNT(LeadTimeDays)) * 100.0 / COUNT(*), 2) AS NullPct
FROM Warehouse.StockItems
UNION ALL
SELECT 'StockItems.Barcode',
    COUNT(*),
    COUNT(*) - COUNT(Barcode),
    ROUND((COUNT(*) - COUNT(Barcode)) * 100.0 / COUNT(*), 2)
FROM Warehouse.StockItems
UNION ALL
SELECT 'StockItems.Brand',
    COUNT(*),
    COUNT(*) - COUNT(Brand),
    ROUND((COUNT(*) - COUNT(Brand)) * 100.0 / COUNT(*), 2)
FROM Warehouse.StockItems
UNION ALL
SELECT 'StockItemHoldings.QuantityOnHand',
    COUNT(*),
    COUNT(*) - COUNT(QuantityOnHand),
    ROUND((COUNT(*) - COUNT(QuantityOnHand)) * 100.0 / COUNT(*), 2)
FROM Warehouse.StockItemHoldings
UNION ALL
SELECT 'StockItemHoldings.ReorderLevel',
    COUNT(*),
    COUNT(*) - COUNT(ReorderLevel),
    ROUND((COUNT(*) - COUNT(ReorderLevel)) * 100.0 / COUNT(*), 2)
FROM Warehouse.StockItemHoldings
UNION ALL
SELECT 'StockItemHoldings.TargetStockLevel',
    COUNT(*),
    COUNT(*) - COUNT(TargetStockLevel),
    ROUND((COUNT(*) - COUNT(TargetStockLevel)) * 100.0 / COUNT(*), 2)
FROM Warehouse.StockItemHoldings
UNION ALL
SELECT 'StockItemHoldings.LastCostPrice',
    COUNT(*),
    COUNT(*) - COUNT(LastCostPrice),
    ROUND((COUNT(*) - COUNT(LastCostPrice)) * 100.0 / COUNT(*), 2)
FROM Warehouse.StockItemHoldings;



/*========================================================
  Section 5: NULLs that are normal, not a data problem
  Purpose: StockItemTransactions carries either a customer
           (for an issue) or a supplier (for a receipt).
           A NULL here is expected and must not be cleaned.
========================================================*/

SELECT
    tt.TransactionTypeName,
    COUNT(*) AS MovementRows,
    COUNT(*) - COUNT(t.CustomerID) AS NullCustomerID,
    COUNT(*) - COUNT(t.SupplierID) AS NullSupplierID,
    COUNT(*) - COUNT(t.InvoiceID) AS NullInvoiceID,
    COUNT(*) - COUNT(t.PurchaseOrderID) AS NullPurchaseOrderID
FROM Warehouse.StockItemTransactions AS t
INNER JOIN Application.TransactionTypes AS tt
    ON tt.TransactionTypeId = t.TransactionTypeID
GROUP BY tt.TransactionTypeName;



/*========================================================
  Section 6: Blank text that is stored instead of NULL
  Purpose: A string of spaces is not NULL, so a plain NULL
           count would miss it. Both must be counted.
========================================================*/

SELECT
    'Customers.DeliveryRun' AS ColumnName,
    COUNT(*) AS TotalRows,
    COUNT(*) - COUNT(DeliveryRun) AS NullRows,
    SUM(CASE WHEN DeliveryRun IS NOT NULL
              AND LTRIM(RTRIM(DeliveryRun)) = '' THEN 1 ELSE 0 END) AS BlankRows
FROM Sales.Customers
UNION ALL
SELECT 'Customers.RunPosition',
    COUNT(*),
    COUNT(*) - COUNT(RunPosition),
    SUM(CASE WHEN RunPosition IS NOT NULL
              AND LTRIM(RTRIM(RunPosition)) = '' THEN 1 ELSE 0 END)
FROM Sales.Customers
UNION ALL
SELECT 'Suppliers.DeliveryAddressLine1',
    COUNT(*),
    COUNT(*) - COUNT(DeliveryAddressLine1),
    SUM(CASE WHEN DeliveryAddressLine1 IS NOT NULL
              AND LTRIM(RTRIM(DeliveryAddressLine1)) = '' THEN 1 ELSE 0 END)
FROM Purchasing.Suppliers
UNION ALL
SELECT 'Invoices.ConfirmedReceivedBy',
    COUNT(*),
    COUNT(*) - COUNT(ConfirmedReceivedBy),
    SUM(CASE WHEN ConfirmedReceivedBy IS NOT NULL
              AND LTRIM(RTRIM(ConfirmedReceivedBy)) = '' THEN 1 ELSE 0 END)
FROM Sales.Invoices;



/*========================================================
  Section 7: Columns that never carry any value
  Purpose: These are free text fields nobody fills in.
           They should be dropped from the analytical model.
========================================================*/

SELECT
    'Orders.Comments' AS ColumnName,
    COUNT(*) AS TotalRows,
    COUNT(Comments) AS RowsWithValue
FROM Sales.Orders
UNION ALL
SELECT 'Orders.InternalComments', COUNT(*), COUNT(InternalComments) FROM Sales.Orders
UNION ALL
SELECT 'Orders.DeliveryInstructions', COUNT(*), COUNT(DeliveryInstructions) FROM Sales.Orders
UNION ALL
SELECT 'Invoices.Comments', COUNT(*), COUNT(Comments) FROM Sales.Invoices
UNION ALL
SELECT 'Invoices.InternalComments', COUNT(*), COUNT(InternalComments) FROM Sales.Invoices
UNION ALL
SELECT 'Invoices.CreditNoteReason', COUNT(*), COUNT(CreditNoteReason) FROM Sales.Invoices
UNION ALL
SELECT 'PurchaseOrders.Comments', COUNT(*), COUNT(Comments) FROM Purchasing.PurchaseOrders
UNION ALL
SELECT 'StockItems.MarketingComments', COUNT(*), COUNT(MarketingComments) FROM Warehouse.StockItems
UNION ALL
SELECT 'StockItems.InternalComments', COUNT(*), COUNT(InternalComments) FROM Warehouse.StockItems;



/*========================================================
  Section 8: Tables with too few rows to analyse
  Purpose: A KPI cannot be built on two rows.
========================================================*/

SELECT
    'Sales.SpecialDeals' AS TableName, COUNT(*) AS TotalRows
FROM Sales.SpecialDeals
UNION ALL
SELECT 'Warehouse.ColdRoomTemperatures', COUNT(*) FROM Warehouse.ColdRoomTemperatures
UNION ALL
SELECT 'Warehouse.StockItemStockGroups', COUNT(*) FROM Warehouse.StockItemStockGroups
UNION ALL
SELECT 'Purchasing.PurchaseOrderLines', COUNT(*) FROM Purchasing.PurchaseOrderLines
UNION ALL
SELECT 'Sales.OrderLines', COUNT(*) FROM Sales.OrderLines
UNION ALL
SELECT 'Sales.InvoiceLines', COUNT(*) FROM Sales.InvoiceLines
UNION ALL
SELECT 'Warehouse.StockItemTransactions', COUNT(*) FROM Warehouse.StockItemTransactions
ORDER BY TotalRows;
