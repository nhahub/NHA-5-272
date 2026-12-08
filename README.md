![Isometric warehouse dispatching a shipment. Wide World Importers, January 2013 to May 2016.](docs/showcase/warehouse.gif)

# Wide World Importers | Supply chain analytics

**[Live Demo ↗](https://omarrez2.github.io/meridian-intelligence/) · [Open the Power BI report](08_Power_BI/Supply%20Chain.pbix) · [Download the presentation](09_Final_Presentation_and_Reports/Presentation/Wide%20World%20Importers%20-%20Supply%20Chain%20Analytics.pptx)**

A wholesaler can fill nearly every order and still lose money on a handful of products. Our six-member DEPI graduation team brought sales, purchasing, inventory and ledger records together to find where an operating review should begin. This is the official collaborative submission.

## What the operating totals conceal

Across **41 months**, Wide World Importers billed **$172.26M** and recorded **$85.73M** in line profit. Its warehouse picked **96.13%** of ordered units. Those totals give management a baseline. The exceptions point to specific work for pricing, purchasing and fulfillment. [CSV and DAX reconciliation](08_Power_BI/README.md)

![Executive Overview from the submitted Power BI report, with unit fill rate, stock value, and sales and fulfillment trends.](docs/dashboard/executive-overview.png)

| Finding in the sample | Proposed operating decision |
|---|---|
| **360,276 units went unpicked** out of 9,310,904 ordered. Ranking products by missing units and by missing order value gives different priorities. | Give the warehouse a volume-based picking queue and the commercial team a value-based follow-up list. |
| **Four mask sizes accounted for 85.65% of gross line losses**, or $274,500 out of $320,493.55. | Audit cost, discount and pack size on those four SKUs before considering a catalog-wide price change. |
| **Two suppliers represented 99.98% of expected purchase order value** across seven suppliers. | Review lead times and alternative sources for items supplied by Fabrikam and Litware. |

The source covers January 2013 through May 2016. Purchasing figures measure expected order value. [SQL results](07_Testing_and_Validation/SQL_Defense_Evidence.md) · [Executed picking analysis](04_Exploratory_Data_Analysis/EDA/notebooks/WWI_Python_Defense_Showcase.ipynb)

## How one invoice line reaches the report

![Warehouse lineage through Bronze, Silver and Gold to Power BI. CSV exports support independent Python checks, Meridian forecasts and decision scenarios.](docs/showcase/lineage.gif)

1. **Operational data and SQL.** Order lines record demand, invoice lines record billing, and stock movements record inventory events. The team profiled their keys and joined each fact at its own grain. A Silver-to-Gold check reconciled **228,265 invoice lines**, their billed value and their recorded profit. [Source dictionary](00_Source_Data/CSV_Exports/Data_Dictionary.md) · [Read the SQL](02_Data_Understanding/sql/read_only/WWI_SQL_Defense_Showcase.sql)
2. **Python cleaning and EDA.** Sixteen source CSVs provided an independent comparison. The cleaning work retained negative-profit lines and missing operational values. Holdings differed from the movement-based balance for **227 items**. Trace opening balances and movement timing before changing reorder quantities. [Cleaning notebook](03_Data_Cleaning/01_Full_Data_Cleaning.ipynb) · [EDA figures and tables](04_Exploratory_Data_Analysis/Presentation_Evidence/)
3. **ETL and warehouse.** The team’s SQL Server warehouse contains **48 Bronze tables, 31 Silver tables and 18 Gold views**. In a separate test database, 14 candidate cleaning components reproduced all 31 Silver outputs. The submitted report used Ahmed’s restored warehouse. A clean rebuild from OLTP remains unverified. [Warehouse SQL](06_ETL_and_Data_Warehouse/sql/) · [Candidate ETL evidence](03_Data_Cleaning/candidate/README.md)
4. **Data modeling, DAX and Power BI.** Six transaction facts feed eight report pages. Products can belong to several stock groups, so the model filters distinct items through a membership bridge. All **42 Mugs items** belong to Novelty Items. Selecting both groups returns **91 distinct items** and **$34.88M billed**, the same as Novelty Items alone. The release compared 71 measures in three filter contexts. [DAX definitions](08_Power_BI/MEASURES.md) · [Release validation](07_Testing_and_Validation/TEST_PLAN_AND_RESULTS.md)

<details>
<summary><strong>Inspect the Power BI model and the supplier dashboard</strong></summary>

Open the model image at full size to follow its relationships. The Sourcing & Suppliers page below it uses purchasing data to compare expected value and receipts.

![Power BI Desktop model view captured in the approved final presentation.](docs/showcase/semantic-model.png)

![Sourcing and Suppliers report page showing purchasing value and supplier comparisons.](docs/dashboard/sourcing-and-suppliers.png)

</details>

## Meridian · Explore, forecast and simulate

Open the independently deployed **[Meridian Supply Chain Intelligence website](https://omarrez2.github.io/meridian-intelligence/)** to investigate the sample in a browser. In the Observatory, choose a year, customer segment or product family, then select a month to see its breakdown. The 2015 view below shows **$53.99M** in net revenue. [Open the Observatory ↗](https://omarrez2.github.io/meridian-intelligence/#/observatory)

[![Meridian Observatory filtered to 2015 with monthly revenue and gross profit beside the segment breakdown.](docs/meridian/observatory.png)](https://omarrez2.github.io/meridian-intelligence/#/observatory)

<details>
<summary><strong>Forecasting · Which baseline should a planner use?</strong></summary>

The Analytics Lab compares four revenue baselines with rolling historical forecasts after a 24-month warm-up. Across 17 one-month-ahead observations, the three-month moving average had the lowest mean absolute error, about **$277K**. At three months ahead, the last observed value performed best. Choose the baseline for the planning horizon. [Open the Analytics Lab ↗](https://omarrez2.github.io/meridian-intelligence/#/lab) · [Backtest results and implementation](04_Exploratory_Data_Analysis/Forecast_Backtest/README.md)

![Meridian Analytics Lab comparing historical revenue, the moving-average forecast and the competing baselines.](docs/meridian/lab.png)

</details>

<details>
<summary><strong>Simulation · What would a 5% price increase imply?</strong></summary>

Choose **Lift every price 5%** in the Decision Simulator. Holding sales volume at the recorded level gives **$94.34M in scenario gross profit**. Change the volume assumption or pin two scenarios side by side before deciding whether a price test is worth running. [Open the Decision Simulator ↗](https://omarrez2.github.io/meridian-intelligence/#/simulator)

![Meridian Decision Simulator with a five-percent price lift selected and the scenario gross profit visible.](docs/meridian/simulator.png)

</details>

## The graduation team

| Contributor | Current role | Historical contributions and assignments |
|---|---|---|
| **Omar Mahmoud Sobhy Rezk** | **Team Leader, end-to-end development and integration.** | Coordinated planning and milestone handoffs, contributed the individual cleaning workflow, integrated SQL, Python, warehouse and Power BI work, and brought validation, documentation and publication together. |
| Ahmed Saleh Abdelzaher | Data Engineering, ETL & Data Warehousing | Supplied the adopted warehouse and Power BI report, and produced the original EDA figures. |
| Sara Mostafa Abdelhafiz | Power BI & DAX | The original plan assigned profiling, quality rules, anomalies and reconciliation evidence. |
| Abdelrahman Mohammed Fathy | Data Profiling & Data Quality | The original plan assigned source mapping, fact grain, keys and SQL validation. |
| Samir Magdy Yacoub |  | The original plan assigned KPI design, model measures and report interactions. |
| Ola Abdelkader Mahmoud Mohamed | Business Analysis & Documentation | The original plan assigned stakeholder requirements, technical writing and business recommendations. |

[Original team roles and responsibilities (planning document)](01_Project_Planning_and_Documentation/03_Team_Roles.pdf)

## Explore the submission

| Start here | What you can inspect |
|---|---|
| [Packaged Power BI report](08_Power_BI/Supply%20Chain.pbix) · [User manual](09_Final_Presentation_and_Reports/User_Manual/WWI_Power_BI_User_Manual.md) | Open the saved import in Power BI Desktop for offline exploration. |
| [Development PBIP](08_Power_BI/Supply%20Chain.pbip) · [Technical documentation](docs/TECHNICAL_DOCUMENTATION.md) | Download the repository with its report and semantic-model folders. Refresh requires read access to the warehouse’s Gold and Silver objects. |
| [SQL profiling](02_Data_Understanding/) · [Python cleaning](03_Data_Cleaning/) · [Validation](07_Testing_and_Validation/) | Inspect the source-to-report checks. Run `python -B 07_Testing_and_Validation/verify_defense_exports.py` from the repository root to reproduce the export comparisons. |
| [Presentation](09_Final_Presentation_and_Reports/Presentation/) · [Project roadmap (PNG)](09_Final_Presentation_and_Reports/Infographic/WWI_Supply_Chain_Analytics_Infographic.png) · [Planning and requirements](01_Project_Planning_and_Documentation/README.md) | Review the business case, project design and final DEPI deliverables. |

[Microsoft sample attribution](00_Source_Data/Microsoft-Sample-License.txt) · [Power BI custom visual credits](08_Power_BI/Custom-Visual-Notices.txt)
