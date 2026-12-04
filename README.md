# Wide World Importers · Supply Chain Analytics

![SQL Server](docs/dashboard/sql-server.png) ![Power BI](docs/dashboard/power-bi.png)

Where should a wholesaler focus first when most demand is fulfilled, overall margins look healthy, and two suppliers account for almost all purchasing? Our six-member DEPI graduation team used Microsoft’s Wide World Importers sample to trace those questions from individual order and invoice lines to an eight-page Power BI report.

[Open the Power BI report](08_Power_BI/Supply%20Chain.pbix) · [Download the 25-slide presentation](09_Final_Presentation_and_Reports/Presentation/Wide%20World%20Importers%20-%20Supply%20Chain%20Analytics.pptx) · [Read the user manual](09_Final_Presentation_and_Reports/User_Manual/WWI_Power_BI_User_Manual.md)

![Executive Overview from the submitted Power BI report](docs/dashboard/executive-overview.png)

## Decisions supported by the analysis

| Operating question | Evidence from the sample | Proposed action |
|---|---|---|
| Where is demand going unfilled? | 360,276 of 9,310,904 ordered units went unpicked. Unit fill was 96.13%. | Rank items by both missing units and order value. Use the first list for picking capacity and the second for commercial follow-up. |
| Where does sourcing depend on very few suppliers? | Fabrikam and Litware accounted for 99.98% of expected purchase order value. | Review lead times and alternative sources for the items these suppliers cover. |
| Which products warrant a pricing review? | Four mask sizes accounted for 274,500 of 320,493.55 in losses on negative-profit lines (85.65%). | Check unit cost, discount and pack size for these four items before changing prices across the catalog. |
| Which inventory numbers need reconciliation? | For 227 items, current holdings differed from the balance reconstructed from stock movements. | Trace opening balances and movement timing before using the differences to change reorder quantities. |

The observed period runs from January 2013 through May 2016. The final calendar year is partial. The actions above are proposals for an operating review. [SQL results and independent checks](07_Testing_and_Validation/SQL_Defense_Evidence.md)

<details>
<summary>View the sourcing and suppliers dashboard</summary>

![Sourcing and suppliers page from the final presentation](docs/dashboard/sourcing-and-suppliers.png)

</details>

## From the source to the report

~~~mermaid
flowchart LR
    A[WideWorldImporters OLTP] --> B[Bronze · 48 tables]
    B --> C[Silver · 31 tables]
    C --> D[Gold · 18 views]
    C --> E[Power BI import model]
    D --> E
    E --> F[Eight report pages]
    A --> G[16 CSV exports]
    G --> H[Independent Python checks]
    H --> I[Reconcile SQL and DAX results]
    E --> I
~~~

The delivered warehouse was restored from the team’s SQL Server backup. The diagram shows its logical lineage. A clean rebuild from OLTP remains unverified. Power BI imports 11 Gold views and three Silver tables. Six transaction facts keep invoices, orders, purchases, stock movements and the two ledgers at their own grains. [Warehouse design](docs/TECHNICAL_DOCUMENTATION.md) · [Power BI model and source map](08_Power_BI/README.md)

| Technical highlight | What to inspect |
|---|---|
| SQL and ETL | Follow one invoice line through Silver and Gold. The reconciliation checks 228,265 invoice-line keys, 172,261,341.20 billed net and 85,729,180.90 recorded profit. [SQL queries](02_Data_Understanding/sql/read_only/WWI_SQL_Defense_Showcase.sql) · [Candidate ETL](03_Data_Cleaning/candidate/README.md) |
| Python | Inspect the executed notebook that compares picking priorities by units and value against source order lines. [Analysis notebook](04_Exploratory_Data_Analysis/EDA/notebooks/WWI_Python_Defense_Showcase.ipynb) |
| DAX | All 42 Mugs items also belong to Novelty Items. Selecting both groups returns 91 distinct items and the same billed value as Novelty Items alone. The release record covers 71 measures in three filter contexts. [Release checks](07_Testing_and_Validation/FINAL_INTEGRATION.md) |
| Forecasting | Four monthly revenue baselines were backtested after a 24-month warm-up. The three-month moving average had the lowest one-month-ahead MAE across 17 observations. The last observed value won at three months ahead. Choose the baseline for the planning horizon. [Implementation and results](04_Exploratory_Data_Analysis/Forecast_Backtest/README.md) |

## Explore the deliverables

1. **Present the report.** Download the PBIX above and open it in Power BI Desktop. The saved import supports offline analysis. Use the Executive Overview Stock Group filter to reproduce the Mugs example.
2. **Explore the implementation.** Clone or download the repository before opening the [development PBIP](08_Power_BI/Supply%20Chain.pbip) so Desktop can resolve its companion folders. Refresh requires read access to the Gold and Silver objects in a configured copy of the warehouse.
3. **Trace the evidence.** Phases 00–03 cover [source exports](00_Source_Data/README.md), [planning and responsibilities](01_Project_Planning_and_Documentation/README.md), [profiling](02_Data_Understanding/) and [cleaning](03_Data_Cleaning/). Phases 04–07 cover [EDA](04_Exploratory_Data_Analysis/), [system design](05_System_Analysis_and_Design/), [warehouse SQL references](06_ETL_and_Data_Warehouse/) and [validation](07_Testing_and_Validation/). Phases 08–09 contain the [report](08_Power_BI/) and [presentation materials](09_Final_Presentation_and_Reports/).
4. **Reproduce the offline comparisons.** From the project root, run `python -B 07_Testing_and_Validation/verify_defense_exports.py`. For the forecast checks, run `node scripts/test-lab.mjs` from the Forecast_Backtest directory with Node 24.

## Team and contributions

| Contributor | Role and documented contribution |
|---|---|
| **Omar Mahmoud Sobhy Rezk** | **Team Leader, end-to-end development and integration.** Coordinated planning and milestone handoffs, contributed the individual cleaning workflow, integrated SQL, Python, warehouse and Power BI work, and brought validation, documentation and publication together. |
| Ahmed Saleh Abdelzaher | Data engineering and ETL. Supplied the adopted warehouse and Power BI report, and produced the original EDA figures. |
| Sara Mostafa Abdelhafiz | Data analysis and quality. Responsible for profiling, quality rules, anomalies and reconciliation evidence. |
| Abdelrahman Mohammed Fathy | SQL and warehouse design. Responsible for source mapping, fact grain, keys and SQL validation. |
| Samir Magdy Yacoub | Power BI and DAX. Responsible for KPI design, model measures and report interactions. |
| Dr. Ola Abdelkader Mahmoud Mohamed | Business analysis and documentation. Responsible for stakeholder requirements, technical writing and business recommendations. |

[Team responsibilities and presentation handoff](09_Final_Presentation_and_Reports/Presentation/Presenter%20Guide.md) · [Microsoft sample attribution](00_Source_Data/Microsoft-Sample-License.txt)

The packaged Power BI report uses HTML Content, HTML Content Secure and Calendar Heatmap. [Custom visual credits and license notices](08_Power_BI/Custom-Visual-Notices.txt)
