select
    COUNT(*) AS TotalTables
FROM sys.tables;

select * from sales.Orders
---------
SELECT
    temporal_type_desc,
    COUNT(*) AS TableCount
FROM sys.tables
GROUP BY temporal_type_desc;
---------
SELECT
    SCHEMA_NAME(schema_id) AS SchemaName,
    name AS TableName
FROM sys.tables
WHERE temporal_type = 1
ORDER BY SchemaName, TableName;

-----------

SELECT
    SCHEMA_NAME(c.schema_id) AS CurrentSchema,
    c.name AS CurrentTable,
    SCHEMA_NAME(h.schema_id) AS HistorySchema,
    h.name AS HistoryTable
FROM sys.tables AS c
JOIN sys.tables AS h
    ON c.history_table_id = h.object_id
WHERE c.temporal_type = 2
ORDER BY CurrentTable;

select * from sales.Orders
select * from sales.OrderLines
