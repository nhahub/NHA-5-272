# Report navigation and interface

Open `08_Power_BI/Supply Chain.pbix` in Power BI Desktop to use the saved import. Open Main Page and select the analytical section. Check the active filters before reading totals. Refresh uses OMAR\SQLEXPRESS / SupplyChainWarehouse. For another instance, choose Change Source in Data source settings and authenticate locally.

- **Main Page** — Use the landing page to enter the report.
- **1. Executive Overview** — Review performance across the business before investigating an exception.
- **2. Services And Access** — Compare ordered and picked units. Fill rate uses picked ÷ ordered units.
- **3. On-Time Delivery** — Inspect late invoices within the observable population. Missing delivery evidence must stay outside the on-time denominator.
- **4. Sourcing & Suppliers** — Compare expected ordered and received values. These are purchasing estimates, not cash payments.
- **5. Inventory And Capital** — Read current stock separately from historical movements. Snapshot stock value uses item cost.
- **6. Margin And Pricing** — Compare billed value, recorded line profit, and losses. Margin uses recorded profit divided by billed net.
- **7. Money And Collection** — Inspect customer ledger activity and open balances. Signed ledger postings do not directly measure cash flow.

The original PBIX contains the authoritative page layouts, bookmarks, custom visuals and local graphical resources. Test navigation, slicer reset and tooltip readability in Desktop before the presentation.


## Page layout index

![Page layout index](Report_Wireframes.png)

Outlines identify saved visual rectangles. Teal marks cards, brown marks slicers and lavender marks buttons. These are schematic positions, not runtime screenshots.
