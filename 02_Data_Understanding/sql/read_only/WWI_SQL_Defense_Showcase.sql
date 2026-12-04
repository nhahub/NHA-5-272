
-- Q1 | Profit leakage: find the smallest set of items covering 80% of gross loss
-- Grain: one row per item with at least one negative-profit invoice line.
-- gross_loss is the positive magnitude of losses on those lines. all_line_profit
-- also includes the item's profitable lines. Review prices and costs at line level.
WITH item_profit AS (
    SELECT
        f.StockItemID,
        COUNT_BIG(CASE WHEN f.LineProfit < 0 THEN 1 END) AS loss_lines,
        SUM(CASE WHEN f.LineProfit < 0 THEN -f.LineProfit ELSE 0 END) AS gross_loss,
        SUM(f.LineProfit) AS all_line_profit
    FROM [SupplyChainWarehouse].[gold].[vw_InvoiceLine] AS f
    GROUP BY f.StockItemID
    HAVING COUNT_BIG(CASE WHEN f.LineProfit < 0 THEN 1 END) > 0
),
loss_curve AS (
    SELECT
        p.*,
        ROW_NUMBER() OVER (ORDER BY p.gross_loss DESC, p.StockItemID) AS loss_rank,
        SUM(p.gross_loss) OVER () AS total_gross_loss,
        SUM(p.gross_loss) OVER (
            ORDER BY p.gross_loss DESC, p.StockItemID
            ROWS BETWEEN UNBOUNDED PRECEDING AND CURRENT ROW
        ) AS cumulative_loss,
        SUM(p.gross_loss) OVER (
            ORDER BY p.gross_loss DESC, p.StockItemID
            ROWS BETWEEN UNBOUNDED PRECEDING AND 1 PRECEDING
        ) AS loss_before_item
    FROM item_profit AS p
)
SELECT
    c.loss_rank, c.StockItemID, i.StockItemName,
    c.loss_lines, c.gross_loss, c.all_line_profit,
    CAST(100.0 * c.cumulative_loss / NULLIF(c.total_gross_loss, 0)
         AS decimal(7,2)) AS cumulative_loss_pct,
    CASE WHEN COALESCE(c.loss_before_item, 0) < 0.80 * CAST(c.total_gross_loss AS decimal(28,2))
         THEN 'First 80% set' ELSE 'Remaining items' END AS review_set
FROM loss_curve AS c
LEFT JOIN [SupplyChainWarehouse].[gold].[vw_ItemMaster] AS i
    ON i.StockItemID = c.StockItemID
ORDER BY c.loss_rank;
-- END Q1


-- Q2 | Service triage: rank picking gaps by physical units and by net order value
-- Grain: one row per item. Calculate fill over ALL its order lines before
-- retaining items with a gap. The two ranks expose different review priorities.
-- UnmetRevenueNet values unpicked units at the order price. A lost sale has
-- not been observed. A tied priority is ordered by StockItemID for a stable list.
;WITH item_service AS (
    SELECT
        f.StockItemID,
        SUM(CONVERT(bigint, f.Quantity))       AS ordered_units,
        SUM(CONVERT(bigint, f.PickedQuantity)) AS picked_units,
        SUM(CONVERT(bigint, f.UnmetUnits))     AS unpicked_units,
        SUM(f.UnmetRevenueNet)                 AS unpicked_net_value
    FROM [SupplyChainWarehouse].[gold].[vw_OrderLine] AS f
    GROUP BY f.StockItemID
    HAVING SUM(CONVERT(bigint, f.UnmetUnits)) > 0
),
priorities AS (
    SELECT
        s.*,
        ROW_NUMBER() OVER (ORDER BY s.unpicked_units DESC, s.StockItemID) AS units_rank,
        ROW_NUMBER() OVER (ORDER BY s.unpicked_net_value DESC, s.StockItemID) AS value_rank
    FROM item_service AS s
)
SELECT
    p.units_rank, p.value_rank, p.StockItemID, i.StockItemName,
    p.unpicked_units, p.unpicked_net_value,
    CAST(100.0 * p.picked_units / NULLIF(p.ordered_units, 0)
         AS decimal(7,2)) AS item_fill_pct
