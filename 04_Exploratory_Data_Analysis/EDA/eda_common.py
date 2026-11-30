"""
Shared analytic layer for the EDA notebooks.

Every notebook in EDA/notebooks starts with the same two lines:

    import eda_common as eda
    d = eda.load()

`load()` reads the bronze tables once and applies candidate transformations that must be reconciled with Silver and Gold. Nothing here writes to the database: bronze stays
read-only and every derived column exists only in memory.

Window: 2013-01-01 .. 2016-05-31, with May 2016 censored (flagged, never dropped).
"""

import sys
from pathlib import Path

import pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

# ---------------------------------------------------------------- paths

HERE = Path(__file__).resolve().parent
OOB = HERE.parent.parent / "06_ETL_and_Data_Warehouse" / "source" / "OOB"

if str(OOB) not in sys.path:
    sys.path.insert(0, str(OOB))

from define_tables import Tables  # noqa: E402

FIGURES = HERE / "figures"
TABLES = HERE / "tables"

WINDOW_START = pd.Timestamp("2013-01-01")
WINDOW_END = pd.Timestamp("2016-05-31")
# Every month in the window is complete - the data runs to the last day of May 2016.
# What is missing is the outcome of the newest documents: an order placed in the final
# weeks may still be open, unbilled or undelivered purely because the extract stops.
OUTCOME_CENSOR_START = pd.Timestamp("2016-05-01")

# Movement type codes, named once so no notebook hard-codes a bare number
SALE_ISSUE = 10
PURCHASE_RECEIPT = 11
STOCKTAKE_ADJUSTMENT = 12
SUPPLIER_INVOICE = 5

INK = "#1d2b3a"
GRID = "#dfe6ee"
PALETTE = ["#14507e", "#12857a", "#a8641b", "#b23a5b", "#7a4fb5", "#56657a"]


def style():
    """One matplotlib look for every EDA figure."""
    plt.rcParams.update({
        "figure.dpi": 110,
        "savefig.dpi": 150,
        "axes.edgecolor": GRID,
        "axes.labelcolor": INK,
        "text.color": INK,
        "xtick.color": INK,
        "ytick.color": INK,
        "axes.grid": True,
        "grid.color": GRID,
        "grid.linewidth": .7,
        "axes.axisbelow": True,
        "font.size": 9,
        "axes.titlesize": 11,
        "axes.titleweight": "bold",
        "legend.frameon": False,
        "axes.spines.top": False,
        "axes.spines.right": False,
    })


def save_fig(fig, name, title=None):
    """Title, save and close in one call so no figure is left dangling."""
    if title:
        fig.suptitle(title, fontsize=11, fontweight="bold")
    path = FIGURES / f"{name}.png"
    fig.tight_layout()
    fig.savefig(path, bbox_inches="tight")
    plt.close(fig)
    print("figure ->", path.name)
    return path


def save_table(df, name, index=False):
    """Write an aggregate to EDA/tables so findings can be quoted without a rerun."""
    path = TABLES / f"{name}.csv"
    df.to_csv(path, index=index)
    print("table  ->", path.name)
    return path


def month(df, column):
    """First day of month, as a real timestamp, from a datetime column."""
    return pd.to_datetime(df[column]).dt.to_period("M").dt.to_timestamp()


def pct(part, whole):
    return float(round(100 * part / whole, 2))


# ---------------------------------------------------------------- the loader

