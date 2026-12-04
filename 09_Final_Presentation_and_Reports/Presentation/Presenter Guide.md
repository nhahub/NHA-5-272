# Presenter guide and team handoff

Allow **20:30** for the scripted defense, followed by questions. This is a rehearsal target. The reviewed DEPI instructions specify no numerical speaking limit.

## Speaker responsibilities


**Omar Mahmoud Sobhy Rezk**  
**Team Leader | End-to-End Project Development & Integration**


- **Omar Mahmoud Sobhy Rezk** led the project and contributed to project planning, SQL, data understanding, data cleaning, Python, EDA, ETL, data warehousing, Power BI, validation, documentation, GitHub publication and final project integration. Omar confirmed this contribution statement directly. The individual cleaning notebook and published handoff supply concrete examples.
- **Ahmed Saleh Abdelzaher** has documented data-engineering and ETL responsibility. The release records identify his warehouse backup and adopted report. The companion EDA evidence also attributes the original figures to Ahmed.
- **Sara Mostafa Abdelhafiz** has documented responsibility for analysis and data quality. Her defense examples cover the stock reconciliation, the retained loss lines and the cleaning notebook.
- **Abdelrahman Mohammed Fathy** has documented responsibility for SQL and warehouse design. His defense examples cover key checks, fact grain and the membership relationship.
- **Samir Magdy Yacoub** has documented responsibility for Power BI and DAX. His defense examples cover the invoice denominator, measure organization and release comparisons.
- **Dr. Ola Abdelkader Mahmoud Mohamed** has documented responsibility for business analysis and documentation. Her defense examples cover the operational questions, interpretation and proposed actions.

The formal role evidence comes from the team roles document in phase 01. The suggested speaking assignments pair each responsibility with evidence the team can show. Individual file authorship is attributed only where the handoff or the contributor identifies it.



## Run of show

| Slide | Start | Speaker | Cue and handoff |
|---:|---:|---|---|
| 01 | 0:00 | Omar | Read the authentic 240 ordered / zero picked record. Follow the native trace across the project workflow. Pass to **Ola**. |
| 02 | 0:45 | Ola | Put that single order line in context with the 360,276-unit gap. Name item 193. Pass to **Abdelrahman**. |
| 03 | 1:40 | Abdelrahman | Distinguish the transaction grains before explaining joins or metrics. Pass to **Sara**. |
| 04 | 2:35 | Sara | Walk from the movement ledger to the holdings snapshot. Explain why the team flagged all 227 differences, including nine negative implied opening balances. Pass to **Ahmed**. |
| 05 | 3:20 | Ahmed | Follow the warehouse marker and state that the release setup used a restored warehouse. |
| 06 | 4:25 | Ahmed | Explain the full outer join and use the missing-key checks to defend invoice grain. Pass to **Sara**. |
| 07 | 5:10 | Sara | Compare the physical picking queue for item 193 with the commercial queue for item 204. Pass to **Abdelrahman**. |
| 08 | 6:00 | Abdelrahman | Identify the six facts, shared dimensions, item–group bridge and Model Measures. |
| 09 | 6:45 | Abdelrahman | Point to the cardinality marks and the membership relationship’s filter direction. |
| 10 | 7:25 | Abdelrahman | Read the overlap and union rows, then explain the 3.17M double-counting risk. Pass to **Samir**. |
| 11 | 8:20 | Samir | Locate UI Measures. The native notes include the 71 measure names. |
| 12 | 9:05 | Samir | Explain the weighted fill formula and its 96.13% full-period result. Pass to **Ola**. |
| 13 | 9:55 | Ola | Let the same 96.13% move into the executive review. Point to the fill spotlight. Pass to **Samir**. |
| 14 | 10:35 | Samir | Use distinct observable invoices for the on-time denominator. Pass to **Ola**. |
| 15 | 11:20 | Ola | Define the two suppliers’ 99.98% share in expected purchase value. Pass to **Ahmed**. |
| 16 | 12:10 | Ahmed | Put the holdings snapshot and the two reorder exceptions in context. Pass to **Sara**. |
| 17 | 12:55 | Sara | Connect overall margin to the subset of loss-making invoice lines. |
| 18 | 13:30 | Sara | Follow the running loss share. The fourth mask size crosses the 80% threshold. Pass to **Ola**. |
| 19 | 14:25 | Ola | Distinguish the open transaction queue from the latest visible customer balance. Pass to **Samir**. |
| 20 | 15:10 | Samir | Separate migration parity from the independent seven-KPI checks. Pass to **Omar**. |
| 21 | 16:15 | Omar | Explain the PBIX submission and the PBIP development source. |
| 22 | 16:55 | Omar | Introduce the four pictured colleagues and recognize Abdelrahman for SQL and warehouse design and Samir for Power BI and DAX. State Omar’s end-to-end leadership role. Pass to **Ola**. |
| 23 | 17:55 | Ola | Read the live website chart, then compare the two horizons. Explain historical MAPE and the 24-month warm-up. |
| 24 | 18:55 | Ola | Read across each row from verified signal to department, proposed action and monitoring KPI. Pass to **Omar**. |
| 25 | 20:00 | Omar | Connect the proposed service, sourcing, pricing and planning actions to their underlying evidence. Thank the audience and invite questions. |

## Defense questions



**Why can the two largest supplier percentages appear to add to 99.99%?** The report calculates the pair before rounding and returns 99.98%. The individually displayed values are rounded separately.

**What does the stock-group correction do?** The item/group bridge filters the item dimension through the StockItemID relationship. The item selection then reaches the facts. Mugs falls entirely inside Novelty Items in this full-period comparison, so the union bills 34,880,309.65 once across 91 distinct items.

**Why are there 27 engine tables?** The count includes the 20 other tables plus six local automatic date tables and one date template. The six transactional fact tables and the disconnected Model Measures table are part of the 20.

**Which result is independent?** Seven selected financial and fulfillment KPIs matched CSV calculations. The 213 comparisons establish parity for the 71 measures across the three tested contexts.

**Can the warehouse be rebuilt from scratch?** The tested release used the restored warehouse. The owner refreshed the local trial, then both formats reopened and matched the release evidence. A fresh source-to-Bronze-to-report build remains untested.


**What verifies the picking rankings?** The executed Python notebook reads the source order lines and matches the nine published EDA item rows. The operator reported executing Q2. Its supplied images and CSV show Q3. Use the notebook as the fulfillment exhibit.

**Why use a full outer join in Q6?** Grouping by line ID first exposes duplicate keys. The join keeps keys present on only one side, so the reconciliation can count them. The operator’s ten checks matched. Independent source CSV arithmetic also matched invoice count, billed net and profit.


**What does the forecast establish?** Meridian tested four simple rules over 41 observed months. After 24 months of history, the 3- and 12-month averages both showed 6.1% one-month MAPE against 9.0% for repeating last month. At three months the last-month rule led with 6.3%. The two horizons score 17 and 15 months respectively. The site selects by mean absolute error in currency and displays MAPE separately. Its published analysis ends in May 2016 and provides a historical benchmark for a proposed planning pilot.

## Room rehearsal

Start slide 1 on the classroom laptop and watch the marker travel from the order record through the six stages. On slide 5, pause for the warehouse marker. Advance 8–9 for the genuine Model View zoom and 12–13 for the 96.13% Morph and executive spotlight. Read the forecast chart and decisions grid from the back row. On slide 4, allow both reconciliation results to appear before explaining the missing opening balances. After the four proposals on slide 24, hand back to Omar for the project conclusion and discussion.
