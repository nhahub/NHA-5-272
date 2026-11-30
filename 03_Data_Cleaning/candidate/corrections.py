"""Focused repairs to Ahmed's transformations. No I/O and no source mutation."""
from decimal import Decimal
import pandas as pd


def require_key(frame, key):
    columns = [key] if isinstance(key, str) else list(key)
    if not columns or len(columns) != len(set(columns)):
        raise ValueError("An explicit, non-repeated primary key is required")
    if frame[columns].isna().any().any() or frame.duplicated(columns).any():
        raise ValueError(f"Missing or duplicate primary key: {key}")


def require_foreign_key(frame, column, parent, parent_key):
    require_key(parent, parent_key)
    missing = frame[column].notna() & ~frame[column].isin(parent[parent_key])
    if missing.any():
        raise ValueError(f"{column}: {int(missing.sum())} orphan references")


def require_decimals(series):
    """Reject floats rather than pretending their original precision is recoverable."""
    for value in series:
        if isinstance(value, Decimal) and not value.is_finite():
            raise ValueError(f"{series.name}: non-finite Decimal is invalid")
        if value is None or value is pd.NA:
            continue
        if not isinstance(value, Decimal) or not value.is_finite():
            raise ValueError(f"{series.name}: expected finite Decimal, got {type(value).__name__}")


def validate_customers(customers, buying_groups):
    require_key(customers, "CustomerID")
    require_foreign_key(customers, "BillToCustomerID", customers, "CustomerID")
    require_foreign_key(customers, "BuyingGroupID", buying_groups, "BuyingGroupID")


def reconcile_supplier_invoices(purchase_orders, supplier_transactions):
    """Return headers and separate match evidence; unknown amounts remain unknown.

    Multiple supplier invoices may belong to one PO. A partly missing group is
    unknown, not the sum of just its known lines. Unlinked invoice transactions
    are retained in evidence; an invalid non-NULL FK stops the calculation.
    """
    require_key(purchase_orders, "PurchaseOrderID")
    require_key(supplier_transactions, "SupplierTransactionID")
    require_decimals(purchase_orders["ReceivedValueNet"])
    invoices = supplier_transactions.loc[
        supplier_transactions["TransactionTypeID"].eq(5),
        ["SupplierTransactionID", "PurchaseOrderID", "SupplierID", "AmountExcludingTax"],
    ].copy()
    require_decimals(invoices["AmountExcludingTax"])
    require_foreign_key(invoices, "PurchaseOrderID", purchase_orders, "PurchaseOrderID")
    linked = invoices[invoices["PurchaseOrderID"].notna()].copy()
    linked = linked.merge(purchase_orders[["PurchaseOrderID", "SupplierID"]],
                          on="PurchaseOrderID", validate="many_to_one", suffixes=("", "_header"))
    if (linked["SupplierID"].isna() | linked["SupplierID_header"].isna()
            | linked["SupplierID"].ne(linked["SupplierID_header"])).any():
        raise ValueError("Supplier invoice supplier differs from purchase-order supplier")
    totals = []
    for order_id, group in linked.groupby("PurchaseOrderID", sort=True):
        amount = group["AmountExcludingTax"]
        known = amount.notna().all()
        value = sum(amount, Decimal(0)) if known else None
        status = "MISSING_AMOUNT" if not known else ("ACTUAL_ZERO" if value == 0 else "MATCHED")
        totals.append((order_id, value, status, len(group)))
    summary = pd.DataFrame(totals, columns=["PurchaseOrderID", "InvoicedNet", "InvoiceMatchStatus", "InvoiceCount"])
    result = purchase_orders.drop(columns=["InvoicedNet", "PriceVarianceNet"], errors="ignore").copy()
    # map avoids row/order changes and keeps an empty ledger valid.
    amounts = dict(zip(summary["PurchaseOrderID"], summary["InvoicedNet"]))
    result["InvoicedNet"] = pd.Series([amounts.get(key) for key in result["PurchaseOrderID"]],
                                     index=result.index, dtype=object)
    result["PriceVarianceNet"] = pd.Series([
        None if pd.isna(received) or pd.isna(billed) else received - billed
        for received, billed in zip(result["ReceivedValueNet"], result["InvoicedNet"])
    ], index=result.index, dtype=object)
    evidence = purchase_orders[["PurchaseOrderID"]].merge(summary, how="left", on="PurchaseOrderID", validate="one_to_one")
    evidence["InvoiceMatchStatus"] = evidence["InvoiceMatchStatus"].fillna("UNMATCHED")
    unlinked = invoices[invoices["PurchaseOrderID"].isna()].copy()
    return result, evidence, unlinked


def invoice_line_amounts(invoice_lines):
    require_key(invoice_lines, "InvoiceLineID")
    for column in ["UnitPrice", "TaxRate", "TaxAmount", "LineProfit", "ExtendedPrice"]:
        require_decimals(invoice_lines[column])
    result = invoice_lines.copy()
    result["BilledNet"] = result["ExtendedPrice"] - result["TaxAmount"]
    result["BilledGross"] = result["ExtendedPrice"]
    result["IsLossLine"] = result["LineProfit"] < 0
    return result