class Frames:
    """Bronze tables turned into the analytic frames the EDA notebooks use."""

    def __init__(self):
        style()
        t = Tables()
        self.raw = t
        # Small dimensions first: the fact builders below name rows through them
        self.transaction_types = t.transaction_types[["TransactionTypeID", "TransactionTypeName"]]
        self.stock_groups = t.stock_groups[["StockGroupID", "StockGroupName"]]
        self.customer_categories = t.customer_categories[["CustomerCategoryID", "CustomerCategoryName"]]
        self.orders = self._orders(t)
        self.order_lines = self._order_lines(t)
        self.invoices = self._invoices(t)
        self.invoice_lines = self._invoice_lines(t)
        self.items = self._items(t)
        self.holdings = self._holdings(t)
        self.ledger = self._ledger(t)
        self.item_groups = self._item_groups(t)
        self.purchase_orders = self._purchase_orders(t)
        self.purchase_lines = self._purchase_lines(t)
        self.customers = self._customers(t)
        self.suppliers = self._suppliers(t)
        self.people = t.people
        self.supplier_transactions = t.supplier_transactions
        self.summary()

    # ---- demand -------------------------------------------------------

    def _orders(self, t):
        df = t.orders.copy()
        df["OrderDate"] = pd.to_datetime(df["OrderDate"])
        df["ExpectedDeliveryDate"] = pd.to_datetime(df["ExpectedDeliveryDate"])
        df["BackorderOrderID"] = df["BackorderOrderID"].astype("Int64")
        df["IsOpenDemand"] = df["PickingCompletedWhen"].isna()
        df["RaisedBackorder"] = df["BackorderOrderID"].notna()
        df["PickerMissing"] = df["PickedByPersonID"].isna()
        df["PromiseBeyondWindow"] = df["ExpectedDeliveryDate"] > WINDOW_END
        df["OrderMonth"] = df["OrderDate"].dt.to_period("M").dt.to_timestamp()
        df["OrderWeekday"] = df["OrderDate"].dt.day_name()
        return df

    def _order_lines(self, t):
        df = t.order_lines.copy()
        df["UnmetUnits"] = df["Quantity"] - df["PickedQuantity"]
        df["LineValueNet"] = df["Quantity"] * df["UnitPrice"]
        df["LineValueGross"] = df["LineValueNet"] * (1 + df["TaxRate"] / 100)
        df["FillRate"] = df["PickedQuantity"] / df["Quantity"]
        df["IsUnmet"] = df["UnmetUnits"] > 0
        df["IsFullPick"] = df["PickedQuantity"] == df["Quantity"]
        df["IsPartialPick"] = (df["PickedQuantity"] > 0) & (df["PickedQuantity"] < df["Quantity"])
        ctx = self.orders[["OrderID", "CustomerID", "OrderDate", "ExpectedDeliveryDate"]]
        df = df.merge(ctx, on="OrderID", how="left", validate="many_to_one")
        df["OrderMonth"] = df["OrderDate"].dt.to_period("M").dt.to_timestamp()
        master = t.stock_items[["StockItemID", "UnitPrice"]].rename(
            columns={"UnitPrice": "MasterUnitPrice"})
        df = df.merge(master, on="StockItemID", how="left", validate="many_to_one")
        df["PromotionalPriceFlag"] = df["UnitPrice"] < df["MasterUnitPrice"]
        df["PromotionalValueGiven"] = (df["MasterUnitPrice"] - df["UnitPrice"]) * df["Quantity"]
        cost = t.stock_item_holdings[["StockItemID", "LastCostPrice"]]
        df = df.merge(cost, on="StockItemID", how="left", validate="many_to_one")
        df["UnmetRevenueNet"] = df["UnmetUnits"] * df["UnitPrice"]
        df["UnmetMarginEstimate"] = df["UnmetUnits"] * (df["UnitPrice"] - df["LastCostPrice"])
        return df

    # ---- fulfilment ---------------------------------------------------

    def _invoices(self, t):
        df = t.invoices.copy()
        df["InvoiceDate"] = pd.to_datetime(df["InvoiceDate"])
        df["ConfirmedDeliveryTime"] = pd.to_datetime(df["ConfirmedDeliveryTime"])
        ctx = self.orders[["OrderID", "OrderDate", "ExpectedDeliveryDate"]]
        df = df.merge(ctx, on="OrderID", how="left", validate="one_to_one")
        df["ConfirmedDeliveryDate"] = pd.to_datetime(df["ConfirmedDeliveryTime"].dt.date)
        df["LateDays"] = (df["ConfirmedDeliveryDate"] - df["ExpectedDeliveryDate"]).dt.days
        df["DeliveryNotObservable"] = df["ConfirmedDeliveryTime"].isna()
        df["IsOnTime"] = df["LateDays"] <= 0
        df["IsLate"] = df["LateDays"] > 0
        df["OrderToInvoiceDays"] = (df["InvoiceDate"] - df["OrderDate"]).dt.days
        df["IsBilledToGroupHead"] = df["CustomerID"] != df["BillToCustomerID"]
        df["InvoiceMonth"] = df["InvoiceDate"].dt.to_period("M").dt.to_timestamp()
        return df

    def _invoice_lines(self, t):
        df = t.invoice_lines.copy()
        df["BilledGross"] = df["ExtendedPrice"]
        df["BilledNet"] = df["ExtendedPrice"] - df["TaxAmount"]
        df["IsLossLine"] = df["LineProfit"] < 0
        # InvoiceLines has no OrderID in Standard edition: it reaches the order through its header,
        # and the header already carries the cleaned delivery measurement
        ctx = self.invoices[["InvoiceID", "OrderID", "CustomerID", "InvoiceDate",
                             "ConfirmedDeliveryDate", "ExpectedDeliveryDate", "LateDays",
                             "DeliveryNotObservable"]]
        df = df.merge(ctx, on="InvoiceID", how="left", validate="many_to_one")
        df["IsLate"] = df["LateDays"] > 0
        df["InvoiceMonth"] = df["InvoiceDate"].dt.to_period("M").dt.to_timestamp()
        master = t.stock_items[["StockItemID", "UnitPrice"]].rename(
            columns={"UnitPrice": "MasterUnitPrice"})
        df = df.merge(master, on="StockItemID", how="left", validate="many_to_one")
        df["DiscountVsMaster"] = df["MasterUnitPrice"] - df["UnitPrice"]
        return df

    # ---- stock --------------------------------------------------------

    def _items(self, t):
        import json
        df = t.stock_items.copy()
        custom = df["CustomFields"].apply(json.loads)
        df["CountryOfManufacture"] = custom.str["CountryOfManufacture"]
        df["TagCount"] = df["Tags"].apply(json.loads).str.len()
        return df

    def _holdings(self, t):
        df = t.stock_item_holdings.copy()
        df["SnapshotDate"] = WINDOW_END
        keep = ["StockItemID", "StockItemName", "UnitPrice", "QuantityPerOuter",
                "IsChillerStock", "RecommendedRetailPrice", "Brand", "LeadTimeDays",
                "SupplierID", "TypicalWeightPerUnit"]
        df = df.merge(t.stock_items[keep], on="StockItemID", how="left", validate="one_to_one")
        df["StockValueAtCost"] = df["QuantityOnHand"] * df["LastCostPrice"]
        df["StockValueAtRetail"] = df["QuantityOnHand"] * df["UnitPrice"]
        df["UnitMargin"] = df["UnitPrice"] - df["LastCostPrice"]
        df["IsNegativeMarginItem"] = df["UnitMargin"] < 0
        df["UnitsOverTarget"] = df["QuantityOnHand"] - df["TargetStockLevel"]
        df["MultipleOfTarget"] = df["QuantityOnHand"] / df["TargetStockLevel"]
        df["AtOrBelowReorderLevel"] = df["QuantityOnHand"] <= df["ReorderLevel"]
        df["ThresholdsUsable"] = df["MultipleOfTarget"] <= 100
        df["StocktakeVariance"] = df["QuantityOnHand"] - df["LastStocktakeQuantity"]
        df["BinAisle"] = df["BinLocation"].str.split("-").str[0]
        df["ItemsInBin"] = df.groupby("BinLocation")["StockItemID"].transform("size")
        df["IsSharedBin"] = df["ItemsInBin"] > 1
        df["IsChillerAisle"] = df["BinAisle"] == "CH"
        return df

    def _ledger(self, t):
        df = t.stock_item_transactions.copy()
        df["TransactionOccurredWhen"] = pd.to_datetime(df["TransactionOccurredWhen"])
        df["TransactionDate"] = df["TransactionOccurredWhen"].dt.normalize()
        df = df.merge(self.transaction_types, on="TransactionTypeID",
                      how="left", validate="many_to_one")
        df["MovementDirection"] = df["Quantity"].apply(
            lambda q: "Outbound" if q < 0 else ("Inbound" if q > 0 else "Neutral"))
        df["AbsoluteQuantity"] = df["Quantity"].abs()
        df["IsSaleIssue"] = df["TransactionTypeID"] == SALE_ISSUE
        df["IsPurchaseReceipt"] = df["TransactionTypeID"] == PURCHASE_RECEIPT
        df["IsStocktakeAdjustment"] = df["TransactionTypeID"] == STOCKTAKE_ADJUSTMENT
        df["TransactionMonth"] = df["TransactionDate"].dt.to_period("M").dt.to_timestamp()
        df["ClockTime"] = df["TransactionOccurredWhen"].dt.strftime("%H:%M")
        return df

    def _item_groups(self, t):
        df = t.stock_item_stock_groups.copy()
        df["GroupsPerItem"] = df.groupby("StockItemID")["StockGroupID"].transform("size")
        df["IsMultiGroupItem"] = df["GroupsPerItem"] > 1
        df["GroupShare"] = 1.0 / df["GroupsPerItem"]
        df = df.merge(t.stock_groups[["StockGroupID", "StockGroupName"]],
                      on="StockGroupID", how="left", validate="many_to_one")
        return df

    # ---- inbound ------------------------------------------------------

    def _purchase_lines(self, t):
        df = t.purchase_order_lines.copy()
        df["LastReceiptDate"] = pd.to_datetime(df["LastReceiptDate"])
        keep = ["PurchaseOrderLineID", "PurchaseOrderID", "StockItemID", "PackageTypeID",
                "OrderedOuters", "ReceivedOuters", "ExpectedUnitPricePerOuter",
                "LastReceiptDate", "IsOrderLineFinalized"]
        df = df[keep]
        bridge = t.stock_items[["StockItemID", "StockItemName", "QuantityPerOuter", "LeadTimeDays"]]
        df = df.merge(bridge, on="StockItemID", how="left", validate="many_to_one")
        df["OrderedUnits"] = df["OrderedOuters"] * df["QuantityPerOuter"]
        df["ReceivedUnits"] = df["ReceivedOuters"] * df["QuantityPerOuter"]
        df["UnreceivedUnits"] = df["OrderedUnits"] - df["ReceivedUnits"]
        df["OrderedValueNet"] = df["OrderedOuters"] * df["ExpectedUnitPricePerOuter"]
        df["ReceivedValueNet"] = df["ReceivedOuters"] * df["ExpectedUnitPricePerOuter"]
        df["UnreceivedValueNet"] = df["OrderedValueNet"] - df["ReceivedValueNet"]
        ctx = t.purchase_orders[["PurchaseOrderID", "OrderDate", "ExpectedDeliveryDate", "SupplierID"]]
        df = df.merge(ctx, on="PurchaseOrderID", how="left", validate="many_to_one")
        df["OrderDate"] = pd.to_datetime(df["OrderDate"])
        df["ExpectedDeliveryDate"] = pd.to_datetime(df["ExpectedDeliveryDate"])
        df["PromisedDays"] = (df["ExpectedDeliveryDate"] - df["OrderDate"]).dt.days
        df["LeadTimeMatchesPromise"] = df["PromisedDays"] == df["LeadTimeDays"]
        df["ActualLeadDays"] = (df["LastReceiptDate"] - df["OrderDate"]).dt.days
        df["DaysVsPromise"] = (df["LastReceiptDate"] - df["ExpectedDeliveryDate"]).dt.days
        df["ReceiptNotObservable"] = df["LastReceiptDate"].isna()
        df["IsLateReceipt"] = df["DaysVsPromise"] > 0
        df["OrderMonth"] = df["OrderDate"].dt.to_period("M").dt.to_timestamp()
        return df

    def _purchase_orders(self, t):
        df = t.purchase_orders.copy()
        df["OrderDate"] = pd.to_datetime(df["OrderDate"])
        df["ExpectedDeliveryDate"] = pd.to_datetime(df["ExpectedDeliveryDate"])
        df["PromiseBeyondWindow"] = df["ExpectedDeliveryDate"] > WINDOW_END
        df["IsOpenOrder"] = ~df["IsOrderFinalized"]
        lines = self._purchase_lines(t)
        per_po = lines.groupby("PurchaseOrderID").agg(
            LineCount=("PurchaseOrderLineID", "size"),
            OutersOrdered=("OrderedOuters", "sum"),
            OutersReceived=("ReceivedOuters", "sum"),
            UnitsOrdered=("OrderedUnits", "sum"),
            UnitsReceived=("ReceivedUnits", "sum"),
            UnitsUnreceived=("UnreceivedUnits", "sum"),
            OrderedValueNet=("OrderedValueNet", "sum"),
            ReceivedValueNet=("ReceivedValueNet", "sum"),
            UnreceivedValueNet=("UnreceivedValueNet", "sum"),
            LastReceiptDate=("LastReceiptDate", "max"))
        df = df.merge(per_po.reset_index(), on="PurchaseOrderID", how="left", validate="one_to_one")
        df["IsFullyReceived"] = df["UnitsUnreceived"] == 0
        df["InboundFillRate"] = df["OutersReceived"] / df["OutersOrdered"]
        df["OrderMonth"] = df["OrderDate"].dt.to_period("M").dt.to_timestamp()
        invoiced = t.supplier_transactions[t.supplier_transactions["TransactionTypeID"] == SUPPLIER_INVOICE]
        invoiced = invoiced[["PurchaseOrderID", "AmountExcludingTax"]].rename(
            columns={"AmountExcludingTax": "InvoicedNet"})
        df = df.merge(invoiced, on="PurchaseOrderID", how="left", validate="one_to_one")
        df["InvoicedNet"] = df["InvoicedNet"].fillna(0)
        df["PriceVarianceNet"] = df["ReceivedValueNet"] - df["InvoicedNet"]
        return df

    # ---- parties ------------------------------------------------------

    def _customers(self, t):
        df = t.customers.copy()
        df["AccountOpenedDate"] = pd.to_datetime(df["AccountOpenedDate"])
        df["HasCreditLimit"] = df["CreditLimit"].notna()
        df["IsSelfBilling"] = df["BillToCustomerID"] == df["CustomerID"]
        df["IsBilledToGroupHead"] = ~df["IsSelfBilling"]
        df["IsBuyingGroupMember"] = df["BuyingGroupID"].notna()
        df["AccountAgeDays"] = (WINDOW_END - df["AccountOpenedDate"]).dt.days
        per_cust = t.invoices.groupby("CustomerID").size().rename("InvoiceCount")
        df = df.merge(per_cust.reset_index(), on="CustomerID", how="left", validate="one_to_one")
        df["InvoiceCount"] = df["InvoiceCount"].fillna(0).astype(int)
        df["IsActiveInWindow"] = df["InvoiceCount"] > 0
        df = df.merge(t.customer_categories[["CustomerCategoryID", "CustomerCategoryName"]],
                      on="CustomerCategoryID", how="left", validate="many_to_one")
        return df

    def _suppliers(self, t):
        df = t.suppliers.copy()
        df = df.rename(columns={"SupplierReference": "SupplierAccountCode"})
        df["PaymentTermsLabel"] = df["PaymentDays"].map({7: "Weekly", 14: "Fortnightly", 30: "Monthly"})
        per_sup = t.purchase_orders.groupby("SupplierID").size().rename("PurchaseOrderCount")
        items_sup = t.stock_items.groupby("SupplierID").size().rename("ItemsSourcedCount")
        df = df.merge(per_sup.reset_index(), on="SupplierID", how="left", validate="one_to_one")
        df = df.merge(items_sup.reset_index(), on="SupplierID", how="left", validate="one_to_one")
        df["PurchaseOrderCount"] = df["PurchaseOrderCount"].fillna(0).astype(int)
        df["ItemsSourcedCount"] = df["ItemsSourcedCount"].fillna(0).astype(int)
        df["IsUsedInSourcing"] = df["PurchaseOrderCount"] > 0
        return df

    # ---- self check ---------------------------------------------------

    def summary(self):
        """Reprint the Phase 3 closure identities. If any of these move, stop and investigate."""
        ol, il, led = self.order_lines, self.invoice_lines, self.ledger
        observable = self.invoices[~self.invoices["DeliveryNotObservable"]]
        print("orders          ", self.orders.shape, "| open", int(self.orders["IsOpenDemand"].sum()),
              "| backorder", int(self.orders["RaisedBackorder"].sum()))
        print("order lines     ", ol.shape, "| ordered", int(ol["Quantity"].sum()),
              "| picked", int(ol["PickedQuantity"].sum()), "| unmet", int(ol["UnmetUnits"].sum()))
        print("invoices        ", self.invoices.shape,
              "| on time", pct(int(observable["IsOnTime"].sum()), len(observable)), "%")
        print("invoice lines   ", il.shape, "| billed net", round(il["BilledNet"].sum(), 2))
        print("holdings        ", self.holdings.shape, "| on hand",
              int(self.holdings["QuantityOnHand"].sum()), "| value at cost",
              round(self.holdings["StockValueAtCost"].sum(), 2))
        print("ledger          ", led.shape, "| issues",
              int(led.loc[led["IsSaleIssue"], "AbsoluteQuantity"].sum()), "| receipts",
              int(led.loc[led["IsPurchaseReceipt"], "AbsoluteQuantity"].sum()))
        print("purchase        ", self.purchase_orders.shape, "| lines", self.purchase_lines.shape,
              "| ordered net", round(self.purchase_lines["OrderedValueNet"].sum(), 2))
        ordered = ol["LineValueNet"].sum()
        residual = round(ordered - il["BilledNet"].sum() - ol["UnmetRevenueNet"].sum(), 2)
        print("closure: ordered net", round(ordered, 2), "- billed", round(il["BilledNet"].sum(), 2),
              "- unmet", round(ol["UnmetRevenueNet"].sum(), 2), "= residual", residual)


def load():
    """Return the cleaned analytic frames. One database read per notebook."""
    return Frames()
