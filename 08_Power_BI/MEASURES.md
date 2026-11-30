# Analytical measure definitions

Develop in `08_Power_BI/Supply Chain.pbip`. Present the imported `08_Power_BI/Supply Chain.pbix`. [Final validation and release checks](../07_Testing_and_Validation/FINAL_INTEGRATION.md).

Model Measures holds all 71 measures. Its 57 analytical measures use seven display folders: Sales & Revenue (1), Orders & Fulfillment (14), Delivery Performance (9), Purchasing & Suppliers (12), Inventory & Stock (9), Profitability & Pricing (7) and Financial Transactions (5). The 14 interface measures use the UI Measures folder in the same table. The new table has one hidden placeholder and no relationships.

Full-import evaluation on 28 November 2026. A successful query confirms execution. Independent reconciliations are recorded in README.md.

### Open Balance

```dax
SUMX (
    VALUES ( 'Fact CustomerLedger'[CustomerID] ),
    CALCULATE (
        SUMX (
            TOPN ( 1, 'Fact CustomerLedger',
                'Fact CustomerLedger'[TransactionDate], DESC,
                'Fact CustomerLedger'[CustomerTransactionID], DESC ),
            'Fact CustomerLedger'[OutstandingBalance] ) ) )
```

Full-context result: 113371.56999999999

### Settled %

```dax
DIVIDE (
    CALCULATE ( COUNTROWS ( 'Fact CustomerLedger' ), 'Fact CustomerLedger'[OutstandingBalance] = 0 ),
    COUNTROWS ( 'Fact CustomerLedger' ) ) * 100
```

Full-context result: 99.9135330993237

### Open Customers

```dax
CALCULATE ( DISTINCTCOUNT ( 'Fact CustomerLedger'[CustomerID] ), 'Fact CustomerLedger'[OutstandingBalance] <> 0 )
```

Full-context result: 39

### Ledger Transactions

```dax
COUNTROWS ( 'Fact CustomerLedger' )
```

Full-context result: 97147

### Open Transactions

```dax
CALCULATE ( COUNTROWS ( 'Fact CustomerLedger' ), 'Fact CustomerLedger'[OutstandingBalance] <> 0 )
```

Full-context result: 84

### On-Time %

```dax
VAR ObservableInvoices =
    CALCULATE(
        DISTINCTCOUNT('Fact InvoiceLine'[InvoiceID]),
        'Fact InvoiceLine'[DeliveryNotObservable] = 0
    )

VAR LateInvoices =
    CALCULATE(
        DISTINCTCOUNT('Fact InvoiceLine'[InvoiceID]),
        'Fact InvoiceLine'[IsLate] = 1,
        'Fact InvoiceLine'[DeliveryNotObservable] = 0
    )

RETURN
    DIVIDE(
        ObservableInvoices - LateInvoices,
        ObservableInvoices
    ) * 100
```

Full-context result: 93.65291227671598

### Billed Value

```dax
SUM ( 'Fact InvoiceLine'[BilledNet] )
```

Full-context result: 172261341.20000002

### Late Invoices

```dax
CALCULATE ( DISTINCTCOUNT ( 'Fact InvoiceLine'[InvoiceID] ), 'Fact InvoiceLine'[IsLate] = 1 )
```

Full-context result: 4470

### Observable Invoices

```dax
CALCULATE ( DISTINCTCOUNT ( 'Fact InvoiceLine'[InvoiceID] ), 'Fact InvoiceLine'[DeliveryNotObservable] = 0 )
```

Full-context result: 70426

### Late %

```dax
DIVIDE ( [Late Invoices], [Observable Invoices] ) * 100
```

Full-context result: 6.347087723284014

### On-Time % Ly

```dax
CALCULATE ( [On-Time %], SAMEPERIODLASTYEAR ( 'DimDate'[DateKey] ) )
```

Full-context result: 93.66709285600128

### Avg Late Days

```dax
CALCULATE ( AVERAGE ( 'Fact InvoiceLine'[LateDays] ), 'Fact InvoiceLine'[IsLate] = 1 )
```

Full-context result: 66.55678059536935

### Late Lines 30+

```dax
CALCULATE ( COUNTROWS ( 'Fact InvoiceLine' ), 'Fact InvoiceLine'[LateDays] > 30 )
```

Full-context result: 1475

### Late Value

