"""Approved Phase 5 integration runner. Writes ONLY to WWI_Cleaning_Test.

Baseline bronze/silver/gold are read-only. All new objects are transactional and
isolated in candidate_* schemas. No replacement, deletion, or automatic retries.
Run explicitly with --execute. A committed existing candidate causes refusal.
"""
from pathlib import Path
from decimal import Decimal
import argparse
import datetime
import hashlib
import json
import re
import sys
import pandas as pd
import pyodbc

BASE=Path(__file__).resolve().parent
sys.path.insert(0,str(BASE/'tests'))
from validate_components import BronzeInputs, COMPONENTS, TABLES, primary_key, compare_common
from validate_readonly import metadata, run_transform
from corrections import require_key
from silver_plan import sql_value

DATABASE='WWI_Cleaning_Test'
SCHEMAS=('candidate_silver','candidate_gold','candidate_evidence')
GRAINS={
    'vw_OrderLine':('OrderLines','OrderLineID'), 'vw_InvoiceLine':('InvoiceLines','InvoiceLineID'),
    'vw_PurchaseLine':('PurchaseOrderLines','PurchaseOrderLineID'), 'vw_ItemMaster':('StockItems','StockItemID'),
    'vw_StockMovement':('StockItemTransactions','StockItemTransactionID'),
    'vw_CustomerLedger':('CustomerTransactions','CustomerTransactionID'),
    'vw_SupplierLedger':('SupplierTransactions','SupplierTransactionID'), 'vw_Geography':('Cities','CityID'),
    'vw_BuyingGroups':('BuyingGroups','BuyingGroupID'), 'vw_ColdRoomTemperatures':('ColdRoomTemperatures','ColdRoomTemperatureID'),
    'vw_CustomerCategories':('CustomerCategories','CustomerCategoryID'), 'vw_DeliveryMethods':('DeliveryMethods','DeliveryMethodID'),
    'vw_People':('People','PersonID'), 'vw_SpecialDeals':('SpecialDeals','SpecialDealID'),
    'vw_StockGroups':('StockGroups','StockGroupID'), 'vw_SupplierCategories':('SupplierCategories','SupplierCategoryID'),
    'vw_SystemParameters':('SystemParameters','SystemParameterID'), 'vw_VehicleTemperatures':('VehicleTemperatures','VehicleTemperatureID'),
}


def ident(name):
    if not re.fullmatch(r'[A-Za-z][A-Za-z0-9_]*',name):raise ValueError('Unsafe SQL identifier')
    return '['+name+']'


def guard(c):
    server,database=c.execute("SELECT CONVERT(nvarchar(128),SERVERPROPERTY('ServerName')),DB_NAME()").fetchone()
    if server.upper()!='OMAR\\SQLEXPRESS' or database!=DATABASE:
        raise RuntimeError('Wrong server/database: ALL writes refused')


def sql_type(col):
    kind=col['type'].lower()
    if kind in ('decimal','numeric'):return f"{kind}({col['precision']},{col['scale']})"
    if kind in ('nvarchar','nchar','varchar','char'):
        length=col['max_length'];length=length//2 if kind.startswith('n') and length!=-1 else length
        return f"{kind}({'max' if length==-1 else length})"
    if kind=='datetime2':return f"datetime2({col['scale']})"
    if kind not in ('int','bigint','smallint','tinyint','bit','date','float','real','money','smallmoney'):
        raise ValueError('Unsupported contract type '+kind)
    return kind


def canonical_value(value,col):
    """Serialize validated input or SQL-typed readback without changing value.

    SQL DECIMAL has no signed zero. Date/time scale and all nonzero monetary
    digits remain exact. SQL readback is already constrained by its SQL type.
    """
    if value is None:return None
    if col['type'] in ('decimal','numeric','money','smallmoney'):
        if value.is_zero():value=value.copy_abs()
        return format(value,f".{col['scale']}f")
    if col['type']=='datetime2':
        whole,_,fraction=value.partition('.')
        scale=col['scale']
        return whole+('.'+fraction.ljust(scale,'0')[:scale] if scale else '')
    if col['type']=='date' and isinstance(value,datetime.date):return value.isoformat()
    if col['type'] in ('int','bigint','smallint','tinyint','bit'):return int(value)
    return value


