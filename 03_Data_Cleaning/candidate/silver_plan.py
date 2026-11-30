"""Schema-controlled, parameterized INSERT planning only. Never executes SQL.

Future execution requires an approved isolated target, empty pre-created tables,
FK-ordered loads in one transaction, row-count reconciliation and rollback on
any error. No DROP, DELETE, REPLACE, inferred DDL, or automatic schema changes.
"""
from decimal import Decimal, localcontext
import datetime as dt
import math
import re
import numbers
import pandas as pd
from corrections import require_key, require_foreign_key


def sql_value(value, column):
    name, kind = column["name"], column["type"].lower()
    if isinstance(value, Decimal) and not value.is_finite():
        raise ValueError(f"{name}: non-finite Decimal is invalid, not SQL NULL")
    if pd.isna(value):
        if not column["nullable"]:
            raise ValueError(f"NULL in {name}")
        return None
    if kind in ("decimal", "numeric", "money", "smallmoney"):
        if not isinstance(value, Decimal) or not value.is_finite():
            raise ValueError(f"{name} must be an exact finite Decimal")
        precision, scale = column["precision"], column["scale"]
        with localcontext() as context:
            context.prec = max(50, precision + 5)
            if value != value.quantize(Decimal(1).scaleb(-scale)) or abs(value) >= Decimal(10) ** (precision-scale):
                raise ValueError(f"{name} exceeds DECIMAL({precision},{scale})")
        return value
    if kind in ("int", "bigint", "smallint", "tinyint", "bit"):
        if not (isinstance(value, (numbers.Integral, bool)) or pd.api.types.is_bool(value)):
            raise ValueError(f"{name} must be an integer; no implicit rounding")
        lower, upper = {"int":(-2**31,2**31-1), "bigint":(-2**63,2**63-1),
                        "smallint":(-32768,32767), "tinyint":(0,255), "bit":(0,1)}[kind]
        if not lower <= value <= upper:
            raise ValueError(f"{name} integer overflow")
        return int(value)
    if kind in ("nvarchar", "varchar", "nchar", "char"):
        if not isinstance(value, str):
            raise ValueError(f"{name} must be text")
        # sys.columns max_length is bytes, including UTF-16 code units.
        length = len(value.encode("utf-16-le")) if kind.startswith("n") else len(value.encode("ascii"))
        if column["max_length"] != -1 and length > column["max_length"]:
            raise ValueError(f"{name} exceeds SQL text length")
        return value
    if kind in ("date", "datetime2"):
        if kind == "datetime2" and isinstance(value, str):
            match = re.fullmatch(r"\d{4}-\d{2}-\d{2}T\d{2}:\d{2}:\d{2}(?:\.(\d{1,7}))?", value)
            if not match:
                raise ValueError(f"{name} must be timezone-free SQL datetime2 ISO text")
            dt.datetime.fromisoformat(value)  # validate calendar/time; return ORIGINAL precision below
            if len((match.group(1) or '').rstrip('0')) > column['scale']:
                raise ValueError(f"{name} would lose timestamp precision")
            return value  # supports temporal sentinel year 9999 without nanosecond overflow
        if not isinstance(value, (dt.date, dt.datetime, pd.Timestamp)):
            raise ValueError(f"{name} must be a validated date/datetime")
        stamp = pd.Timestamp(value)
        if stamp.tzinfo is not None:
            raise ValueError(f"{name} cannot silently lose timezone")
        if kind == "date":
            if stamp != stamp.normalize():
                raise ValueError(f"{name} would lose time")
            return stamp.date().isoformat()
        scale = column["scale"]
        if (stamp.microsecond * 1000 + stamp.nanosecond) % (10 ** (9-scale)):
            raise ValueError(f"{name} would lose timestamp precision")
        # Bind ISO text, not Python datetime which loses datetime2(7)'s last digit.
        return stamp.isoformat()
    if kind in ("float", "real"):
        if not isinstance(value, numbers.Real) or not math.isfinite(value):
            raise ValueError(f"{name} must be finite numeric")
        return float(value)
    raise ValueError(f"Unsupported SQL type {kind}: explicit contract required")


def prepare_insert(table, frame, columns, primary_key, existing_rows=0, foreign_keys=()):
    """Build a dry-run batch only; caller supplies metadata read from the target.

    foreign_keys: (column, parent_frame, parent_key) tuples from approved schema.
    Missing deployed relationships must not be treated as proven integrity.
    """
    if not re.fullmatch(r"[A-Za-z][A-Za-z0-9_]*", table):
        raise ValueError("Unsafe table name")
    if existing_rows != 0:
        raise ValueError("Target is not empty: no append, overwrite or reload allowed")
    names = [column["name"] for column in columns]
    keys = [primary_key] if isinstance(primary_key, str) else list(primary_key or [])
    if not keys or not set(keys).issubset(names):
        raise ValueError("Explicit primary-key columns required")
    if len(names) != len(set(names)) or set(frame.columns) != set(names) or frame.columns.duplicated().any():
        raise ValueError("Schema drift: missing, extra or duplicate columns")
    require_key(frame, primary_key)
    if frame.duplicated().any():
        raise ValueError("Duplicate rows")
    for column, parent, parent_key in foreign_keys:
        require_foreign_key(frame, column, parent, parent_key)
    if any(not re.fullmatch(r"[A-Za-z][A-Za-z0-9_]*", name) for name in names):
        raise ValueError("Unsafe column name")
    rows = [tuple(sql_value(value, column) for value, column in zip(row, columns))
            for row in frame[names].itertuples(index=False, name=None)]
    sql = f"INSERT INTO [silver].[{table}] (" + ",".join(f"[{name}]" for name in names) + ") VALUES (" + ",".join("?" for _ in names) + ")"
    return sql, rows


def execute_load(*args, **kwargs):
    raise RuntimeError("Database writes disabled. Approve a transactional isolated load separately.")