```dax
CALCULATE ( SUM ( 'Fact InvoiceLine'[BilledNet] ), 'Fact InvoiceLine'[IsLate] = 1 )
```

Full-context result: 4200171.9

### Late Lines

```dax
CALCULATE ( COUNTROWS ( 'Fact InvoiceLine' ), 'Fact InvoiceLine'[IsLate] = 1 )
```

Full-context result: 4535

### Margin %

```dax
DIVIDE ( SUM ( 'Fact InvoiceLine'[LineProfit] ), SUM ( 'Fact InvoiceLine'[BilledNet] ) ) * 100
```

Full-context result: 49.766929888503626

### Line Profit

```dax
SUM ( 'Fact InvoiceLine'[LineProfit] )
```

Full-context result: 85729180.90000002

### Loss Profit

```dax
CALCULATE ( SUM ( 'Fact InvoiceLine'[LineProfit] ), 'Fact InvoiceLine'[LineProfit] < 0 )
```

Full-context result: -320493.55000000005

### Loss Lines

```dax
CALCULATE ( COUNTROWS ( 'Fact InvoiceLine' ), 'Fact InvoiceLine'[LineProfit] < 0 )
```

Full-context result: 4626

### Loss Billed

```dax
CALCULATE ( SUM ( 'Fact InvoiceLine'[BilledNet] ), 'Fact InvoiceLine'[LineProfit] < 0 )
```

Full-context result: 4962959.449999999

### Top 4 Loss Share

```dax
DIVIDE (
    CALCULATE ( [Loss Profit], TOPN ( 4, VALUES ( 'Fact InvoiceLine'[Description] ), [Loss Profit], ASC ) ),
    [Loss Profit] )
```

Full-context result: 0.8564914956946871

### Bridge value

```dax
SWITCH ( SELECTEDVALUE ( 'Bridge Steps'[Step] ),
    "Billed", [Billed Value],
    "Cost", - ( [Billed Value] - [Line Profit] ),
    "Profit", [Line Profit] )
```

Full-context result: None

### Stock Value

```dax
SUM ( 'Dim Item'[StockValueAtCost] )
```

Full-context result: 475279296.35

### Stock Units

```dax
SUM ( 'Dim Item'[QuantityOnHand] )
```

Full-context result: 30343296

### Years Of Demand

```dax
DIVIDE ( [Stock Units], [Monthly Demand] * 12 )
```

Full-context result: 11.134571680687504

### At/Below Reorder

```dax
CALCULATE ( COUNTROWS ( 'Dim Item' ), 'Dim Item'[AtOrBelowReorderLevel] = 1 )
```

Full-context result: 2

### Items In Depth

```dax
VAR _limit = SWITCH ( SELECTEDVALUE ( 'Cover Stages'[Stage] ),
    "All Items", 0, ">1 Year", 1, ">3 Years", 3, ">6 Years", 6 )
RETURN COUNTROWS ( FILTER ( VALUES ( 'Dim Item'[StockItemID] ), [Years of Demand] > _limit ) )
```

Full-context result: 227

### Unmet Value

```dax
SUM ( 'Fact OrderLine'[UnmetRevenueNet] )
```

Full-context result: 5372935.199999999

### Unmet Value LY

```dax
CALCULATE ( [Unmet Value], SAMEPERIODLASTYEAR ( 'DimDate'[DateKey] ) )
```

Full-context result: 3181105.4999999995

### Unmet YOY %

```dax
DIVIDE ( [Unmet Value] - [Unmet Value LY], [Unmet Value LY] )
```

Full-context result: 0.6890150923947665

### Unmet Value YTD

```dax
TOTALYTD ( [Unmet Value], 'DimDate'[DateKey] )
```

Full-context result: 1061701.6

### Fill %

```dax
DIVIDE ( SUM ( 'Fact OrderLine'[PickedQuantity] ), SUM ( 'Fact OrderLine'[Quantity] ) ) * 100
```

Full-context result: 96.13060128210967

### Fill % LY

```dax
CALCULATE ( [Fill %], SAMEPERIODLASTYEAR ( 'DimDate'[DateKey] ) )
```

Full-context result: 96.82191529795239

### Fill % 3M

```dax
CALCULATE ( [Fill %], DATESINPERIOD ( 'DimDate'[DateKey], MAX ( 'DimDate'[DateKey] ), -3, MONTH ) )
```

Full-context result: 93.99485273091221