def wire(value,col):
    return canonical_value(sql_value(value,col),col)


def row_digest_update(digest,row):
    # Float.hex retains the entire binary value; other scalar types are exact wire values.
    row=[value.hex() if isinstance(value,float) else value for value in row]
    digest.update(json.dumps(row,ensure_ascii=False,separators=(',',':')).encode('utf8')+b'\n')


def frame_digest(frame,cols,keys):
    digest=hashlib.sha256();names=[c['name'] for c in cols]
    for row in frame.sort_values(keys)[names].itertuples(index=False,name=None):
        row_digest_update(digest,[wire(value,col) for value,col in zip(row,cols)])
    return digest.hexdigest()


def table_digest(c,schema,table,cols,keys):
    select=[]
    for col in cols:
        name=ident(col['name'])
        select.append(f'CONVERT(varchar(33),{name},126)' if col['type']=='datetime2' else name)
    cursor=c.cursor();cursor.execute('SELECT '+','.join(select)+' FROM '+ident(schema)+'.'+ident(table)+' ORDER BY '+','.join(map(ident,keys)))
    digest=hashlib.sha256();count=0
    while True:
        rows=cursor.fetchmany(2000)
        if not rows:break
        for row in rows:
            row_digest_update(digest,[canonical_value(value,col) for value,col in zip(row,cols)])
        count+=len(rows)
    return count,digest.hexdigest()


def roundtrip_differences(c,schema,table,frame,cols,keys):
    """Bounded, keyed diagnostics for a failed SQL roundtrip; never changes data."""
    names=[col['name'] for col in cols]
    select=[f"CONVERT(varchar(33),{ident(col['name'])},126)" if col['type']=='datetime2' else ident(col['name']) for col in cols]
    cursor=c.cursor()
    cursor.execute('SELECT '+','.join(select)+' FROM '+ident(schema)+'.'+ident(table)+' ORDER BY '+','.join(map(ident,keys)))
    differences=[]
    for expected in frame.sort_values(keys)[names].itertuples(index=False,name=None):
        actual=cursor.fetchone()
        if actual is None:return differences+[{'error':'SQL rows ended early'}]
        for index,col in enumerate(cols):
            left,right=wire(expected[index],col),wire(actual[index],col)
            if isinstance(left,float):left=left.hex()
            if isinstance(right,float):right=right.hex()
            if left!=right:
                differences.append({'key':{key:str(expected[names.index(key)]) for key in keys},'column':col['name'],'expected':left,'actual':right})
                if len(differences)==5:return differences
    return differences


def baseline_snapshot(c,contracts,views):
    result={}
    for table,(cols,keys) in contracts.items():
        result[table]=table_digest(c,'silver',table,cols,keys)
        print('Baseline fingerprint',table,flush=True)
    result['view_definitions']=hashlib.sha256(json.dumps(views,sort_keys=True).encode()).hexdigest()
    result['objects']=[tuple(row) for row in c.execute("SELECT object_id,name,type,CONVERT(varchar(33),modify_date,126) FROM sys.objects WHERE schema_id IN (SCHEMA_ID('silver'),SCHEMA_ID('gold')) ORDER BY object_id")]
    return result


def create_table(c,schema,table,cols,keys):
    guard(c)
    if schema not in ('candidate_silver','candidate_evidence'):raise ValueError('Baseline writes forbidden')
    if c.execute('SELECT OBJECT_ID(?)',schema+'.'+table).fetchone()[0] is not None:
        raise RuntimeError('Table already exists; overwrite refused')
    definitions=[ident(col['name'])+' '+sql_type(col)+(' NULL' if col['nullable'] else ' NOT NULL') for col in cols]
    definitions.append('CONSTRAINT '+ident('PK_'+schema+'_'+table)+' PRIMARY KEY CLUSTERED ('+','.join(map(ident,keys))+')')
    c.execute('CREATE TABLE '+ident(schema)+'.'+ident(table)+' ('+','.join(definitions)+')')


