# DEPI submission checklist and deadlines

The owner refreshed the renamed trial in Desktop. Its live engine matched the release baseline for all 213 measure results (71 measures in three contexts), all 27 table counts, 32 relationships and eight measure folders. Mugs billed 3,172,130.00. Mugs and Novelty Items together billed 34,880,309.65 across 91 distinct items.

The local warehouse is `SupplyChainWarehouse` on `OMAR\SQLEXPRESS` (database ID 12). The authoritative model uses 14 direct SQL imports and nine supporting queries. The development PBIP and submission PBIX both reopened successfully on this connection.

Develop in `08_Power_BI/Supply Chain.pbip`. Present the imported `08_Power_BI/Supply Chain.pbix`. [Final validation and release checks](../07_Testing_and_Validation/FINAL_INTEGRATION.md).

**DEPI Graduation Project · Wide World Importers — Supply Chain Analytics · Track: Professional Data Analyst**
Reviewed 24 November 2026 against the official DEPI Round-5 trainee materials. These are held locally in `01_Project_Planning_and_Documentation/Reference_Materials/`:
- `Trainees.zip`:
  - *R5 – Project Documentation (Last Updates)*
  - *R5 – Project Documentation* (earlier version)
  - *Project Documentation With Info-Graph*
  - *R5 Projects Instructions & Common Q&A*
  - *Info Graphic Template Guide*
  - *Plan.png*
  - *Proposal Template.docx*
- `DEPI_Infographic_Announcement_2026-11-21.png`: the instructor's announcement in the course group.

The summary readiness matrix in `01_Project_Planning_and_Documentation/PROJECT_STATUS.md` was brought in line with this file on 2026-11-24.

---

## 1. Official deadlines

| Phase (Documentation §) | DEPI Industry column | **DEPI column (applies to this project)** | Status on 24 Nov 2026 |
|---|---|---|---|
| §1 Project Planning & Management | 2 Oct 2026 | **16 Oct 2026** | Deadline passed. Documents exist |
| §2 Literature Review | 9 Oct 2026 | **16 Oct 2026** | Deadline passed. Document exists |
| §3 Requirements Gathering | 9 Oct 2026 | **16 Oct 2026** | Deadline passed. Document exists |
| §4 System Analysis & Design | 9 Oct 2026 | **6 Nov 2026** | Deadline passed. Document exists; UI/UX section added 24 Nov |
| §5 Implementation (Source Code & Execution) | 16 Oct 2026 | **30 Nov 2026** | **Due in 6 days** |
| §6–§7 Final Presentation & Testing & Reports | 16 Oct 2026 | **4 Dec 2026** | **Due in 10 days** |
| Final discussion (Instructions PDF, Plan.png) | — | **Week 21** of the round, usually at lecture time; attendance mandatory | Calendar date not given |
| Infographic hand-over (instructor announcement) | — | **Before the discussion date**; no exact date | Ready; not yet handed over |

Source of the dates: the deadline table in *R5 – Project Documentation (Last Updates)*.

### Which schedule applies
The project is in the regular **DEPI** programme (Professional Data Analyst track), not *DEPI Industry*, so the **DEPI column** applies. The team's own plan (`02_Project_Planning.docx`, §02) uses exactly these dates.
**Status: INFERRED, not confirmed in writing.** No official file maps tracks to columns. Confirm with the instructor.

