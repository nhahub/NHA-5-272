# Wide World Importers: Supply Chain Analytics

For a teammate?s local instance, open a working copy in Power BI Desktop. Under **File ? Options and settings ? Data source settings ? Data sources in current file**, select the SQL source and choose **Change Source**. Enter your instance and the database `SupplyChainWarehouse`. Authenticate with a local account that can read the required Gold and Silver objects, then select **Home ? Refresh**. Keep credentials on your machine. The submission PBIX can present its saved import offline.



All 71 measures are organized in Model Measures, including 14 in the UI Measures display folder.

Develop in `08_Power_BI/Supply Chain.pbip`. Present the imported `08_Power_BI/Supply Chain.pbix`. [Final validation and release checks](07_Testing_and_Validation/FINAL_INTEGRATION.md).

DEPI graduation project (six members). An end-to-end analytics solution for Microsoft's **Wide World Importers** sample company. It follows demand from order to pick to invoice, through products, suppliers and stock movements, alongside customer and supplier ledger activity, and delivers the result as a Power BI report.

Open the [final Power BI report](08_Power_BI/Supply%20Chain.pbix). [Model and validation](08_Power_BI/README.md).

## Solution overview

WideWorldImporters → SupplyChainWarehouse (Bronze → Silver → Gold) → imported Power BI model. The local warehouse is `SupplyChainWarehouse` on `OMAR\SQLEXPRESS` (database ID 12). The authoritative model uses 14 direct SQL imports and nine supporting queries. The development PBIP and submission PBIX both reopened successfully on this connection.

## Repository structure
| Folder | Contents |
|---|---|
| `00_Source_Data/` | 16 CSV exports, data dictionary and customer addendum (existing sample CSV exports are retained in the official repository; database backups remain local) |
| `01_Project_Planning_and_Documentation/` | Proposal, project plan, team roles, requirements gathering, literature and lecturer review; project status |
| `02_Data_Understanding/` | Profiling notebooks and profiling SQL scripts |
| `03_Data_Cleaning/` | Candidate cleaning pipeline (`candidate/`) and the independent CSV cleaning reference |
| `04_Exploratory_Data_Analysis/` | EDA notebooks (blocked until the planned unified database exists) |
| `05_System_Analysis_and_Design/` | System Analysis & Design document (`.docx` / `.pdf`) and the test-database restore plan |
| `06_ETL_and_Data_Warehouse/` | Connection classes and Bronze/Silver/Gold SQL scripts |
| `07_Testing_and_Validation/` | Test plan and results, provenance hashes, integrity tests |
| `08_Power_BI/` | Ahmed’s development PBIP, submission PBIX and model documentation |
| `09_Final_Presentation_and_Reports/` | Final presentation, infographic and user manual |
| `docs/` | [Technical documentation](docs/TECHNICAL_DOCUMENTATION.md), [UI/UX guidelines and wireframes](docs/UI_UX_GUIDELINES_AND_WIREFRAMES.md), [submission checklist](docs/DEPI_SUBMISSION_CHECKLIST.md) |
| `config/` | Local input configuration (no credentials) |

## System requirements
| Component | Version / notes |
|---|---|
| SQL Server | 2019 or later (Express is enough), with the `WideWorldImporters` Full sample restored |
| Python | 3.x with `pandas` and `nbformat`; `pyodbc` plus ODBC Driver 17/18 for SQL Server for database-connected checks. See `requirements.txt` (a candidate list, not a lock file) |
| Power BI Desktop | A version that supports Power BI Project files (PBIP/PBIR/TMDL), plus the AppSource visual *HTML Content* for the Welcome page |

## Installation and configuration

Open `08_Power_BI/Supply Chain.pbix` in Power BI Desktop to use the saved import. Open Main Page and select the analytical section. Check the active filters before reading totals. Refresh uses OMAR\SQLEXPRESS / SupplyChainWarehouse. For another instance, choose Change Source in Data source settings and authenticate locally.

## Running the project
Open `08_Power_BI/Supply Chain.pbix` in Power BI Desktop to use the saved import. Open Main Page and select the analytical section. Check the active filters before reading totals. Refresh uses OMAR\SQLEXPRESS / SupplyChainWarehouse. For another instance, choose Change Source in Data source settings and authenticate locally.

**Run the offline tests** from the project root:
```powershell
python -B 07_Testing_and_Validation/test_project_integrity.py
python -B 03_Data_Cleaning/candidate/tests/test_candidate.py
python -B 03_Data_Cleaning/candidate/tests/test_etl_loader.py
```
The last two tests do not connect to a database, but they import `pyodbc`. The full test plan and current results are in [TEST_PLAN_AND_RESULTS.md](07_Testing_and_Validation/TEST_PLAN_AND_RESULTS.md).

## Data quality findings kept on purpose
The following are real characteristics of the source and are reported rather than "corrected":
- 4,626 negative-profit invoice lines;
- 227 items whose holdings do not reconcile with the movement ledger;
- two unfinalised purchase orders (2073/2074);
- an incomplete cold-room temperature history.

See [Technical documentation §8](docs/TECHNICAL_DOCUMENTATION.md#8-data-quality-controls-and-preserved-findings).

## Safety notes
- Treat `WideWorldImporters` as read-only.
- The cleaning notebooks start with a stop cell, and the Silver write functions (`save_silver`, `execute_load`) are intentionally guarded. Keep these guards.
- Analytical results and recommendations: [Insights catalog](08_Power_BI/README.md).

## Documentation index (DEPI deliverables)
| DEPI section | Document |
|---|---|
| §1 Planning | `01_Project_Planning_and_Documentation/01_Project_Proposal.docx`, `02_Project_Planning.docx`, `03_Team_Roles.docx`, [Gantt chart](01_Project_Planning_and_Documentation/Project_Gantt_Chart.png) |
| §2 Literature review | `01_Project_Planning_and_Documentation/05_Literature_and_Lecturer_Review.docx` |
| §3 Requirements | `01_Project_Planning_and_Documentation/04_Requirements_Gathering.docx` |
| §4 System analysis & design | `05_System_Analysis_and_Design/04_System_Analysis_and_Design.pdf`, [UI/UX guidelines and wireframes](docs/UI_UX_GUIDELINES_AND_WIREFRAMES.md) |
| §5 Implementation | Source folders `02_`–`08_`, this README |
| §6 Testing & QA | [Test plan and results](07_Testing_and_Validation/TEST_PLAN_AND_RESULTS.md), [Bug reports](07_Testing_and_Validation/BUG_REPORTS.md), automated tests |
| §7 Final reports | [User manual](09_Final_Presentation_and_Reports/User_Manual/WWI_Power_BI_User_Manual.md), [Technical documentation](docs/TECHNICAL_DOCUMENTATION.md), [Final presentation](09_Final_Presentation_and_Reports/Presentation/WWI_Supply_Chain_Analytics_Final_Presentation.pdf), [Infographic](09_Final_Presentation_and_Reports/Infographic/WWI_Supply_Chain_Analytics_Infographic.png) |

Each Markdown document also has a PDF copy next to it.

## Team
Six members. Roles and responsibilities are in `01_Project_Planning_and_Documentation/03_Team_Roles.docx`.


## Submission gate

Executive Overview filters distinct items through the bidirectional StockItemID relationship. Cleared Billed Value is 172,261,341.20. Mugs returns 3,172,130.00. Novelty Items and its union with Mugs both return 34,880,309.65 because all 42 Mugs items belong to the 91-item union. Group subtotals overlap. The Inventory page filters exact item labels.