def load_once(c,schema,table,frame,cols,keys,expected_hash):
    guard(c)
    if schema not in ('candidate_silver','candidate_evidence'):raise ValueError('Baseline writes forbidden')
    count=c.execute('SELECT COUNT_BIG(*) FROM '+ident(schema)+'.'+ident(table)).fetchone()[0]
    if count:
        if table_digest(c,schema,table,cols,keys)==(len(frame),expected_hash):return 'IDENTICAL_NO_OP'
        raise RuntimeError(f'{schema}.{table}: existing data differ; no replacement or append')
    require_key(frame,keys)
    names=[col['name'] for col in cols]
    if set(names)!=set(frame.columns):raise ValueError('Output schema drift')
    placeholders=[];sizes=[]
    for col in cols:
        kind=col['type']
        if kind in ('decimal','numeric','money','smallmoney'):
            placeholders.append(f'CONVERT({sql_type(col)},?)');sizes.append((pyodbc.SQL_WVARCHAR,col['precision']+5,0))
        elif kind in ('date','datetime2'):
            placeholders.append(f'CONVERT({sql_type(col)},?,126)');sizes.append((pyodbc.SQL_WVARCHAR,33,0))
        elif kind in ('nvarchar','nchar','varchar','char'):
            maximum=max([1]+[len(v) for v in frame[col['name']].dropna()])
            placeholders.append('?');sizes.append((pyodbc.SQL_WVARCHAR,maximum,0))
        elif kind=='bit':placeholders.append('?');sizes.append((pyodbc.SQL_BIT,0,0))
        elif kind in ('float','real'):placeholders.append('?');sizes.append((pyodbc.SQL_DOUBLE,0,0))
        else:placeholders.append('?');sizes.append((pyodbc.SQL_BIGINT,0,0))
    sql='INSERT INTO '+ident(schema)+'.'+ident(table)+' ('+','.join(map(ident,names))+') VALUES ('+','.join(placeholders)+')'
    cursor=c.cursor();cursor.fast_executemany=True;cursor.setinputsizes(sizes)
    batch=[]
    for row in frame[names].itertuples(index=False,name=None):
        batch.append(tuple(wire(value,col) for value,col in zip(row,cols)))
        if len(batch)==500:cursor.executemany(sql,batch);batch=[]
    if batch:cursor.executemany(sql,batch)
    if table_digest(c,schema,table,cols,keys)!=(len(frame),expected_hash):
        differences=roundtrip_differences(c,schema,table,frame,cols,keys)
        raise ValueError(f'{table}: SQL roundtrip mismatch; transaction must roll back; examples={differences}')
    return 'LOADED_AND_RECONCILED'