### Conflicting or unconfirmed dates (flagged)
1. **Week 21 vs 4 Dec 2026.** *Plan.png*, the earlier *R5 – Project Documentation* and the Instructions PDF give the final presentation as "Week No. 21" only. No official file states which calendar week that is. Ask the instructor for the exact discussion date; it may differ from the 4 Dec document deadline.
2. **Earlier guideline version has no dates.** The earlier *R5 – Project Documentation* lists week numbers only (Planning W5, Instructor Review W7, Requirements W9–10, Analysis & Design from W12, Final W21). It also names section 2 "Lecturer Review" where the latest version says "Literature Review". The deliverable lists are otherwise the same. The **Last Updates** version prevails.
3. **Infographic.** The announcement says it must be delivered to the instructor *before the discussion date*. No fixed date and no submission channel (GitHub or direct) is stated. Deliver it by 4 Dec at the latest and ask the instructor about the channel.
4. **Passed deadlines (16 Oct, 6 Nov).** The documents exist locally. Their original on-time upload history remains **unverified**. The validated cutover was later published to the official repository on 30 Nov 2026 (branch `main`, commit `548418270a0fb3e9c76eaadac673ce20d9f5d9a0`); this does not establish when earlier documents were uploaded.
5. **Not fully re-read this session.** *Project Documentation With Info-Graph* could not be text-extracted on 24 Nov. Its requirement list was reviewed in an earlier session and is cited in the SAD document.

---

## 2. Requirement-by-requirement status

Status values: **Done** · **Done (new)** = created or updated 24 Nov 2026 · **Partial** · **Missing** · **Team action**.

### §1 Project Planning & Management
| Requirement | Location | Status |
|---|---|---|
| Project Proposal | `01_Project_Planning_and_Documentation/01_Project_Proposal.docx` | Done |
| Project Plan: timeline, milestones, deliverables, resource allocation | `02_Project_Planning.docx` (§02 milestones, §04 roadmap, §05 checkpoints) | Done |
| Gantt chart | `01_Project_Planning_and_Documentation/Project_Gantt_Chart.png` (drawn from the roadmap in `02_Project_Planning.docx`) | **Done (new)** |
| Task Assignment & Roles | `03_Team_Roles.docx` | Done |
| Risk Assessment & Mitigation | `02_Project_Planning.docx` §06 risk register | Done |
| KPIs | `04_Requirements_Gathering.docx` §07; `docs/TECHNICAL_DOCUMENTATION.md` §2 | Done (fulfillment KPIs updated 24 Nov) |

### §2 Literature Review
| Requirement | Location | Status |
|---|---|---|
| Feedback & Evaluation; Suggested Improvements | `05_Literature_and_Lecturer_Review.docx` §04 | Done |
| Final Grading Criteria | `05_Literature_and_Lecturer_Review.docx` §05 (team evaluation framework) | Partial. The official mark breakdown is not in the trainee materials; ask the instructor |

### §3 Requirements Gathering
| Requirement | Location | Status |
|---|---|---|
| Stakeholder Analysis; User Stories & Use Cases; Functional / Non-functional requirements | `04_Requirements_Gathering.docx` §02–§06 | Done |

### §4 System Analysis & Design
| Requirement | Location | Status |
|---|---|---|
| Problem statement, use cases, FR/NFR, architecture, ERD, logical/physical schema, DFD, sequence/activity/state diagrams, tech stack, deployment and component diagrams, testing and deployment strategy | `05_System_Analysis_and_Design/04_System_Analysis_and_Design.docx` / `.pdf` | Done |
| Class diagram | — | Not applicable (no object-oriented application; stated in the SAD). Confirm with the instructor |
| Wireframes / Mockups; UI/UX Guidelines | `docs/UI_UX_GUIDELINES_AND_WIREFRAMES.md` | **Done (new)** |
| API documentation | — | Not applicable (no API) |

### §5 Implementation
| Requirement | Location | Status |
|---|---|---|
| Structured, commented, modular code; error handling | `03_Data_Cleaning/candidate/`, `02_Data_Understanding/`, `06_ETL_and_Data_Warehouse/` | Done |
| Database | Packaged import in `08_Power_BI/Supply Chain.pbix`; upstream SQL definitions in phase 06 | Local warehouse refresh passed in the renamed trial. |
| Power BI report | `08_Power_BI/Supply Chain.pbix` | Adopted import verified; refresh passed and remaining on-canvas navigation checks are outstanding |
| README: installation, requirements, configuration, execution | `README.md` | Done (updated 24 Nov: 71 measures, status, documentation index) |
| Version control on GitHub; branching; commits | Official team repository in the Skills Dynamix organisation | Validated cutover published on 30 Nov 2026 (branch `main`, commit `548418270a0fb3e9c76eaadac673ce20d9f5d9a0`); earlier upload history remains unverified |
| Executable / deployment link | — | Not applicable (local Power BI); optionally publish to Power BI Service |

