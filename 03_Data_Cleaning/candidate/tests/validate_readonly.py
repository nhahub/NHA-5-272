"""Focused in-memory execution of corrected notebook transformations on Bronze.

Only SELECT queries; does not instantiate Tables, remove notebook stop guards,
execute setup/load cells, export data, or run the complete ETL pipeline.
Run from any directory using the existing trusted pyodbc/pandas environment.
"""
from pathlib import Path
from types import SimpleNamespace
from decimal import Decimal
import ast
import contextlib
import io
import json
import sys
import pandas as pd
import pyodbc
import nbformat

BASE=Path(__file__).resolve().parents[1]
ROOT=BASE.parents[1]
sys.path.insert(0,str(BASE))
from corrections import validate_customers, reconcile_supplier_invoices, invoice_line_amounts, require_key, require_foreign_key

TABLES={'customers':'Customers','buying_groups':'BuyingGroups','orders':'Orders',
        'invoices':'Invoices','invoice_lines':'InvoiceLines','order_lines':'OrderLines',
        'purchase_orders':'PurchaseOrders','purchase_order_lines':'PurchaseOrderLines',
        'supplier_transactions':'SupplierTransactions','suppliers':'Suppliers',
        'delivery_methods':'DeliveryMethods','stock_items':'StockItems','stock_item_holdings':'StockItemHoldings',
        'stock_item_transactions':'StockItemTransactions'}


def metadata(connection, schema, table):
    sql="""SELECT c.name,t.name,c.is_nullable,c.precision,c.scale,c.max_length
    FROM sys.columns c JOIN sys.types t ON c.user_type_id=t.user_type_id
    WHERE c.object_id=OBJECT_ID(?) ORDER BY c.column_id"""
    return [dict(zip(['name','type','nullable','precision','scale','max_length'],row))
            for row in connection.execute(sql,f'{schema}.{table}')]


def read_bronze(connection, table):
    cols=[c for c in metadata(connection,'bronze',table) if c['type']!='geography'
          and (c['type'] not in ('varbinary','binary') or c['name']=='CompressedSensorData')]
    expressions=[]
    for c in cols:
        name=c['name']
        # ODBC datetime objects have only microseconds: preserve SQL datetime2(7) as ISO text.
        expression=f'CONVERT(varchar(33),[{name}],126) AS [{name}]' if c['type']=='datetime2' else f'[{name}]'
        expressions.append(expression)
    query='SELECT '+','.join(expressions)+f' FROM bronze.[{table}]'
    rows=connection.execute(query).fetchall()
    frame=pd.DataFrame.from_records([tuple(row) for row in rows],columns=[c['name'] for c in cols],coerce_float=False)
    for i,c in enumerate(cols):
        if c['type'] in ('int','bigint','smallint','tinyint'):
            frame[c['name']]=pd.array([row[i] for row in rows],dtype='Int64')
    return frame


def run_transform(name, raw):
    paths=list((BASE/'notebooks').rglob(name+'.ipynb'))
    if len(paths)!=1: raise ValueError(f'Exactly one active notebook required: {name}')
    nb=nbformat.read(paths[0],as_version=4)
    dependencies={node.attr for cell in nb.cells if cell.cell_type=='code'
                  for node in ast.walk(ast.parse(cell.source))
                  if isinstance(node,ast.Attribute) and isinstance(node.value,ast.Name)
                  and node.value.id=='tables' and node.attr!='db'}
    tables=SimpleNamespace(**{key:raw[key].copy(deep=True) for key in dependencies})
    namespace={'tables':tables,'pd':pd,'validate_customers':validate_customers,
               'reconcile_supplier_invoices':reconcile_supplier_invoices,'invoice_line_amounts':invoice_line_amounts}
    cells=[]
    for i,cell in enumerate(nb.cells):
        if cell.cell_type!='code' or not cell.source.strip(): continue
        tree=ast.parse(cell.source)
        if isinstance(tree.body[0],ast.Raise) or 'from define_tables import Tables' in cell.source or 'save_silver(' in cell.source:
            continue
        # Reject accidental future I/O in this targeted harness rather than executing it.
        for node in ast.walk(tree):
            if isinstance(node,ast.Import) and [a.name for a in node.names]!=['json']:
                raise ValueError(f'Unexpected import in transformation {name}:{i}')
            if isinstance(node,ast.ImportFrom) and not (node.module=='contracts' and [a.name for a in node.names]==['project_invoice_contract']):
                raise ValueError(f'Unexpected import in transformation {name}:{i}')
            if isinstance(node,ast.Call):
                function=node.func.attr if isinstance(node.func,ast.Attribute) else getattr(node.func,'id','')
                if function in ('open','exec','eval','execute','to_sql','to_csv','connect','save_silver'):
                    raise ValueError(f'Unexpected I/O in transformation {name}:{i}')
        with contextlib.redirect_stdout(io.StringIO()):
            exec(compile(tree,str(paths[0])+f':cell{i}','exec'),namespace)
        cells.append(i)
    return namespace,cells


