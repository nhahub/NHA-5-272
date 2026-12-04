# Candidate cleaning pipeline

Ahmed’s 14 guarded notebooks transform demand, fulfillment, purchasing, party and stock data into 31 Silver outputs. The isolated ETL test produced 18 Gold views. Omar’s [individual cleaning notebook](../01_Full_Data_Cleaning.ipynb) provides an independent comparison using the 16 source CSVs.

## Transformation and validation

- All **14 components / 31 Silver outputs** passed typed SQL loading and complete key-ordered value/hash reconciliation, including NULLs, Decimal precision, temporal sentinels and composite keys.
- **80 applicable foreign keys** were created WITH CHECK and verified enabled/trusted. The 18 relationships outside the projection remain outside this test's claim.
- All **18 candidate Gold views** executed with expected row counts and unique, non-null grain keys. Twelve source/financial reconciliations passed. Matching arithmetic does not approve business definitions.
- The eight extra invoice fields were loaded as keyed evidence for all **70,510 invoices**; the canonical source information is retained.
- All 14 transformations were replayed from unchanged inputs; all 31 outputs matched. Identical reload requests were verified as no-ops, not appended or replaced. This is not an incremental production ETL implementation.

The invoice contract retains the canonical 35-column frame. It creates a 27-column Silver-compatible projection and preserves the other eight fields separately with InvoiceID. Exact Decimal amounts, fractional-second datetime values and composite keys are covered by the component checks. Negative line profit, missing picker and backorder values, and the stock reconciliation discrepancies remain visible.

The isolated candidate run used a separate test database. The notebook stop cells and general-purpose Silver write guards remain in place. [Component validation](tests/component_validation.json) · [Recorded ETL results](tests/etl_test_result.json) · [Project test plan](../../07_Testing_and_Validation/TEST_PLAN_AND_RESULTS.md)