def verify_committed():
    """Independent connection, SELECT-only verification of the committed run."""
    result_path=BASE/'tests/etl_test_result.json'
    result=json.loads(result_path.read_text(encoding='utf8'))
    if result.get('status')!='PASS' or not result.get('committed'):
        raise RuntimeError('No successful committed integration result to verify')
    checks={'status':'RUNNING','checked_utc':datetime.datetime.now(datetime.timezone.utc).isoformat()}
    c=pyodbc.connect('DRIVER={ODBC Driver 18 for SQL Server};SERVER=OMAR\\SQLEXPRESS;DATABASE=WWI_Cleaning_Test;Trusted_Connection=yes;TrustServerCertificate=yes',autocommit=True,timeout=20)
    try:
        guard(c)
        tables={r[0] for r in c.execute("SELECT name FROM sys.tables WHERE schema_id=SCHEMA_ID('candidate_silver')")}
        assert tables==set(result['silver']) and len(tables)==31
        for table,expected in result['silver'].items():
            cols=metadata(c,'candidate_silver',table)
            assert cols==metadata(c,'silver',table),table+': schema drift'
            collations=list(c.execute("SELECT c.name,c.collation_name FROM sys.columns c WHERE c.object_id=OBJECT_ID(?) ORDER BY c.column_id",'candidate_silver.'+table))
            baseline_collations=list(c.execute("SELECT c.name,c.collation_name FROM sys.columns c WHERE c.object_id=OBJECT_ID(?) ORDER BY c.column_id",'silver.'+table))
            assert [tuple(r) for r in collations]==[tuple(r) for r in baseline_collations],table+': collation drift'
            keys=[r[0] for r in c.execute("""SELECT col.name FROM sys.indexes i
                JOIN sys.index_columns ic ON i.object_id=ic.object_id AND i.index_id=ic.index_id
                JOIN sys.columns col ON col.object_id=ic.object_id AND col.column_id=ic.column_id
                WHERE i.is_primary_key=1 AND i.object_id=OBJECT_ID(?) ORDER BY ic.key_ordinal""",'candidate_silver.'+table)]
            assert keys==expected['key'],table+': primary key drift'
            assert table_digest(c,'candidate_silver',table,cols,keys)==(expected['rows'],expected['sha256']),table+': persisted values differ'
        checks['silver']='PASS: 31 persisted hashes, row counts, schemas and primary keys'
        foreign_keys=list(c.execute("SELECT is_disabled,is_not_trusted FROM sys.foreign_keys WHERE schema_id=SCHEMA_ID('candidate_silver')"))
        assert len(foreign_keys)==80 and all(not disabled and not untrusted for disabled,untrusted in foreign_keys)
        checks['foreign_keys']='PASS: 80 enabled and trusted'
        views={r[0]:r[1] for r in c.execute("SELECT v.name,m.definition FROM sys.views v JOIN sys.sql_modules m ON m.object_id=v.object_id WHERE v.schema_id=SCHEMA_ID('candidate_gold')")}
        assert set(views)==set(GRAINS)
        for name,definition in views.items():
            baseline=c.execute('SELECT OBJECT_DEFINITION(OBJECT_ID(?))','gold.'+name).fetchone()[0]
            expected=re.sub(r'\bsilver\.', '[candidate_silver].',baseline,flags=re.I)
            expected=re.sub(r'\bgold\.', '[candidate_gold].',expected,flags=re.I)
            assert definition==expected,name+': definition drift'
            count=c.execute('SELECT COUNT_BIG(*) FROM candidate_gold.'+ident(name)).fetchone()[0]
            assert count==result['gold'][name]['rows'],name+': row count drift'
        checks['gold']='PASS: all 18 persisted views execute; definitions and row counts match'
        quantities={
            'ordered_sales_units':('SELECT SUM(CONVERT(bigint,Quantity)) FROM candidate_gold.vw_OrderLine','SELECT SUM(CONVERT(bigint,Quantity)) FROM bronze.OrderLines'),
            'picked_sales_units':('SELECT SUM(CONVERT(bigint,PickedQuantity)) FROM candidate_gold.vw_OrderLine','SELECT SUM(CONVERT(bigint,PickedQuantity)) FROM bronze.OrderLines'),
            'unmet_sales_units':('SELECT SUM(CONVERT(bigint,UnmetUnits)) FROM candidate_gold.vw_OrderLine','SELECT SUM(CONVERT(bigint,Quantity)-PickedQuantity) FROM bronze.OrderLines'),
            'ordered_purchase_units':('SELECT SUM(CONVERT(bigint,OrderedUnits)) FROM candidate_gold.vw_PurchaseLine','SELECT SUM(CONVERT(bigint,l.OrderedOuters)*i.QuantityPerOuter) FROM bronze.PurchaseOrderLines l JOIN bronze.StockItems i ON l.StockItemID=i.StockItemID'),
            'received_purchase_units':('SELECT SUM(CONVERT(bigint,ReceivedUnits)) FROM candidate_gold.vw_PurchaseLine','SELECT SUM(CONVERT(bigint,l.ReceivedOuters)*i.QuantityPerOuter) FROM bronze.PurchaseOrderLines l JOIN bronze.StockItems i ON l.StockItemID=i.StockItemID'),
            'stock_issues_vs_invoiced_units':('SELECT -SUM(Quantity) FROM candidate_gold.vw_StockMovement WHERE TransactionTypeID=10','SELECT SUM(CONVERT(bigint,Quantity)) FROM bronze.InvoiceLines'),
            'stock_receipts_vs_received_units':('SELECT SUM(Quantity) FROM candidate_gold.vw_StockMovement WHERE TransactionTypeID=11','SELECT SUM(CONVERT(bigint,l.ReceivedOuters)*i.QuantityPerOuter) FROM bronze.PurchaseOrderLines l JOIN bronze.StockItems i ON l.StockItemID=i.StockItemID'),
        }
        checks['transaction_type_labels']={str(row[0]):row[1] for row in c.execute('SELECT TransactionTypeID,TransactionTypeName FROM candidate_silver.TransactionTypes WHERE TransactionTypeID IN (10,11)')}
        checks['quantity_reconciliation']={}
        for name,(actual,expected) in quantities.items():
            left=c.execute(actual).fetchone()[0];right=c.execute(expected).fetchone()[0]
            assert left==right,f'{name}: {left} != {right}'
            checks['quantity_reconciliation'][name]={'status':'PASS','value':str(left)}
        cols=metadata(c,'candidate_evidence','InvoiceSourceFields')
        expected=result['invoice_evidence']
        assert table_digest(c,'candidate_evidence','InvoiceSourceFields',cols,['InvoiceID'])==(expected['rows'],expected['sha256'])
        checks['invoice_evidence']='PASS: persisted keyed evidence hash and row count'
        checks['status']='PASS'
    except Exception as error:
        checks['status']='FAIL';checks['error']=f'{type(error).__name__}: {error}'
        raise
    finally:
        c.close();result['post_commit_verification']=checks
        result_path.write_text(json.dumps(result,indent=2,ensure_ascii=False,default=str)+'\n',encoding='utf8')
        print(json.dumps(checks,indent=2),flush=True)


