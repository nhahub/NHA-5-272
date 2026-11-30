"""Non-destructive Silver compatibility projections; not publication approval."""
from corrections import require_key

INVOICE_EVIDENCE = (
    'Comments', 'CreditNoteReason', 'DeliveryMethodID', 'InternalComments',
    'IsCreditNote', 'LastEditedBy', 'LastEditedWhen', 'ReturnedDeliveryData',
)
INVOICE_SILVER_COLUMNS = (
    'InvoiceID','CustomerID','BillToCustomerID','OrderID','ContactPersonID',
    'AccountsPersonID','SalespersonPersonID','PackedByPersonID','InvoiceDate',
    'CustomerPurchaseOrderNumber','DeliveryInstructions','TotalDryItems','TotalChillerItems',
    'DeliveryRun','RunPosition','ConfirmedDeliveryTime','ConfirmedReceivedBy',
    'IsPartialMonth','DeliveryNotObservable','OrderDate','ExpectedDeliveryDate',
    'ConfirmedDeliveryDate','LateDays','IsOnTime','IsLate','OrderToInvoiceDays','IsBilledToGroupHead',
)


def project_invoice_contract(invoices, silver_columns=INVOICE_SILVER_COLUMNS):
    """Return Silver-shaped copy plus keyed source evidence; keep input untouched.

    The eight columns remain in the canonical frame and evidence sidecar. The
    compatibility projection alone is not the complete cleaning output. No
    persistence is performed; a future publish requires retained evidence.
    """
    require_key(invoices, 'InvoiceID')
    names=list(silver_columns)
    if len(names)!=len(set(names)) or 'InvoiceID' not in names:
        raise ValueError('Invalid Silver invoice contract')
    if set(invoices.columns)-set(names)!=set(INVOICE_EVIDENCE) or set(names)-set(invoices.columns):
        raise ValueError('Unexpected invoice schema drift')
    silver=invoices.loc[:,names].copy(deep=True)
    evidence=invoices.loc[:,['InvoiceID',*INVOICE_EVIDENCE]].copy(deep=True)
    return silver,evidence