### Unmet Units

```dax
SUM ( 'Fact OrderLine'[UnmetUnits] )
```

Full-context result: 360276

### Unmet Orders

```dax
CALCULATE ( DISTINCTCOUNT ( 'Fact OrderLine'[OrderID] ), 'Fact OrderLine'[IsUnmet] = 1 )
```

Full-context result: 3085

### Unmet Lines %

```dax
DIVIDE (
    CALCULATE ( COUNTROWS ( 'Fact OrderLine' ), 'Fact OrderLine'[IsUnmet] = 1 ),
    COUNTROWS ( 'Fact OrderLine' ) ) * 100
```

Full-context result: 1.3599121912433236

### Backorders

```dax
CALCULATE ( DISTINCTCOUNT ( 'Fact OrderLine'[BackorderOrderID] ), 'Fact OrderLine'[BackorderOrderID] <> BLANK () )
```

Full-context result: 7538

### Ordered Units

```dax
SUM ( 'Fact OrderLine'[Quantity] )
```

Full-context result: 9310904

### Picked Units

```dax
SUM ( 'Fact OrderLine'[PickedQuantity] )
```

Full-context result: 8950628

### Unmet Share %

```dax
DIVIDE ( [Unmet Units], [Ordered Units] )
```

Full-context result: 0.03869398717890336

### Monthly Demand

```dax
DIVIDE ( SUM ( 'Fact OrderLine'[Quantity] ), 41 )
```

Full-context result: 227095.21951219512

### Purchace To Demand

```dax
DIVIDE ( SUM ( 'Fact PurchaseLine'[OrderedUnits] ), SUM ( 'Fact OrderLine'[Quantity] ) )
```

Full-context result: 15.012355835695438

### Ordered Value

```dax
SUM ( 'Fact PurchaseLine'[OrderedValueNet] )
```

Full-context result: 946715166.5

### Recieved Value

```dax
[Ordered Value] - [Unreceived Value]
```

Full-context result: 944343271.9

### Buy To Sell

```dax
DIVIDE ( [Ordered Value], [Billed Value] )
```

Full-context result: 5.495807474300565

### Unreceived Value

```dax
SUM ( 'Fact PurchaseLine'[UnreceivedValueNet] )
```

Full-context result: 2371894.6

### Received %

```dax
DIVIDE ( SUM ( 'Fact PurchaseLine'[ReceivedUnits] ), SUM ( 'Fact PurchaseLine'[OrderedUnits] ) ) * 100
```

Full-context result: 99.74225096710796

### Top 2 Supplier Share

```dax
DIVIDE (
    CALCULATE ( [Ordered Value], TOPN ( 2, VALUES ( 'Dim Supplier'[SupplierName] ), [Ordered Value], DESC ) ),
    [Ordered Value] ) * 100
```

Full-context result: 99.98294502869359

### Share %

```dax
DIVIDE ( [Ordered Value], CALCULATE ( [Ordered Value], ALLSELECTED ( 'Dim Supplier' ) ) )
```

Full-context result: 1

### Avg Lead Days

```dax
CALCULATE ( AVERAGE ( 'Fact PurchaseLine'[ActualLeadDays] ), 'Fact PurchaseLine'[ReceiptNotObservable] = 0 )
```

Full-context result: 1.438741325675999

### Open PO Lines

```dax
CALCULATE ( COUNTROWS ( 'Fact PurchaseLine' ), 'Fact PurchaseLine'[IsOpenOrder] = 1 )
```

Full-context result: 9

### Item Share %

```dax
DIVIDE (
    [Ordered Value],
    CALCULATE ( [Ordered Value], ALLSELECTED ( 'Fact PurchaseLine'[StockItemName] ) ) )
```

Full-context result: 1

### PO Lines

```dax
COUNTROWS ( 'Fact PurchaseLine' )
```

Full-context result: 8367

### Outbound Units

```dax
- SUM ( 'Fact StockMovement'[Quantity] )
```

Full-context result: -130467680

### In Units

```dax
CALCULATE (
    SUM ( 'Fact StockMovement'[Quantity] ),
    'Fact StockMovement'[Quantity] > 0
)
```

Full-context result: 139418381

### Out Units

```dax
- CALCULATE (
    SUM ( 'Fact StockMovement'[Quantity] ),
    'Fact StockMovement'[Quantity] < 0
)
```

Full-context result: 8950701
