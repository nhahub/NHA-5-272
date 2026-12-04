# Validation of the submitted project

## Power BI release

**Previously recorded on 30 November 2026.** The team refreshed the warehouse-backed report locally and reopened both the development project and the packaged import in Power BI Desktop. The submission PBIX has SHA-256 `845d745cde026fea178f9bb3a11ec151c1a1897339a6cf53e1129fa690c5681e`.

| Check | Recorded result |
|---|---|
| Measures and filters | All 213 comparisons passed across 71 measures in three filter contexts. All eight measure folders matched. |
| Data model | All 27 table counts matched. All six fact keys were unique and complete. All 32 relationship endpoint checks found zero unmatched nonblank values. |
| Report definitions | All 342 definitions matched in the release comparison. Eight pages contained 316 visual containers. |
| Independent CSV comparison | Seven measures reconciled, including billed net of 172,261,341.20, line profit of 85,729,180.90 and unit fill of 96.13%. |
| Stock Group selection | Mugs billed 3,172,130.00 across 42 items. Selecting Mugs and Novelty Items together billed 34,880,309.65 across 91 distinct items. Summing the two group subtotals double-counts Mugs. |
| Interaction coverage | All eight pages rendered in the recorded Desktop review. Executive Overview navigation, filtering and clearing were exercised. Individual navigation buttons, animation and different-machine playback lack exhaustive runtime coverage. |

[Model grain and CSV comparisons](../08_Power_BI/README.md) · [Analytical measure definitions](../08_Power_BI/MEASURES.md)

## Cleaning, SQL and forecast evidence

| Area | Scope and evidence |
|---|---|
| Candidate ETL | The isolated November 2026 run reconciled all 31 Silver outputs and 18 Gold views. Its persisted results were checked again on 13 November. [ETL results](../03_Data_Cleaning/candidate/tests/etl_test_result.json) |
| Regression checks | The recorded 17 candidate and 10 loader tests were simulated using a non-connecting database stub or mocks. [Test implementations](../03_Data_Cleaning/candidate/tests/) |
| SQL comparisons | Five exported query results cover line losses, supplier concentration, monthly performance, overlapping stock groups and invoice-line reconciliation. The picking-priority result is supported by the Python notebook. [Query-by-query evidence](SQL_Defense_Evidence.md) |
| Forecast backtest | Four baselines use rolling origins after a 24-month warm-up. All 41 observed months match the monthly SQL export. [Backtest results](Revenue_Forecast_Backtest.json) |

## Run the offline checks

From the project root, run `python -B 07_Testing_and_Validation/test_project_integrity.py` to check the source inventory, published file hashes, notebook syntax and warehouse write guard. Run `python -B 07_Testing_and_Validation/verify_defense_exports.py` to recalculate supported SQL comparisons from the sample CSVs. Use the [forecast test instructions](../04_Exploratory_Data_Analysis/Forecast_Backtest/README.md) for the independent Node tests.

The delivered warehouse uses a restored team backup. A clean rebuild from the operational source and a production deployment remain unverified.