def main():
    driver=next((d for d in ['ODBC Driver 18 for SQL Server','ODBC Driver 17 for SQL Server'] if d in pyodbc.drivers()),None)
    if driver is None: raise RuntimeError('Supported SQL Server ODBC driver missing')
    connection=pyodbc.connect(f'DRIVER={{{driver}}};SERVER=OMAR\\SQLEXPRESS;DATABASE=WWI_Ahmed_Audit;Trusted_Connection=yes;TrustServerCertificate=yes;ApplicationIntent=ReadOnly',timeout=15)
    try:
        assert connection.execute('SELECT DB_NAME()').fetchone()[0]=='WWI_Ahmed_Audit'
        raw={key:read_bronze(connection,table) for key,table in TABLES.items()}
        result={'database':'WWI_Ahmed_Audit','mode':'SELECT-only; transformations in memory; no notebook setup/load cells', 'checks':{},'schema':{}}
        for attr,table in TABLES.items():
            pk=connection.execute("""SELECT c.name FROM sys.indexes i JOIN sys.index_columns ic ON i.object_id=ic.object_id AND i.index_id=ic.index_id
              JOIN sys.columns c ON c.object_id=ic.object_id AND c.column_id=ic.column_id
              WHERE i.is_primary_key=1 AND i.object_id=OBJECT_ID(?)""",f'bronze.{table}').fetchall()
            if len(pk)!=1: raise ValueError(f'Missing expected PK {table}')
            require_key(raw[attr],pk[0][0])
            # A unique included PK also proves that no complete rows duplicate.
        result['checks']['14_input_primary_keys_and_duplicate_rows']='PASS (full-row uniqueness follows from included unique PK)'
        validate_customers(raw['customers'],raw['buying_groups'])
        relationships=[('invoice_lines','InvoiceID','invoices','InvoiceID'),('invoices','OrderID','orders','OrderID'),
            ('invoices','CustomerID','customers','CustomerID'),('invoices','BillToCustomerID','customers','CustomerID'),
            ('order_lines','OrderID','orders','OrderID'),('order_lines','StockItemID','stock_items','StockItemID'),
            ('purchase_order_lines','PurchaseOrderID','purchase_orders','PurchaseOrderID'),('purchase_order_lines','StockItemID','stock_items','StockItemID'),
            ('purchase_orders','SupplierID','suppliers','SupplierID')]
        for child,fk,parent,pk in relationships: require_foreign_key(raw[child],fk,raw[parent],pk)
        result['checks']['targeted_foreign_keys']='PASS'
        mapping={'customers':('customers','Customers','CustomerID'),'purchase_orders':('purchase_orders','PurchaseOrders','PurchaseOrderID'),
                 'purchase_orderlines':('purchase_order_lines','PurchaseOrderLines','PurchaseOrderLineID'),
                 'invoices_cleaning':('invoices','Invoices','InvoiceID'),'orderlines_cleaning':('order_lines','OrderLines','OrderLineID')}
        outputs={}
        for name,(attr,table,key) in mapping.items():
            namespace,cells=run_transform(name,raw)
            output=getattr(namespace['tables'],attr)
            require_key(output,key)
            assert len(output)==len(raw[attr])
            # Canonical comparison of common columns; dates normalize representation only.
            before=raw[attr].set_index(key).sort_index(); after=output.set_index(key).sort_index()
            assert before.index.equals(after.index)
            for column in before.columns.intersection(after.columns):
                assert before[column].isna().equals(after[column].isna()),f'{table}.{column}: NULL mask changed'
                a,b=before[column],after[column]
                if pd.api.types.is_datetime64_any_dtype(b): a=pd.to_datetime(a)
                pd.testing.assert_series_equal(a,b,check_dtype=False,check_names=False)
            result['checks'][name]={'status':'PASS','rows':len(output),'columns':len(output.columns),'cells_executed':cells,'source_common_values':'unchanged'}
            columns=metadata(connection,'silver',table)
            expected={c['name'] for c in columns}; actual=set(output.columns)
            result['schema'][table]={'missing':sorted(expected-actual),'extra':sorted(actual-expected),'status':'PASS' if expected==actual else 'BLOCKED'}
            outputs[attr]=output
            if name=='purchase_orders':
                result['checks']['supplier_invoice_matches']=namespace['invoice_match_evidence'].InvoiceMatchStatus.value_counts().to_dict()
                result['checks']['unlinked_supplier_invoices']=len(namespace['unlinked_supplier_invoices'])
                matched=output.InvoicedNet.notna()
                result['checks']['matched_price_variance_total']=str(sum(output.loc[matched,'PriceVarianceNet'],Decimal(0)))
                rerun=reconcile_supplier_invoices(output,raw['supplier_transactions'])[0]
                pd.testing.assert_frame_equal(output,rerun)
            if name=='invoices_cleaning': outputs['invoice_lines']=namespace['tables'].invoice_lines
        lines=outputs['invoice_lines']
        pd.testing.assert_frame_equal(lines[raw['invoice_lines'].columns],raw['invoice_lines'])
        result['checks']['negative_profit_preserved']=int(lines.IsLossLine.sum())
        sums=connection.execute('SELECT SUM(ExtendedPrice-TaxAmount),SUM(LineProfit),SUM(TaxAmount),SUM(ExtendedPrice) FROM bronze.InvoiceLines').fetchone()
        for col,expected in zip(['BilledNet','LineProfit','TaxAmount','BilledGross'],sums):
            observed=sum(lines[col],Decimal(0)); assert observed==expected
            result['checks'][col]={'status':'PASS','exact_total':str(observed)}
        orders=outputs['order_lines']
        sql_net=connection.execute('SELECT SUM(CONVERT(decimal(28,2),Quantity)*UnitPrice) FROM bronze.OrderLines').fetchone()[0]
        assert sum(orders.LineValueNet,Decimal(0))==sql_net
        result['checks']['ordered_net']={'status':'PASS','exact_total':str(sql_net)}
        purchase=outputs['purchase_order_lines']
        sql_purchase=connection.execute('SELECT SUM(CONVERT(decimal(28,2),OrderedOuters)*ExpectedUnitPricePerOuter) FROM bronze.PurchaseOrderLines').fetchone()[0]
        assert sum(purchase.OrderedValueNet,Decimal(0))==sql_purchase
        result['checks']['purchase_ordered_net']={'status':'PASS','exact_total':str(sql_purchase)}
        # Compare DECIMAL values to declared scale/precision, without preparing any writes.
        from silver_plan import sql_value
        for attr,table in [('invoice_lines','InvoiceLines'),('order_lines','OrderLines'),('purchase_orders','PurchaseOrders'),('purchase_order_lines','PurchaseOrderLines'),('customers','Customers')]:
            for column in metadata(connection,'silver',table):
                if column['type'] in ('decimal','numeric') and column['name'] in outputs[attr]:
                    for value in outputs[attr][column['name']]: sql_value(value,column)
        result['checks']['decimal_contracts']='PASS'
        print(json.dumps(result,indent=2,ensure_ascii=False,default=str))
    finally: connection.close()


if __name__=='__main__': main()