FROM priorities AS p
LEFT JOIN [SupplyChainWarehouse].[gold].[vw_ItemMaster] AS i
    ON i.StockItemID = p.StockItemID
WHERE p.units_rank <= 5 OR p.value_rank <= 5
ORDER BY p.units_rank, p.StockItemID;
-- END Q2


-- Q3 | Procurement: compare supplier dependence with outstanding receipt value
-- Grain: one row per supplier represented on purchase lines. OrderedValueNet
-- uses ordered outer packs times expected price per outer. Outstanding value
-- measures the expected value of the receipt gap. Neither measure is cash paid.
-- The second row computes the top-two share from the original monetary amounts.
;WITH supplier_orders AS (
    SELECT
        p.SupplierID, p.SupplierName,
        SUM(p.OrderedValueNet)    AS expected_order_value,
        SUM(p.UnreceivedValueNet) AS unreceived_value,
        COUNT_BIG(CASE WHEN p.UnreceivedUnits > 0 THEN 1 END) AS lines_with_unit_gap
    FROM [SupplyChainWarehouse].[gold].[vw_PurchaseLine] AS p
    GROUP BY p.SupplierID, p.SupplierName
),
concentration AS (
    SELECT
        s.*,
        SUM(s.expected_order_value) OVER () AS all_supplier_value,
        SUM(s.expected_order_value) OVER (
            ORDER BY s.expected_order_value DESC, s.SupplierID
            ROWS BETWEEN UNBOUNDED PRECEDING AND CURRENT ROW
        ) AS cumulative_value
    FROM supplier_orders AS s
)
SELECT
    c.SupplierID, c.SupplierName, c.expected_order_value,
    CAST(100.0 * c.expected_order_value / NULLIF(c.all_supplier_value, 0)
         AS decimal(7,2)) AS supplier_share_pct,
    CAST(100.0 * c.cumulative_value / NULLIF(c.all_supplier_value, 0)
         AS decimal(7,2)) AS cumulative_share_pct,
    c.unreceived_value, c.lines_with_unit_gap
FROM concentration AS c
ORDER BY c.expected_order_value DESC, c.SupplierID;
-- END Q3


-- Q4 | Commercial performance: same-month billing growth and weighted margins
-- Grain: one row per observed invoice month. Compare with the same calendar
-- month one year earlier. A three-month margin is total profit / total billing
-- and is shown only for three contiguous months. A missing comparison is NULL.
-- The retained data ends in May 2016; full-year 2016 comparisons are incomplete.
;WITH monthly AS (
    SELECT
        DATEFROMPARTS(YEAR(f.InvoiceDate), MONTH(f.InvoiceDate), 1) AS month_start,
        CAST(SUM(f.BilledNet) AS decimal(28,4)) AS billed_net,
        CAST(SUM(f.LineProfit) AS decimal(28,2)) AS line_profit
    FROM [SupplyChainWarehouse].[gold].[vw_InvoiceLine] AS f
    WHERE f.InvoiceDate IS NOT NULL
    GROUP BY DATEFROMPARTS(YEAR(f.InvoiceDate), MONTH(f.InvoiceDate), 1)
),
trend AS (
    SELECT
        m.*,
        LAG(m.month_start, 2) OVER (ORDER BY m.month_start) AS first_of_three,
        SUM(m.billed_net) OVER (
            ORDER BY m.month_start ROWS BETWEEN 2 PRECEDING AND CURRENT ROW
        ) AS billed_3m,
        SUM(m.line_profit) OVER (
            ORDER BY m.month_start ROWS BETWEEN 2 PRECEDING AND CURRENT ROW
        ) AS profit_3m
    FROM monthly AS m
)
SELECT
    t.month_start, t.billed_net, t.line_profit,
    CAST(100.0 * t.line_profit / NULLIF(t.billed_net, 0)
         AS decimal(10,2)) AS margin_pct,
    prior.billed_net AS prior_year_same_month_net,
    CAST(100.0 * (t.billed_net - prior.billed_net) / NULLIF(prior.billed_net, 0)
         AS decimal(12,2)) AS billed_yoy_pct,
    CASE WHEN t.first_of_three = DATEADD(month, -2, t.month_start)
         THEN CAST(100.0 * t.profit_3m / NULLIF(t.billed_3m, 0) AS decimal(10,2))
         END AS trailing_3m_margin_pct
