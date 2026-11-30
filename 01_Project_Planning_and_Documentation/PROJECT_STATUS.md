# Project status

The owner refreshed the renamed trial in Desktop. Its live engine matched the release baseline for all 213 measure results (71 measures in three contexts), all 27 table counts, 32 relationships and eight measure folders. Mugs billed 3,172,130.00. Mugs and Novelty Items together billed 34,880,309.65 across 91 distinct items.

The local warehouse is `SupplyChainWarehouse` on `OMAR\SQLEXPRESS` (database ID 12). The authoritative model uses 14 direct SQL imports and nine supporting queries. The development PBIP and submission PBIX both reopened successfully on this connection.

Develop in `08_Power_BI/Supply Chain.pbip`. Present the imported `08_Power_BI/Supply Chain.pbix`. [Final validation and release checks](../07_Testing_and_Validation/FINAL_INTEGRATION.md).

## PASS: controlled Cleaning ETL integration

The approved `WWI_Cleaning_Test` restore and integration succeeded. The successful run committed on **2026-11-11**. This is a technical test of the existing 31-table contract, not team approval or production deployment. A fresh SELECT-only verification on **2026-11-13** passed all persisted fingerprints, schemas/collations, keys, view definitions/counts, invoice evidence and seven additional quantity reconciliations.

- All 14 Ahmed components produced and loaded 31 candidate Silver outputs with complete SQL roundtrip reconciliation, declared types, exact monetary values, NULLs, keys and source-value checks.
- All 18 candidate Gold views executed with matching grain counts and no duplicate/null candidate keys. Twelve financial/operational reconciliations passed.
- 80 applicable foreign keys are enabled/trusted. Eighteen source relationships outside the projection are not claimed as validated.
- Eight additional invoice fields are retained in a separate keyed evidence table (70,510 rows); the compatible Silver projection does not permanently discard them.
- Replayed transformations passed the 31-table schema/value contract checks and generated the same hashes on identical inputs; identical reload requests made no changes. The test records one explicit `PackageTypes` ID 13 normalization from `Tub ` to `Tub`, so this candidate is not an exact source-value replacement for the restored baseline. Baseline Silver contents, object metadata and Gold definitions remained unchanged.
- 17 candidate regressions, 10 loader tests and four project-integrity tests passed. Initial boolean-scalar and signed-zero comparison failures were fixed; both failed full attempts rolled back. No business formula was changed for these fixes.

Results and safe read-only verification instructions: [candidate README](../03_Data_Cleaning/candidate/README.md). Detailed evidence: [ETL test result](../03_Data_Cleaning/candidate/tests/etl_test_result.json).

## Preserved

Omar's independent 16-table reference remains separate. Negative profits, missing pickers, backorder dates, unknown supplier invoices (POs 2073/2074), and the 227 inventory discrepancies were not fabricated or corrected away. Both original projects, reference CSVs and notebook guards remain intact. Writes were confined to `WWI_Cleaning_Test`; no GitHub or Power BI work occurred during that ETL test.

## BLOCKED / needs team decision

Approve scope (20 tables remain a proposal), compare all six individual submissions, agree publication/evidence and derived metric policies, and investigate inventory interpretation. No unified cleaned dataset or Gold semantic model is team-approved. The technical candidate is **READY FOR TEAM REVIEW** for the tested snapshot.

## NOT TESTED / outside this phase

Source-to-Bronze extraction, full sequential notebook execution, legacy SQLAlchemy setup, production/incremental deployment and concurrency testing. The incomplete historical ColdRoom archive remains unresolved; current-table ETL validation does not repair it. The restored baseline still contains 48 Bronze tables, 31 Silver tables and 18 Gold views, alongside separate candidate schemas.


## Power BI

27 engine tables including seven automatic date tables, 275 declared columns (302 engine column records including internal columns), 71 measures, 32 relationships (29 active, one bidirectional), eight report pages and 316 visual containers. 57 analytical measures executed at full context. Seven CSV-to-DAX comparisons passed. All six fact keys are unique and complete. All 32 relationship endpoint checks found zero unmatched nonblank values. All 82 explicit report field references resolved. The renamed trial subsequently passed refresh validation. The release record distinguishes engine tests and observed interactions.

## DEPI submission readiness (planning baseline 24 November; Power BI updated 28 November)

**Official sources** (DEPI Round-5 trainee materials, kept locally in `Reference_Materials/Trainees.zip`):
- *R5 Projects Instructions (For Trainees)* plus the Common Q&A;
- *R5 Project Documentation – Last Updates* (deliverables and dates);
- *Info Graphic Template Guide*;
- *Plan.png* (phase timeline);
- *Proposal Template.docx*.

**Official dates (DEPI column):**

| Phase | Date |
|---|---|
| Planning, Literature Review, Requirements | 16 Oct 2026 |
| System Analysis & Design | 6 Nov 2026 |
| Implementation | 30 Nov 2026 |
| Final Presentation, Testing & Reports | 4 Dec 2026 |
| Final discussion | Week 21 |

The **infographic must be handed to the instructor before the discussion** (course announcement); no separate date is given. *All documents should be uploaded to GitHub* (the official team repository is created by the training company).

Status values: Completed · Partial · Missing · Needs approval · Not tested · Cannot be verified.

