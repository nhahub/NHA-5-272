# SQL reconciliation evidence

The exported SQL Server results are compared with independent calculations from the project CSVs. The SQL file starts at Q1. The reported Q0 schema check has no published result export.

| Query | Evidence and independent check |
|---|---|
| Q1 · Loss Pareto | Verified all 18 item IDs and names, loss-line counts, loss amounts, all-line profit, ranking, cumulative percentages and 80% cutoff against source invoice lines. The top three cover 65.65%. The fourth takes the running share to 85.65%, or 274,500.00 of 320,493.55. |
| Q2 · Picking priorities | Owner reports a successful run. Both supplied Q2 screenshots show the supplier query or its seven supplier rows. Q2.csv is byte-identical to Q3.csv. Q2’s actual SELECT expects unit and value ranks by item. A matching operator result is missing. |
| Q3 · Supplier dependence | All seven supplier IDs/names, values, gaps, shares and running shares agree with the independently joined purchase order header/line CSVs. Fabrikam and Litware account for 99.98% of expected purchase value. |
| Q4 · Monthly performance | Checked every exported month against a many-to-one invoice-header join, then recomputed monthly billing and profit, margin, prior-year billing/growth, and the weighted three-month margin. The screenshot displays a partial viewport. The CSV covers all 41 consecutive months, Jan 2013 to May 2016. |
| Q5 · Overlap | The screenshot and four CSV rows agree. Mugs is entirely inside Novelty Items in the tested period. Full-period and 2015 union/intersection arithmetic reconciles. Release tests independently recorded the 42/91-item result, full-period figures and the 2015 union of 10,802,831.00. |
| Q6 · Invoice reconciliation | Ten rows report MATCH and zero differences. The supplied grid includes grain, missing keys, missing amounts and unequal values. Source CSV confirms 228,265 unique invoice lines, 172,261,341.20 billed net and 85,729,180.90 profit. Key-level Silver/Gold outcomes come from the owner’s run. |

The [SQL showcase](../02_Data_Understanding/sql/read_only/WWI_SQL_Defense_Showcase.sql) contains the queries. For picking priorities, use the [executed Python analysis](../04_Exploratory_Data_Analysis/EDA/notebooks/WWI_Python_Defense_Showcase.ipynb). Run `python -B 07_Testing_and_Validation/verify_defense_exports.py` from the project root to check the published exports.