FROM trend AS t
LEFT JOIN monthly AS prior
    ON prior.month_start = DATEADD(year, -1, t.month_start)
ORDER BY t.month_start;
-- END Q4


-- Q5 | Semantic model: quantify double counting across overlapping stock groups
-- Grain: one flag row and one invoiced-value row per item BEFORE joining.
-- The overlap is the amount counted twice if the two group totals are added.
-- The union bills each eligible item once. Item counts also include items
-- with no invoices. The 2015 value uses invoice date, as in the release check.
;WITH item_membership AS (
    SELECT
        b.StockItemID,
        MAX(CASE WHEN b.StockGroupName = N'Mugs' THEN 1 ELSE 0 END) AS in_mugs,
        MAX(CASE WHEN b.StockGroupName = N'Novelty Items' THEN 1 ELSE 0 END) AS in_novelty
    FROM [SupplyChainWarehouse].[silver].[StockItemStockGroups] AS b
    WHERE b.StockGroupName IN (N'Mugs', N'Novelty Items')
    GROUP BY b.StockItemID
),
item_billing AS (
    SELECT
        f.StockItemID,
        SUM(f.BilledNet) AS billed_net,
        SUM(CASE WHEN f.InvoiceDate >= '20150101' AND f.InvoiceDate < '20160101'
                 THEN f.BilledNet END) AS billed_2015
    FROM [SupplyChainWarehouse].[gold].[vw_InvoiceLine] AS f
    GROUP BY f.StockItemID
),
scopes AS (
    SELECT v.scope_id, v.scope_name FROM (VALUES
        (1, N'Mugs'), (2, N'Novelty Items'),
        (3, N'In both groups (overlap)'), (4, N'In either group (union)')
    ) AS v(scope_id, scope_name)
)
SELECT
    s.scope_name,
    COUNT_BIG(m.StockItemID) AS distinct_items,
    SUM(i.billed_net) AS full_period_billed_net,
    SUM(i.billed_2015) AS billed_net_2015
FROM scopes AS s
LEFT JOIN item_membership AS m
    ON (s.scope_id = 1 AND m.in_mugs = 1)
    OR (s.scope_id = 2 AND m.in_novelty = 1)
    OR (s.scope_id = 3 AND m.in_mugs = 1 AND m.in_novelty = 1)
    OR (s.scope_id = 4 AND (m.in_mugs = 1 OR m.in_novelty = 1))
LEFT JOIN item_billing AS i
    ON i.StockItemID = m.StockItemID
GROUP BY s.scope_id, s.scope_name
ORDER BY s.scope_id;
-- END Q5


