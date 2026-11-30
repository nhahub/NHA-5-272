# Historical isolated restore plan

This document records the earlier audit-copy procedure. The active report uses `OMAR\SQLEXPRESS` and database `SupplyChainWarehouse`.

## Current decision boundary

Read preflight report (local archived evidence) and evidence (local archived evidence). Metadata inspection and VERIFYONLY passed. **No database restore, creation, ETL or persistent database change was executed.** Original WideWorldImporters and WideWorldImportersDW remain protected. The 20-table proposal is not team-approved and Gold is not validated.

## Reviewed restore specification

- Backup: `E:\DEPI\_Incoming\Ahmed_SupplyChain\extracted\Smart Supply Chain Intelligence & Analytics Platform\supply chain analysis\data\final\SupplyChainWarehouse` (extensionless final full backup).
- SHA-256: `0bc88ec290a8206c3177eb6686e4658faa1ab7e83fe32cdbb69d4a00c23d7d10`; size 451,608,576 bytes.
- Backup set FILE=1, source database SupplyChainWarehouse, SQL major 16.
- Target instance OMAR\SQLEXPRESS, SQL 17 Express.
- New database WWI_Ahmed_Audit. WWI_Unified_Candidate remains a separate future implementation target; neither is created now.
- Logical SupplyChainWarehouse -> `C:\Program Files\Microsoft SQL Server\MSSQL17.SQLEXPRESS\MSSQL\DATA\WWI_Ahmed_Audit.mdf`.
- Logical SupplyChainWarehouse_log -> `C:\Program Files\Microsoft SQL Server\MSSQL17.SQLEXPRESS\MSSQL\DATA\WWI_Ahmed_Audit_log.ldf`.
- Allocated data/log 648 MiB each; 1,296 MiB total. C: free 126.91 GiB at preflight.

The [prepared SQL script](RESTORE_WWI_Ahmed_Audit.sql.reference) contains the explicit MOVE clauses, FILE=1, RECOVERY and STOP_ON_ERROR; no REPLACE. Its first guard defaults @ExecutionApproved to 0. It also checks server identity, transaction state, database/file collisions and SQL visibility. Do not execute a selected restore fragment that bypasses guards. The script was not parsed/executed on the server; static review only.

## Before a separately approved execution

1. Obtain explicit approval for this exact target/backup. Do not interpret preflight approval as restore approval.
2. Recalculate SHA-256 and recheck headers/file list, service identity, capacity and destination absence. Check both sys.master_files and physical paths; concurrent changes can invalidate today's checks.
3. Confirm destination permissions. Windows ACL inspection was denied in preflight; SQL sees the parent and VERIFYONLY passes, but file creation has not been tested. Do not change permissions without separate authorization if a problem emerges.
4. Review the complete single batch, then enable its approval flag only after approval. Run outside a transaction on master. Do not run inherited create/drop/load scripts.
5. Stop on error and record messages. Do not automatically retry, drop a partially restored database, delete files or use overwrite options. A successful restore may upgrade the restored copy's internal format; preserve the original backup.

## Verification after a future approved restore

These are future tests, NOT RUN in Phase 2. Keep the audit copy unchanged by ETL and use explicit database qualification for read queries. Do not enable TRUSTWORTHY, restore owner privileges, enable broker processing or execute untrusted procedures merely to make code run.

| Gate | Read/validation work | Acceptance criterion |
|---|---|---|
| Identity and isolation | Inspect sys.databases/sys.master_files, state, compatibility and physical files; recheck source IDs/paths | WWI_Ahmed_Audit online at the two approved paths; existing source databases remain unaffected |
| Physical/logical integrity | Run approved DBCC CHECKDB on the audit copy without any REPAIR option; record edition-specific persisted features and restored security/options | No consistency errors; feature/permission exceptions reported, not bypassed |
| Actual layer inventory | Read sys.schemas/tables/views/columns/types, PK/FK/index definitions and view SQL | Compare actual counts with 48 Bronze/31 Silver/18 Gold static definitions; explain all differences rather than force counts |
| Bronze source reconciliation | SELECT counts, PK completeness/uniqueness, NULLs and values by key against the original source; retain exact decimals/date precision | Selected current-table scope matches or every snapshot/source difference is evidenced; no row-position matching; history uses business key plus validity interval |
| Silver rules and contract | Compare canonical source values, dropped/added columns and documented transformations; inspect actual SQL precision/scale/NULLs/constraints | Only approved changes, no silent monetary conversion or dropped constraints; row/NULL differences explained; unresolved inventory remains flagged |
| Gold grain/cardinality | SELECT each view with explicit columns; compare rows/distinct grain keys, orphan counts and sums before/after joins | No unexplained row loss or multiplication; all 18 definitions checked if retained, deferred views labelled outside candidate scope |
| Metric reconciliation | Reconcile net/gross/tax/profit, native/converted units, observed delivery denominator, backorder demand and current balances | Independent reference totals match approved definitions; do not count service flags per invoice line or infer historical inventory |
| Team gate | Present evidence and six-member cleaning comparison | Unified scope/rules accepted explicitly before implementation publication; no automatic Gold or Power BI approval |

Do not treat 'view SELECT succeeded' as proof of grain or financial correctness. Reconcile EDA's Bronze/Python path separately from actual Silver/Gold. Exact DDL and object inspection must precede metric queries because the deployed backup may differ from archived scripts.

References: [Microsoft VERIFYONLY](https://learn.microsoft.com/en-us/sql/t-sql/statements/restore-statements-verifyonly-transact-sql?view=sql-server-ver17), [restore to new paths and permissions](https://learn.microsoft.com/en-us/sql/relational-databases/backup-restore/restore-files-to-a-new-location-sql-server?view=sql-server-ver17), [SQL 2025 Express limits](https://learn.microsoft.com/en-us/sql/sql-server/editions-and-components-of-sql-server-2025?view=sql-server-ver17).