### §6 Testing & Quality Assurance
| Requirement | Location | Status |
|---|---|---|
| Test cases & test plan | `07_Testing_and_Validation/TEST_PLAN_AND_RESULTS.md` | Done (results updated 24 Nov; the stale-validation warning is resolved) |
| Automated testing | `test_project_integrity.py` (4/4, VERIFIED 24 Nov); candidate tests 17/17 and loader tests 10/10 (SIMULATED) | Done |
| Bug reports | `07_Testing_and_Validation/BUG_REPORTS.md` | **Done (new)** |

### §7 Final Presentation & Reports
| Requirement | Location | Status |
|---|---|---|
| User Manual | `09_Final_Presentation_and_Reports/User_Manual/WWI_Power_BI_User_Manual.md` (+ `.pdf`) | **Done (new)** |
| Technical Documentation | `docs/TECHNICAL_DOCUMENTATION.md` | Done (measure section updated 24 Nov) |
| Project Presentation (PPT/PDF) | [Wide World Importers – Supply Chain Analytics](../09_Final_Presentation_and_Reports/Presentation/Wide%20World%20Importers%20-%20Supply%20Chain%20Analytics.pptx) (25 slides) | Done (approved file reopened in PowerPoint) |
| Infographic (instructor announcement; Info Graphic Template Guide) | `09_Final_Presentation_and_Reports/Infographic/WWI_Supply_Chain_Analytics_Infographic.pptx` / `.png` / `.pdf` | Done. Hand to the instructor before the discussion |
| Video demonstration | — | Missing (**optional**) |

---

## 3. Remaining work, in priority order

| # | Action | Why / deadline | Owner (role) |
|---|---|---|---|
| 1 | Confirm with the instructor:<br>• which deadline column applies;<br>• the exact Week-21 discussion date;<br>• the infographic channel;<br>• whether a class diagram is expected. | Removes every unconfirmed date above | Team Leader |
| 2 | On a disposable submission PBIX, test the remaining on-canvas navigation buttons and filter overlays. Record results by page in the final integration record. | Presentation acceptance | Power BI & DAX owner |
| 3 | Record the team approval of the scope, cleaning rules and semantic model. Use the adopted submission PBIX in phase 08. | Before 30 Nov | Team Leader |
| 4 | Confirm the official team GitHub publication and retain its release reference. The validated handoff was published on 30 Nov 2026; no further upload is implied by that completed handoff. Team-wide approval of project scope and semantic model remains separate. | "All documents should be uploaded to GitHub." §5 is due 30 Nov; the rest by 4 Dec | Team Leader |
| 6 | Hand the infographic to the instructor. | Before the discussion | Team Leader |
| 7 | Rehearse the presentation. Each member presents their own responsibility, which the final evaluation requires. | Week 21 | Full team |
| 8 | Optional: a short video demo of the report. | Optional §7 item | Any member |

Certificate conditions outside this project (per the Instructions PDF): attendance, and the freelancing target of 3 gigs or one $300 gig. These are individual and are not tracked here.


## Submission gate

Executive Overview filters distinct items through the bidirectional StockItemID relationship. Cleared Billed Value is 172,261,341.20. Mugs returns 3,172,130.00. Novelty Items and its union with Mugs both return 34,880,309.65 because all 42 Mugs items belong to the 91-item union. Group subtotals overlap. The Inventory page filters exact item labels.