-- Q6 | Reconciliation: can every invoice line be traced from Silver through Gold?
-- Recompute net billing in Silver from ExtendedPrice less TaxAmount. Aggregate
-- each side by key first so duplicate keys cannot multiply the comparison.
-- A full outer join exposes a missing key on either side. Check missing amounts
-- separately because SUM ignores NULLs and comparisons with NULL are unknown.
-- The three release baselines below are dated 30 Nov 2026 (reopened PBIX).
-- If the warehouse changes, investigate differences against that dated snapshot.
;WITH silver_by_line AS (
    SELECT
        s.InvoiceLineID, COUNT_BIG(*) AS line_rows,
        COUNT_BIG(s.ExtendedPrice - s.TaxAmount) AS known_billed_rows,
        COUNT_BIG(s.LineProfit) AS known_profit_rows,
        SUM(s.ExtendedPrice - s.TaxAmount) AS expected_net,
        SUM(s.LineProfit) AS expected_profit
    FROM [SupplyChainWarehouse].[silver].[InvoiceLines] AS s
    GROUP BY s.InvoiceLineID
),
gold_by_line AS (
    SELECT
        g.InvoiceLineID, COUNT_BIG(*) AS line_rows,
        COUNT_BIG(g.BilledNet) AS known_billed_rows,
        COUNT_BIG(g.LineProfit) AS known_profit_rows,
        SUM(g.BilledNet) AS billed_net,
        SUM(g.LineProfit) AS line_profit
    FROM [SupplyChainWarehouse].[gold].[vw_InvoiceLine] AS g
    GROUP BY g.InvoiceLineID
),
audit AS (
    SELECT
        SUM(g.line_rows) AS gold_rows,
        COUNT_BIG(CASE WHEN (s.line_rows IS NOT NULL AND
                              (s.InvoiceLineID IS NULL OR s.line_rows <> 1))
                         OR (g.line_rows IS NOT NULL AND
                              (g.InvoiceLineID IS NULL OR g.line_rows <> 1))
                       THEN 1 END) AS keys_with_invalid_grain,
        COUNT_BIG(CASE WHEN g.line_rows IS NULL THEN 1 END) AS keys_only_in_silver,
        COUNT_BIG(CASE WHEN s.line_rows IS NULL THEN 1 END) AS keys_only_in_gold,
        COUNT_BIG(CASE WHEN s.known_billed_rows < s.line_rows
                         OR s.known_profit_rows < s.line_rows
                         OR g.known_billed_rows < g.line_rows
                         OR g.known_profit_rows < g.line_rows
                       THEN 1 END) AS keys_with_missing_amounts,
        COUNT_BIG(CASE WHEN s.line_rows = 1 AND g.line_rows = 1 AND
                            (s.expected_net <> g.billed_net OR s.expected_profit <> g.line_profit)
                       THEN 1 END) AS mismatched_single_line_keys,
        CAST(SUM(s.expected_net) AS decimal(28,4)) AS silver_expected_net,
        CAST(SUM(s.expected_profit) AS decimal(28,4)) AS silver_expected_profit,
        CAST(SUM(g.billed_net) AS decimal(28,4)) AS gold_billed_net,
        CAST(SUM(g.line_profit) AS decimal(28,4)) AS gold_line_profit
    FROM silver_by_line AS s
    FULL OUTER JOIN gold_by_line AS g ON g.InvoiceLineID = s.InvoiceLineID
),
checks AS (
    SELECT v.seq, v.check_name,
           CAST(v.observed AS decimal(28,4)) AS observed,
           CAST(v.reference_value AS decimal(28,4)) AS reference_value
    FROM audit AS a
    CROSS APPLY (VALUES
        (1, N'Gold invoice rows vs release',          a.gold_rows,                  228265),
        (2, N'Duplicate or NULL line keys',           a.keys_with_invalid_grain,         0),
        (3, N'Line keys present only in Silver',      a.keys_only_in_silver,            0),
        (4, N'Line keys present only in Gold',        a.keys_only_in_gold,              0),
        (5, N'Line keys with missing money values',   a.keys_with_missing_amounts,      0),
        (6, N'Matched keys with unequal net/profit',  a.mismatched_single_line_keys,    0),
        (7, N'Billed net vs Silver arithmetic',       a.gold_billed_net,  a.silver_expected_net),
        (8, N'Line profit vs Silver total',           a.gold_line_profit, a.silver_expected_profit),
        (9, N'Billed net vs release baseline',        a.gold_billed_net,          172261341.20),
        (10,N'Line profit vs release baseline',       a.gold_line_profit,          85729180.90)
    ) AS v(seq, check_name, observed, reference_value)
)
SELECT
    check_name, observed, reference_value, observed - reference_value AS difference,
    CASE WHEN observed IS NULL OR reference_value IS NULL THEN 'MISSING'
         WHEN observed = reference_value THEN 'MATCH' ELSE 'REVIEW' END AS result
FROM checks
ORDER BY seq;
-- END Q6

