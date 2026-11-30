/*========================================================
  Project: Supply Chain Data Analytics
  Phase: Data Profiling
  Module: Structural Profiling
  Purpose: Verify the active database
========================================================*/

SELECT
    DB_NAME() AS CurrentDatabase;




/*========================================================
  Section 1: Table Inventory
  Purpose: Identify tables and their row counts
========================================================*/

SELECT
    s.name AS SchemaName,
    t.name AS TableName,
    SUM(p.rows) AS TotalRows
FROM sys.tables AS t
INNER JOIN sys.schemas AS s
    ON t.schema_id = s.schema_id
INNER JOIN sys.partitions AS p
    ON t.object_id = p.object_id
WHERE p.index_id IN (0, 1)
GROUP BY
    s.name,
    t.name
ORDER BY
    TotalRows DESC;



/*========================================================
  Section 2: Column Inventory
  Purpose: Inspect column names, data types, and nullability
========================================================*/

SELECT
    s.name AS SchemaName,
    t.name AS TableName,
    c.column_id AS ColumnPosition,
    c.name AS ColumnName,
    ty.name AS DataType,
    c.max_length AS MaxLengthBytes,
    c.precision AS NumericPrecision,
    c.scale AS NumericScale,
    c.is_nullable AS IsNullable,
    c.is_identity AS IsIdentity
FROM sys.tables AS t
INNER JOIN sys.schemas AS s
    ON t.schema_id = s.schema_id
INNER JOIN sys.columns AS c
    ON t.object_id = c.object_id
INNER JOIN sys.types AS ty
    ON c.user_type_id = ty.user_type_id
ORDER BY
    s.name,
    t.name,
    c.column_id;




/*========================================================
  Section 3: Primary Key Inventory
  Purpose: Identify primary keys and their columns
========================================================*/

SELECT
    s.name AS SchemaName,
    t.name AS TableName,
    kc.name AS PrimaryKeyName,
    c.name AS ColumnName,
    ic.key_ordinal AS KeyPosition
FROM sys.key_constraints AS kc
INNER JOIN sys.tables AS t
    ON kc.parent_object_id = t.object_id
INNER JOIN sys.schemas AS s
    ON t.schema_id = s.schema_id
INNER JOIN sys.index_columns AS ic
    ON kc.parent_object_id = ic.object_id
    AND kc.unique_index_id = ic.index_id
INNER JOIN sys.columns AS c
    ON ic.object_id = c.object_id
    AND ic.column_id = c.column_id
WHERE kc.type = 'PK'
ORDER BY
    s.name,
    t.name,
    ic.key_ordinal;




/*========================================================
  Section 4: Foreign Key Inventory
  Purpose: Identify relationships between tables
========================================================*/

SELECT
    fk.name AS ForeignKeyName,

    ps.name AS ParentSchema,
    pt.name AS ParentTable,
    pc.name AS ParentColumn,

    rs.name AS ReferencedSchema,
    rt.name AS ReferencedTable,
    rc.name AS ReferencedColumn,

    fkc.constraint_column_id AS ColumnPosition
FROM sys.foreign_keys AS fk
INNER JOIN sys.foreign_key_columns AS fkc
    ON fk.object_id = fkc.constraint_object_id
INNER JOIN sys.tables AS pt
    ON fkc.parent_object_id = pt.object_id
INNER JOIN sys.schemas AS ps
    ON pt.schema_id = ps.schema_id
INNER JOIN sys.columns AS pc
    ON fkc.parent_object_id = pc.object_id
    AND fkc.parent_column_id = pc.column_id
INNER JOIN sys.tables AS rt
    ON fkc.referenced_object_id = rt.object_id
INNER JOIN sys.schemas AS rs
    ON rt.schema_id = rs.schema_id
INNER JOIN sys.columns AS rc
    ON fkc.referenced_object_id = rc.object_id
    AND fkc.referenced_column_id = rc.column_id
ORDER BY
    ParentSchema,
    ParentTable,
    ForeignKeyName,
    ColumnPosition;




/*========================================================
  Section 5: View Inventory
  Purpose: Identify available database views
========================================================*/

SELECT
    s.name AS SchemaName,
    v.name AS ViewName,
    v.create_date AS CreatedDate,
    v.modify_date AS LastModifiedDate
FROM sys.views AS v
INNER JOIN sys.schemas AS s
    ON v.schema_id = s.schema_id
ORDER BY
    s.name,
    v.name;