| # | Requirement | Official source | Expected evidence | Project location | Status | Missing / action |
|---|---|---|---|---|---|---|
| 1 | Timeline and milestones | Documentation §1; Plan.png | Project plan with timeline (Gantt), milestones, deliverables | `02_Project_Planning.docx`, `Project_Gantt_Chart.png` | Completed | Gantt chart added 2026-11-24 (drawn from the roadmap table in the planning document) |
| 2 | Instructions and Common Q&A | Instructions PDF | Team of 4–6 with a leader; roles; files on the official GitHub repo; final presentation | `03_Team_Roles.docx` (6 members, leader named) | Partial | The validated handoff was published to the official repository on 30 Nov 2026 (branch `main`, commit `548418270a0fb3e9c76eaadac673ce20d9f5d9a0`); publication does not establish team approval. Presentation ready (row 17) |
| 3 | Project Documentation (§1–§7) | Documentation PDF | Planning, literature, requirements, SAD, implementation, testing, final reports | `01_…/*.docx`, `05_…/04_System_Analysis_and_Design.pdf`, `docs/`, `07_…/`, `09_Final_Presentation_and_Reports/` | Completed | Requirement-by-requirement map: [`docs/DEPI_SUBMISSION_CHECKLIST.md`](../docs/DEPI_SUBMISSION_CHECKLIST.md). Official grading breakdown not in trainee materials (ask the instructor) |
| 4 | Project Proposal | Instructions; Proposal Template | Proposal (required for ideas outside the booklet) | `01_Project_Proposal.docx` (states the idea was approved by the instructor) | Completed | None. Whether the idea is on the official booklet list cannot be verified (the list is not in the trainee materials) |
| 5 | Project infographic | Documentation §7; Info Graphic Template Guide; instructor announcement 2026-11-21 | ONE 16:9 slide, 2560×1440 (min 1920×1080), DEPI header with track name, left-to-right roadmap, only documented facts | `09_Final_Presentation_and_Reports/Infographic/` (`.pptx`, `.png`, `.pdf`) | Completed | Hand it to the instructor **before the discussion** (no exact date given) |
| 6 | Source data and data dictionary | Documentation §4.2 | Data sources, dictionary | `00_Source_Data/CSV_Exports/Data_Dictionary.md`, `Customer_Export_Addendum.md` | Completed | — |
| 7 | Data understanding and profiling | Track work | Profiling notebooks and SQL | `02_Data_Understanding/` | Completed | Notebooks not re-executed in this review |
| 8 | Data cleaning and quality evidence | Track work; §6 | Cleaning code, tests, evidence | `03_Data_Cleaning/candidate/` | Completed (technical); **Needs team approval** | Team to approve scope and cleaning rules |
| 9 | Exploratory analysis | Track work | EDA notebooks and findings | `04_Exploratory_Data_Analysis/EDA/`; insights in `08_Power_BI/README.md` | Partial | EDA notebooks are blocked (they need the planned `WWI_Unified_Candidate` database) |
| 10 | Business problem and KPIs | §1, §4.1 | Problem statement, objectives, KPIs | `04_Requirements_Gathering.docx`, SAD, `docs/TECHNICAL_DOCUMENTATION.md` §1–2 | Completed | Fill Rate % and On-Time Delivery % implemented as measures on 2026-11-22 (validated); now represented in Ahmed’s service and delivery pages |
| 11 | System architecture and design | §4 | Use cases, ERD, schema, DFD, sequence/activity/state, deployment/component, wireframes, UI/UX guidelines | `05_…/04_System_Analysis_and_Design.docx/.pdf`, `docs/UI_UX_GUIDELINES_AND_WIREFRAMES.md` | Completed | No class diagram (not applicable to a non-OO analytics solution; confirm with the lecturer) |
| 12 | ETL and data warehouse | Track work; §5 | Pipeline code, warehouse layers | `03_…/candidate/`, `06_ETL_and_Data_Warehouse/` | Partial | Validated in an isolated test DB; source → Bronze and a full notebook run are not tested |
| 13 | SQL implementation | §5 | SQL scripts | `02_…/sql/`, `06_…/sql/` (`*.sql.reference`) | Completed | Reference scripts; not re-executed (several are destructive by design) |
| 14 | Power BI dashboard | Implementation | Final report | `08_Power_BI/Supply Chain.pbix` | Imported model verified | Refresh passed. Remaining on-canvas navigation checks are outstanding |
| 15 | Testing and validation evidence | §6 | Test plan, automated tests, bug reports | `07_Testing_and_Validation/TEST_PLAN_AND_RESULTS.md`, `BUG_REPORTS.md`, test scripts | Completed | Bug report compiled 2026-11-24. Refresh passed. Remaining on-canvas navigation checks and approval are outstanding |
| 16 | README and handover | §5.3 | Installation, requirements, configuration, execution | `README.md` | Completed | Release and validation links verified 2026-11-30 |
| 17 | Project presentation (PPT/PDF) | §7; Q&A | Summary, challenges, solutions, outcomes | `09_Final_Presentation_and_Reports/Presentation/` (`.pptx`, `.pdf`, 20 slides) | Completed | Rehearse; each member presents their own responsibility |
| 18 | User manual | §7 | End-user instructions | `09_Final_Presentation_and_Reports/User_Manual/` (`.md`, `.pdf`) | Completed | — |
| 19 | Video demonstration | §7 (optional) | Short demo | — | Missing (optional) | — |


## Submission gate

Executive Overview filters distinct items through the bidirectional StockItemID relationship. Cleared Billed Value is 172,261,341.20. Mugs returns 3,172,130.00. Novelty Items and its union with Mugs both return 34,880,309.65 because all 42 Mugs items belong to the 91-item union. Group subtotals overlap. The Inventory page filters exact item labels.
