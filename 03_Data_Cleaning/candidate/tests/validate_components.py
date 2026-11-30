"""SELECT-only integration of 14 guarded transformation components in memory.

Each notebook receives a fresh copy of its Bronze inputs, matching Ahmed's setup.
Outputs are collected once by table; they are not fed back as another component's
raw input. Does not run setup/save cells, instantiate engines or publish data.
"""
from pathlib import Path
from decimal import Decimal
import json
import sys
import re
import pandas as pd
import pyodbc
from validate_readonly import read_bronze, metadata, run_transform, BASE, ROOT
from corrections import require_key, require_foreign_key
from silver_plan import sql_value

TABLES={
    'orders':'Orders','order_lines':'OrderLines','invoices':'Invoices','invoice_lines':'InvoiceLines',
    'customers':'Customers','customer_categories':'CustomerCategories','buying_groups':'BuyingGroups',
    'customer_transactions':'CustomerTransactions','purchase_orders':'PurchaseOrders',
    'purchase_order_lines':'PurchaseOrderLines','supplier_transactions':'SupplierTransactions',
    'suppliers':'Suppliers','supplier_categories':'SupplierCategories','stock_items':'StockItems',
    'stock_item_holdings':'StockItemHoldings','stock_item_transactions':'StockItemTransactions',
    'stock_item_stock_groups':'StockItemStockGroups','stock_groups':'StockGroups','colors':'Colors',
    'package_types':'PackageTypes','delivery_methods':'DeliveryMethods','transaction_types':'TransactionTypes',
    'people':'People','payment_methods':'PaymentMethods','cities':'Cities','countries':'Countries',
    'state_provinces':'StateProvinces','system_parameters':'SystemParameters','special_deals':'SpecialDeals',
    'cold_room_temperatures':'ColdRoomTemperatures','vehicle_temperatures':'VehicleTemperatures',
}
COMPONENTS={
    'orders_cleaning':['orders'], 'people':['people'], 'suppliers':['suppliers'],
    'stock_items':['stock_items'], 'stock_item_holdings':['stock_item_holdings'],
    'stock_item_stock_groups':['stock_item_stock_groups'], 'stock_item_transactions':['stock_item_transactions'],
    'support_dimensions':['delivery_methods','package_types','transaction_types','stock_groups'],
    'pass_through':[],
    'customers':['customers'], 'purchase_orders':['purchase_orders'], 'purchase_orderlines':['purchase_order_lines'],
    'invoices_cleaning':['invoices','invoice_lines'], 'orderlines_cleaning':['order_lines'],
}


class BronzeInputs(dict):
    def __init__(self, connection):
        super().__init__()
        self.connection=connection

    def __missing__(self,key):
        self[key]=read_bronze(self.connection,TABLES[key])
        return self[key]


def primary_key(connection,table):
    rows=connection.execute("""SELECT c.name FROM sys.indexes i
    JOIN sys.index_columns ic ON i.object_id=ic.object_id AND i.index_id=ic.index_id
    JOIN sys.columns c ON c.object_id=ic.object_id AND c.column_id=ic.column_id
    WHERE i.is_primary_key=1 AND i.object_id=OBJECT_ID(?) ORDER BY ic.key_ordinal""",f'silver.{table}').fetchall()
    if not rows: raise ValueError(f'{table}: declared primary key required')
    keys=[row[0] for row in rows]
    return keys[0] if len(keys)==1 else keys


def integer_total(series):
    """Sum validated integer measures as Python ints, without NumPy overflow or Decimal coercion."""
    if not pd.api.types.is_integer_dtype(series.dtype) or series.isna().any():
        raise ValueError('Non-null integer measures required for quantity reconciliation')
    return sum(int(value) for value in series)


