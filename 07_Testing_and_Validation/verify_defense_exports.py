"""Reconcile the operator's defense exports offline using the project CSV branch."""
from pathlib import Path
import pandas as pd
import numpy as np
import os
from pandas.testing import assert_series_equal
out=Path(__file__).resolve().parent
p=Path(os.getenv('WWI_PROJECT_ROOT',out.parent))
e=out
d=p/'00_Source_Data/CSV_Exports'
def raw(name, columns):
    return pd.read_csv(d/(name+'.csv'),usecols=columns.split())
def q(n):
    return pd.read_csv(e/f'Q{n}.csv')
def close(a,b):
    np.testing.assert_allclose(a,b,atol=0.00001,rtol=0,equal_nan=True)
def pct(a,b):
    return (100*a/b).round(2)
def cents(s):
    return (s*100).round().astype('int64')

il=raw('Sales_InvoiceLines','InvoiceLineID InvoiceID StockItemID LineProfit ExtendedPrice TaxAmount')
assert il.InvoiceLineID.is_unique and il.notna().all().all()
il['net']=cents(il.ExtendedPrice)-cents(il.TaxAmount)
il['profit']=cents(il.LineProfit)
loss=il[il.profit.lt(0)].groupby('StockItemID').profit.agg(['size','sum'])
loss['gross_loss']=-loss['sum']/100
loss=loss.reset_index().sort_values(['gross_loss','StockItemID'],ascending=[False,True]).reset_index(drop=True)
a=q(1)
assert list(a.StockItemID)==list(loss.StockItemID) and list(a.loss_rank)==list(range(1,len(a)+1))
names=raw('Warehouse_StockItems','StockItemID StockItemName').set_index('StockItemID').StockItemName
assert list(a.StockItemName)==list(loss.StockItemID.map(names))
close(a.loss_lines,loss['size']);close(a.gross_loss,loss.gross_loss)
close(a.all_line_profit,loss.StockItemID.map(il.groupby('StockItemID').profit.sum())/100)
cum=loss.gross_loss.cumsum()
close(a.cumulative_loss_pct,pct(cum,loss.gross_loss.sum()))
assert list(a.review_set.eq('First 80% set'))==list((cum-loss.gross_loss)<.8*loss.gross_loss.sum())

pl=raw('Purchasing_PurchaseOrderLines','PurchaseOrderID StockItemID OrderedOuters ReceivedOuters ExpectedUnitPricePerOuter')
po=raw('Purchasing_PurchaseOrders','PurchaseOrderID SupplierID')
pl=pl.merge(po,on='PurchaseOrderID',validate='many_to_one')
pl['ordered']=pl.OrderedOuters*cents(pl.ExpectedUnitPricePerOuter)
pl['unreceived']=(pl.OrderedOuters-pl.ReceivedOuters)*cents(pl.ExpectedUnitPricePerOuter)
pl['gap']=pl.OrderedOuters>pl.ReceivedOuters
sup=pl.groupby('SupplierID').agg({'ordered':'sum','unreceived':'sum','gap':'sum'}).sort_values('ordered',ascending=False)
s=q(3).set_index('SupplierID');assert list(s.index)==list(sup.index)
supplier_names=raw('Purchasing_Suppliers','SupplierID SupplierName').set_index('SupplierID').SupplierName
assert list(s.SupplierName)==list(supplier_names.loc[s.index])
close(s.expected_order_value,sup.ordered/100);close(s.unreceived_value,sup.unreceived/100)
close(s.lines_with_unit_gap,sup.gap);close(s.supplier_share_pct,pct(sup.ordered,sup.ordered.sum()))
close(s.cumulative_share_pct,pct(sup.ordered.cumsum(),sup.ordered.sum()))

inv=raw('Sales_Invoices','InvoiceID InvoiceDate')
dates=il.merge(inv,on='InvoiceID',validate='many_to_one');assert len(dates)==len(il)
months=dates.groupby(dates.InvoiceDate.str[:7])[['net','profit']].sum()
t=q(4);t['month']=t.month_start.str[:7];assert list(t.month)==list(months.index)
assert list(pd.period_range(months.index[0],months.index[-1],freq='M').astype(str))==list(months.index)
close(t.billed_net,months.net/100);close(t.line_profit,months.profit/100)
close(t.margin_pct,pct(months.profit,months.net));close(t.prior_year_same_month_net,months.net.shift(12)/100)
close(t.billed_yoy_pct,pct(months.net-months.net.shift(12),months.net.shift(12)))
close(t.trailing_3m_margin_pct,pct(months.profit.rolling(3).sum(),months.net.rolling(3).sum()))

g=q(5)
assert list(g.scope_name)==['Mugs','Novelty Items','In both groups (overlap)','In either group (union)']
for c in ['distinct_items','full_period_billed_net','billed_net_2015']:
    close(g[c][0]+g[c][1]-g[c][2],g[c][3]);close(g[c][0],g[c][2]);close(g[c][1],g[c][3])
close(g.distinct_items,[42,91,42,91]);close(g.full_period_billed_net,[3172130,34880309.65,3172130,34880309.65])
r=(p/'07_Testing_and_Validation/FINAL_INTEGRATION.md').read_text(encoding='utf-8-sig')
assert all(x in r for x in ['3,172,130.00','34,880,309.65','91 items'])
r2=(p/'07_Testing_and_Validation/AHMED_REPORT_RESULTS.md').read_text(encoding='utf-8-sig')
assert '10,802,831.00' in r2 and g.billed_net_2015.iloc[3]==10802831

z=q(6);assert len(z)==10 and z.result.eq('MATCH').all()
close(z.difference,np.zeros(10));close(z.observed,z.reference_value)
close(z.observed,[len(il),0,0,0,0,0,il.net.sum()/100,il.profit.sum()/100,il.net.sum()/100,il.profit.sum()/100])
assert all(v in (p/'02_Data_Understanding/sql/read_only/WWI_SQL_Defense_Showcase.sql').read_text(encoding='utf-8-sig') for v in z.check_name)
print("Defense export checks passed.")