def main():
    parser=argparse.ArgumentParser()
    mode=parser.add_mutually_exclusive_group()
    mode.add_argument('--execute',action='store_true');mode.add_argument('--verify',action='store_true')
    args=parser.parse_args()
    if args.verify:
        verify_committed();return
    if not args.execute:raise SystemExit('No writes. Explicit --execute required for approved WWI_Cleaning_Test only.')
    result={'database':DATABASE,'started_utc':datetime.datetime.now(datetime.timezone.utc).isoformat(),'status':'RUNNING','components':{},'silver':{},'gold':{},'metrics':{}}
    result_path=BASE/'tests/etl_test_result.json'
    if result_path.exists():
        previous=json.loads(result_path.read_text(encoding='utf8'))
        result['previous_attempts']=previous.get('previous_attempts',[])+[
            {key:previous.get(key) for key in ('started_utc','finished_utc','status','committed','error')}
        ]
    c=pyodbc.connect('DRIVER={ODBC Driver 18 for SQL Server};SERVER=OMAR\\SQLEXPRESS;DATABASE=WWI_Cleaning_Test;Trusted_Connection=yes;TrustServerCertificate=yes',autocommit=False,timeout=20)
    committed=False
    try:
        guard(c)
        for schema in SCHEMAS:
            if c.execute('SELECT SCHEMA_ID(?)',schema).fetchone()[0] is not None:raise RuntimeError('Existing candidate schema: no automatic overwrite/retry')
        names=[r[0] for r in c.execute("SELECT name FROM sys.tables WHERE schema_id=SCHEMA_ID('silver') ORDER BY name")]
        if len(names)!=31:raise ValueError('Expected 31 baseline Silver tables')
        unsupported=c.execute("SELECT COUNT(*) FROM sys.columns c JOIN sys.tables t ON c.object_id=t.object_id WHERE t.schema_id=SCHEMA_ID('silver') AND (c.is_identity=1 OR c.is_computed=1 OR c.default_object_id<>0)").fetchone()[0]
        assert unsupported==0,'Unexpected identity/computed/default definitions'
        indexes=[tuple(r) for r in c.execute("SELECT i.type_desc,i.is_primary_key,i.is_unique FROM sys.indexes i JOIN sys.tables t ON i.object_id=t.object_id WHERE t.schema_id=SCHEMA_ID('silver')")]
        assert len(indexes)==31 and all(row==('CLUSTERED',True,True) for row in indexes),'Unexpected index contracts'
        assert c.execute("SELECT COUNT(*) FROM sys.check_constraints WHERE schema_id=SCHEMA_ID('silver')").fetchone()[0]==0
        contracts={}
        for table in names:
            key=primary_key(c,table);contracts[table]=(metadata(c,'silver',table),[key] if isinstance(key,str) else key)
        views={r[0]:r[1] for r in c.execute("SELECT v.name,m.definition FROM sys.views v JOIN sys.sql_modules m ON m.object_id=v.object_id WHERE v.schema_id=SCHEMA_ID('gold')")}
        assert set(views)==set(GRAINS)
        print('Fingerprinting untouched baseline Silver/Gold',flush=True)
        before=baseline_snapshot(c,contracts,views)
        raw=BronzeInputs(c);outputs={};evidence=None
        for component,attributes in COMPONENTS.items():
            state,cells=run_transform(component,raw)
            frames=state['pass_through'] if component=='pass_through' else {TABLES[a]:getattr(state['tables'],a) for a in attributes}
            if component=='invoices_cleaning':
                frames['Invoices']=state['invoices_silver'];evidence=state['invoice_source_evidence']
                canonical=state['tables'].invoices
                rebuilt=frames['Invoices'].merge(evidence,on='InvoiceID',validate='one_to_one')
                pd.testing.assert_frame_equal(canonical,rebuilt[canonical.columns])
            for table,frame in frames.items():
                assert table not in outputs
                key=contracts[table][1];require_key(frame,key)
                attr=next(a for a,t in TABLES.items() if t==table)
                compare_common(raw[attr],frame,key,table)
                outputs[table]=frame
            result['components'][component]={'status':'PASS','outputs':list(frames),'cells':cells}
            print('Transformed',component,flush=True)
        assert set(outputs)==set(contracts)
        # All writes below are to new candidate schemas; baseline objects never change.
        c.execute('SET XACT_ABORT ON')
        for schema in SCHEMAS:guard(c);c.execute('CREATE SCHEMA '+ident(schema))
        hashes={}
        for table,frame in outputs.items():
            cols,keys=contracts[table];hashes[table]=frame_digest(frame,cols,keys)
            create_table(c,'candidate_silver',table,cols,keys)
            status=load_once(c,'candidate_silver',table,frame,cols,keys,hashes[table])
            assert metadata(c,'candidate_silver',table)==cols,'SQL schema mismatch'
            result['silver'][table]={'status':'PASS','rows':len(frame),'sha256':hashes[table],'load':status,'key':keys}
            print('SQL roundtrip PASS',table,len(frame),flush=True)
        cols=[col for col in metadata(c,'bronze','Invoices') if col['name'] in evidence.columns]
        evidence=evidence[[col['name'] for col in cols]]
        evidence_hash=frame_digest(evidence,cols,['InvoiceID'])
        create_table(c,'candidate_evidence','InvoiceSourceFields',cols,['InvoiceID'])
        load_once(c,'candidate_evidence','InvoiceSourceFields',evidence,cols,['InvoiceID'],evidence_hash)
        result['invoice_evidence']={'status':'PASS','rows':len(evidence),'sha256':evidence_hash}
        relationships=[tuple(r) for r in c.execute("""SELECT pt.name,pc.name,rt.name,rc.name FROM WideWorldImporters.sys.foreign_key_columns fk
        JOIN WideWorldImporters.sys.tables pt ON pt.object_id=fk.parent_object_id
        JOIN WideWorldImporters.sys.columns pc ON pc.object_id=fk.parent_object_id AND pc.column_id=fk.parent_column_id
        JOIN WideWorldImporters.sys.tables rt ON rt.object_id=fk.referenced_object_id
        JOIN WideWorldImporters.sys.columns rc ON rc.object_id=fk.referenced_object_id AND rc.column_id=fk.referenced_column_id""")]
        included=0
        for child,col,parent,key in relationships:
            if child in outputs and parent in outputs and col in outputs[child] and key in outputs[parent]:
                included+=1;guard(c)
                c.execute('ALTER TABLE [candidate_silver].'+ident(child)+' WITH CHECK ADD CONSTRAINT '+ident('FK_test_'+str(included))+' FOREIGN KEY ('+ident(col)+') REFERENCES [candidate_silver].'+ident(parent)+' ('+ident(key)+')')
        assert included==80
        result['foreign_keys']={'trusted_enabled':included,'outside_projection':len(relationships)-included}
        assert c.execute("SELECT COUNT(*) FROM sys.foreign_keys WHERE schema_id=SCHEMA_ID('candidate_silver') AND (is_disabled=1 OR is_not_trusted=1)").fetchone()[0]==0
        for view,definition in views.items():
            if not re.match(r'\s*CREATE\s+VIEW\s+gold\.',definition,re.I):raise ValueError('Unexpected Gold definition format')
            if re.search(r'\b(USE|DROP|ALTER|DELETE|UPDATE|INSERT|MERGE|TRUNCATE)\b',definition,re.I):raise ValueError('Unexpected non-view SQL')
            definition=re.sub(r'\bsilver\.', '[candidate_silver].',definition,flags=re.I)
            definition=re.sub(r'\bgold\.', '[candidate_gold].',definition,flags=re.I)
            guard(c);c.execute(definition)
            table,key=GRAINS[view];ref='[candidate_gold].'+ident(view)
            count=c.execute('SELECT COUNT_BIG(*) FROM '+ref).fetchone()[0]
            assert count==len(outputs[table]),f'{view}: join amplification or row loss'
            assert c.execute('SELECT COUNT_BIG(*) FROM (SELECT '+ident(key)+' FROM '+ref+' GROUP BY '+ident(key)+' HAVING COUNT_BIG(*)>1 OR '+ident(key)+' IS NULL) d').fetchone()[0]==0
            result['gold'][view]={'status':'PASS','rows':count,'grain':key}
        metrics={
            'invoice_net':('SELECT SUM(BilledNet) FROM candidate_gold.vw_InvoiceLine','SELECT SUM(ExtendedPrice-TaxAmount) FROM bronze.InvoiceLines'),
            'profit':('SELECT SUM(LineProfit) FROM candidate_gold.vw_InvoiceLine','SELECT SUM(LineProfit) FROM bronze.InvoiceLines'),
            'invoice_gross':('SELECT SUM(ExtendedPrice) FROM candidate_gold.vw_InvoiceLine','SELECT SUM(ExtendedPrice) FROM bronze.InvoiceLines'),
            'invoice_tax':('SELECT SUM(TaxAmount) FROM candidate_gold.vw_InvoiceLine','SELECT SUM(TaxAmount) FROM bronze.InvoiceLines'),
            'order_net':('SELECT SUM(LineValueNet) FROM candidate_gold.vw_OrderLine','SELECT SUM(CONVERT(decimal(28,2),Quantity)*UnitPrice) FROM bronze.OrderLines'),
            'purchase_ordered_net':('SELECT SUM(OrderedValueNet) FROM candidate_gold.vw_PurchaseLine','SELECT SUM(CONVERT(decimal(28,2),OrderedOuters)*ExpectedUnitPricePerOuter) FROM bronze.PurchaseOrderLines'),
            'purchase_received_net':('SELECT SUM(ReceivedValueNet) FROM candidate_gold.vw_PurchaseLine','SELECT SUM(CONVERT(decimal(28,2),ReceivedOuters)*ExpectedUnitPricePerOuter) FROM bronze.PurchaseOrderLines'),
            'stock_cost':('SELECT SUM(StockValueAtCost) FROM candidate_gold.vw_ItemMaster','SELECT SUM(CONVERT(decimal(28,2),QuantityOnHand)*LastCostPrice) FROM bronze.StockItemHoldings'),
            'signed_stock_quantity':('SELECT SUM(Quantity) FROM candidate_gold.vw_StockMovement','SELECT SUM(Quantity) FROM bronze.StockItemTransactions'),
            'negative_profit_count':('SELECT COUNT_BIG(*) FROM candidate_gold.vw_InvoiceLine WHERE LineProfit<0','SELECT COUNT_BIG(*) FROM bronze.InvoiceLines WHERE LineProfit<0'),
            'observed_deliveries':('SELECT COUNT_BIG(*) FROM candidate_silver.Invoices WHERE DeliveryNotObservable=0','SELECT COUNT_BIG(*) FROM bronze.Invoices WHERE ConfirmedDeliveryTime IS NOT NULL'),
            'on_time_deliveries':('SELECT COUNT_BIG(*) FROM candidate_silver.Invoices WHERE IsOnTime=1', 'SELECT COUNT_BIG(*) FROM bronze.Invoices i JOIN bronze.Orders o ON i.OrderID=o.OrderID WHERE CONVERT(date,i.ConfirmedDeliveryTime)<=o.ExpectedDeliveryDate'),
        }
        for name,(actual,expected) in metrics.items():
            a=c.execute(actual).fetchone()[0];b=c.execute(expected).fetchone()[0]
            if a!=b:raise ValueError(f'{name}: {a} != {b}')
            result['metrics'][name]={'status':'PASS','value':str(a)}
        null_orders=[r[0] for r in c.execute('SELECT PurchaseOrderID FROM candidate_silver.PurchaseOrders WHERE InvoicedNet IS NULL ORDER BY PurchaseOrderID')]
        assert null_orders==[2073,2074];result['unknown_supplier_invoices']=null_orders
        gaps=c.execute('SELECT COUNT(*) FROM candidate_silver.StockItemHoldings h JOIN (SELECT StockItemID,SUM(Quantity) q FROM candidate_silver.StockItemTransactions GROUP BY StockItemID) m ON h.StockItemID=m.StockItemID WHERE h.QuantityOnHand<>m.q').fetchone()[0]
        assert gaps==227;result['inventory_business_confirmation']=gaps
        # A second request with identical frames must not INSERT, append or overwrite.
        for table,frame in outputs.items():
            cols,keys=contracts[table]
            assert load_once(c,'candidate_silver',table,frame,cols,keys,hashes[table])=='IDENTICAL_NO_OP'
        result['loader_repeatability']='PASS: 31 identical no-op reload requests'
        for component,attributes in COMPONENTS.items():
            state,_=run_transform(component,raw)
            again=state['pass_through'] if component=='pass_through' else {TABLES[a]:getattr(state['tables'],a) for a in attributes}
            if component=='invoices_cleaning':again['Invoices']=state['invoices_silver']
            for table,frame in again.items():
                assert frame_digest(frame,*contracts[table])==hashes[table],f'{component}: nondeterministic output'
        result['transform_repeatability']='PASS: all 14 components repeated from unchanged input snapshot'
        current_views={r[0]:r[1] for r in c.execute("SELECT v.name,m.definition FROM sys.views v JOIN sys.sql_modules m ON m.object_id=v.object_id WHERE v.schema_id=SCHEMA_ID('gold')")}
        assert baseline_snapshot(c,contracts,current_views)==before,'Baseline changed: rollback required'
        result['baseline_preservation']='PASS: 31 complete baseline content hashes, object metadata and 18 view definitions unchanged'
        guard(c);c.commit();committed=True
        result['status']='PASS';result['committed']=True
        result['limitations']=['Technical test only; scope and business semantics require team approval.', 'Guarded notebook setup/save cells were not executed; controlled runner reused their transformation cells.', 'Only WWI_Cleaning_Test received writes. Existing source/audit databases were not written.']
    except Exception as error:
        c.rollback();result['status']='FAIL';result['error']=f'{type(error).__name__}: {error}';result['committed']=committed
        print('FAILED; candidate transaction rolled back:',result['error'],flush=True)
        raise
    finally:
        c.close();result['finished_utc']=datetime.datetime.now(datetime.timezone.utc).isoformat()
        result_path.write_text(json.dumps(result,indent=2,ensure_ascii=False,default=str)+'\n',encoding='utf8')
        print('Result:',result_path,flush=True)


if __name__=='__main__':main()