def compare_common(before,after,key,table):
    a=before.set_index(key).sort_index(); b=after.set_index(key).sort_index()
    assert a.index.equals(b.index),f'{table}: changed keys or rows'
    corrected=[]
    for col in a.columns.intersection(b.columns):
        x,y=a[col],b[col]
        pd.testing.assert_series_equal(x.isna(),y.isna(),check_dtype=False,check_names=False)
        if table=='PackageTypes' and col=='PackageTypeName':
            changed=x.ne(y).fillna(False)
            corrected=[int(v) for v in x.index[changed]]
            assert corrected==[13] and x.loc[13]=='Tub ' and y.loc[13]=='Tub'
            x=x.str.strip()
        if pd.api.types.is_datetime64_any_dtype(y): x=pd.to_datetime(x)
        pd.testing.assert_series_equal(x,y,check_dtype=False,check_names=False)
    if table=='Suppliers':
        pd.testing.assert_series_equal(a.SupplierReference,b.SupplierAccountCode,check_names=False,check_dtype=False)
    return corrected


def main():
    driver=next(d for d in ['ODBC Driver 18 for SQL Server','ODBC Driver 17 for SQL Server'] if d in pyodbc.drivers())
    connection=pyodbc.connect(f'DRIVER={{{driver}}};SERVER=OMAR\\SQLEXPRESS;DATABASE=WWI_Ahmed_Audit;Trusted_Connection=yes;TrustServerCertificate=yes;ApplicationIntent=ReadOnly',timeout=15)
    outputs={}; raw=BronzeInputs(connection); results={'components':{},'tables':{},'integration':{}}
    try:
        assert connection.execute('SELECT DB_NAME()').fetchone()[0]=='WWI_Ahmed_Audit'
        for name,attributes in COMPONENTS.items():
            print('Checking',name,flush=True)
            try:
                state,cells=run_transform(name,raw)
                frames=state['pass_through'] if name=='pass_through' else {TABLES[a]:getattr(state['tables'],a) for a in attributes}
                if name=='invoices_cleaning':
                    canonical=frames['Invoices']
                    frames['Invoices']=state['invoices_silver']
                    evidence=state['invoice_source_evidence']
                    rebuilt=frames['Invoices'].merge(evidence,on='InvoiceID',validate='one_to_one')
                    pd.testing.assert_frame_equal(canonical,rebuilt[canonical.columns],check_dtype=True)
                    results['integration']['invoice_projection_lossless']='PASS; all 35 canonical columns recoverable'
                for table,frame in frames.items():
                    if table in outputs: raise ValueError(f'Two output writers for {table}')
                    outputs[table]=frame
                    attr=next(a for a,t in TABLES.items() if t==table)
                    key=primary_key(connection,table)
                    require_key(frame,key); require_key(raw[attr],key)
                    changes=compare_common(raw[attr],frame,key,table)
                    columns=metadata(connection,'silver',table)
                    expected=[c['name'] for c in columns]
                    missing=sorted(set(expected)-set(frame.columns)); extra=sorted(set(frame.columns)-set(expected))
                    types=[]
                    for column in columns:
                        if column['name'] not in frame: continue
                        for value in frame[column['name']].drop_duplicates().tolist():
                            try: sql_value(value,column)
                            except (ValueError,TypeError,OverflowError) as error:
                                types.append(f"{column['name']}: {error}"); break
                    results['tables'][table]={'rows':len(frame),'columns':len(frame.columns),'key':key,
                        'source_values':'PASS','correction_keys':changes,'missing_columns':missing,'extra_columns':extra,
                        'type_errors':types,'status':'PASS' if not(missing or extra or types) else 'FAIL'}
                results['components'][name]={'status':'PASS','executed_cells':cells,'outputs':list(frames)}
            except Exception as error:
                results['components'][name]={'status':'FAIL','error':f'{type(error).__name__}: {error}'}
            print(name,results['components'][name]['status'],flush=True)
        results['integration']['output_count']=len(outputs)
        results['integration']['expected_output_count']=31
        # Validate source FK relationships whose columns survive the output contract.
        relationships=connection.execute("""SELECT pt.name,pc.name,rt.name,rc.name FROM WideWorldImporters.sys.foreign_key_columns fk
        JOIN WideWorldImporters.sys.tables pt ON pt.object_id=fk.parent_object_id
        JOIN WideWorldImporters.sys.columns pc ON pc.object_id=fk.parent_object_id AND pc.column_id=fk.parent_column_id
        JOIN WideWorldImporters.sys.tables rt ON rt.object_id=fk.referenced_object_id
        JOIN WideWorldImporters.sys.columns rc ON rc.object_id=fk.referenced_object_id AND rc.column_id=fk.referenced_column_id""").fetchall()
        checked=0; failures=[]; projected_out=0
        for child,column,parent,key in relationships:
            if child in outputs and parent in outputs and column in outputs[child] and key in outputs[parent]:
                try: require_foreign_key(outputs[child],column,outputs[parent],key); checked+=1
                except ValueError as error: failures.append(str(error))
            else: projected_out+=1
        results['integration']['foreign_keys']={'passed':checked,'failed':failures,'outside_output_contract':projected_out}
        dependencies=connection.execute("""SELECT v.name,d.referenced_entity_name,d.referenced_minor_name
        FROM sys.views v JOIN sys.schemas s ON s.schema_id=v.schema_id
        CROSS APPLY sys.dm_sql_referenced_entities(QUOTENAME(s.name)+'.'+QUOTENAME(v.name),'OBJECT') d
        WHERE s.name='gold' AND d.referenced_schema_name='silver' AND d.referenced_minor_name IS NOT NULL""").fetchall()
        absent=[tuple(row) for row in dependencies if row[1] not in outputs or row[2] not in outputs[row[1]]]
        results['integration']['gold_columns']={'checked':len(dependencies),'missing':absent}
        if 'StockItemHoldings' in outputs and 'StockItemTransactions' in outputs:
            h=outputs['StockItemHoldings']; m=outputs['StockItemTransactions']
            expected_cost=connection.execute('SELECT SUM(CONVERT(decimal(28,2),QuantityOnHand)*LastCostPrice) FROM bronze.StockItemHoldings').fetchone()[0]
            assert sum(h.StockValueAtCost,Decimal(0))==expected_cost
            issues=-sum(m.loc[m.TransactionTypeID.eq(10),'Quantity'],Decimal(0))
            receipts=sum(m.loc[m.TransactionTypeID.eq(11),'Quantity'],Decimal(0))
            assert issues==integer_total(raw['invoice_lines'].Quantity)
            received=raw['purchase_order_lines'].merge(raw['stock_items'][['StockItemID','QuantityPerOuter']],on='StockItemID',validate='many_to_one')
            assert receipts==integer_total(received.ReceivedOuters*received.QuantityPerOuter)
            gap=h.QuantityOnHand.astype(object)-h.StockItemID.map(m.groupby('StockItemID').Quantity.sum())
            results['integration']['stock']={'exact_cost':str(expected_cost),'issues':str(issues),'receipts':str(receipts),'unresolved_balances':int(gap.ne(0).sum())}
        if 'StockItemStockGroups' in outputs:
            bridge=outputs['StockItemStockGroups']
            assert not bridge.duplicated(['StockItemID','StockGroupID']).any()
            assert bridge.groupby('StockItemID').GroupShare.sum().sub(1).abs().max()<1e-12
            results['integration']['bridge_grain_and_weight']='PASS; not a revenue-allocation approval'
        # Metadata and source values were read only. Save bounded validation evidence, no data rows.
        destination=BASE/'tests/component_validation.json'
        destination.write_text(json.dumps(results,indent=2,ensure_ascii=False,default=str)+'\n',encoding='utf8')
        print(json.dumps(results,indent=2,ensure_ascii=False,default=str))
        if any(r['status']!='PASS' for r in results['components'].values()) or any(r['status']!='PASS' for r in results['tables'].values()) or len(outputs)!=31 or failures or absent:
            raise SystemExit(1)
    finally:
        connection.close()


if __name__=='__main__': main()
