"""Offline regressions. No database connection or writes."""
from pathlib import Path
from decimal import Decimal as D
import sys
import unittest
from unittest.mock import patch, MagicMock
import pandas as pd

BASE = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(BASE))
sys.path.insert(0, str(BASE.parents[1] / "06_ETL_and_Data_Warehouse/source/OOB"))
from corrections import validate_customers, reconcile_supplier_invoices, invoice_line_amounts
from silver_plan import prepare_insert, execute_load, sql_value
from database_connection import DatabaseConnection
from contracts import project_invoice_contract, INVOICE_EVIDENCE, INVOICE_SILVER_COLUMNS
from corrections import require_key
from validate_components import integer_total


class CandidateTests(unittest.TestCase):
    def test_integer_quantity_reconciliation(self):
        quantities=pd.Series([4,5],dtype='Int64')
        total=integer_total(quantities)
        self.assertIs(type(total),int)
        self.assertEqual(D('9.000'),total)
        self.assertEqual(integer_total(pd.Series([2**62,2**62],dtype='Int64')),2**63)
        for invalid in [pd.Series([1,None],dtype='Int64'),pd.Series([1.5])]:
            with self.assertRaises(ValueError):integer_total(invalid)

    def test_composite_key_and_planner(self):
        frame=pd.DataFrame({'StockItemID':[1,1,2],'StockGroupID':[1,2,1]})
        keys=['StockItemID','StockGroupID']
        require_key(frame,keys)  # repeated individual FK values are legitimate
        columns=[{'name':name,'type':'int','nullable':False} for name in keys]
        _,rows=prepare_insert('StockItemStockGroups',frame,columns,keys)
        self.assertEqual(rows,[(1,1),(1,2),(2,1)])
        with self.assertRaises(ValueError):require_key(pd.concat([frame,frame.iloc[:1]]),keys)
        frame.loc[0,'StockGroupID']=None
        with self.assertRaises(ValueError):require_key(frame,keys)

    def test_invoice_projection_is_lossless(self):
        frame=pd.DataFrame({name:[None] for name in [*INVOICE_SILVER_COLUMNS,*INVOICE_EVIDENCE]})
        frame['InvoiceID']=1; frame['IsCreditNote']=True; frame['CreditNoteReason']='returned'
        frame['DeliveryRun']=''; frame['ReturnedDeliveryData']='{"event":"delivered"}'
        original=frame.copy(deep=True)
        silver,evidence=project_invoice_contract(frame)
        self.assertEqual(tuple(silver.columns),INVOICE_SILVER_COLUMNS)
        self.assertTrue(evidence.IsCreditNote.iloc[0])
        joined=silver.merge(evidence,on='InvoiceID',validate='one_to_one')
        pd.testing.assert_frame_equal(joined[frame.columns],frame)
        pd.testing.assert_frame_equal(frame,original)
        pd.testing.assert_frame_equal(silver,project_invoice_contract(frame)[0])

    def test_invoice_projection_rejects_unexpected_loss(self):
        frame=pd.DataFrame({name:[None] for name in [*INVOICE_SILVER_COLUMNS,*INVOICE_EVIDENCE]})
        frame['InvoiceID']=1
        for invalid in [frame.assign(NewField=1),frame.drop(columns='CreditNoteReason'),pd.concat([frame,frame])]:
            with self.assertRaises(ValueError):project_invoice_contract(invalid)

    def customers(self):
        return pd.DataFrame({"CustomerID":[100,200], "BillToCustomerID":[100,100], "BuyingGroupID":pd.array([1,None],dtype="Int64")})

    def test_buying_group_correct_domain(self):
        customers=self.customers()
        self.assertFalse(customers["BuyingGroupID"].dropna().isin(customers["CustomerID"]).all())
        validate_customers(customers,pd.DataFrame({"BuyingGroupID":[1]}))
        self.assertEqual(customers["CustomerID"].tolist(),[100,200])

    def test_wrong_gate_false_pass_is_rejected(self):
        customers=self.customers(); customers.loc[0,"BuyingGroupID"]=100
        self.assertTrue(customers["BuyingGroupID"].dropna().isin(customers["CustomerID"]).all())
        with self.assertRaises(ValueError): validate_customers(customers,pd.DataFrame({"BuyingGroupID":[1]}))

    def inputs(self):
        orders=pd.DataFrame({"PurchaseOrderID":[1,2,3,4],"SupplierID":[9]*4,"ReceivedValueNet":[D('0'),D('20'),D('30'),D('0.30')]})
        ledger=pd.DataFrame({"SupplierTransactionID":[10,11,12,13,14],"PurchaseOrderID":pd.array([1,3,4,4,None],dtype="Int64"),"SupplierID":[9]*5,"TransactionTypeID":[5]*5,"AmountExcludingTax":[D(0),None,D('0.10'),D('0.20'),D(3)]})
        return orders,ledger

    def test_invoice_null_zero_unmatched_and_multiple(self):
        orders,ledger=self.inputs(); raw=orders.copy(deep=True)
        output,evidence,unlinked=reconcile_supplier_invoices(orders,ledger)
        self.assertEqual(evidence.InvoiceMatchStatus.tolist(),['ACTUAL_ZERO','UNMATCHED','MISSING_AMOUNT','MATCHED'])
        self.assertEqual(output.InvoicedNet.iloc[0],D(0))
        self.assertTrue(pd.isna(output.InvoicedNet.iloc[1]))
        self.assertTrue(pd.isna(output.PriceVarianceNet.iloc[2]))
        self.assertEqual(output.InvoicedNet.iloc[3],D('0.30'))
        self.assertEqual(output.PriceVarianceNet.iloc[3],D(0))
        self.assertEqual(len(unlinked),1)
        pd.testing.assert_frame_equal(orders,raw)
        pd.testing.assert_frame_equal(output,reconcile_supplier_invoices(output,ledger)[0])

    def test_partial_missing_group_is_unknown(self):
        orders,ledger=self.inputs(); ledger.loc[2,'AmountExcludingTax']=None
        output,evidence,_=reconcile_supplier_invoices(orders,ledger)
        self.assertTrue(pd.isna(output.InvoicedNet.iloc[3]))
        self.assertEqual(evidence.InvoiceMatchStatus.iloc[3],'MISSING_AMOUNT')

    def test_empty_ledger(self):
        orders,ledger=self.inputs()
        output,evidence,_=reconcile_supplier_invoices(orders,ledger.iloc[:0])
        self.assertTrue(output.InvoicedNet.isna().all())
        self.assertTrue(evidence.InvoiceMatchStatus.eq('UNMATCHED').all())

    def test_invalid_financial_values_and_references_fail(self):
        for value in [0.1,float('nan'),'bad',D('Infinity'),D('NaN')]:
            orders,ledger=self.inputs(); ledger.loc[0,'AmountExcludingTax']=value
            with self.assertRaises(ValueError): reconcile_supplier_invoices(orders,ledger)
        orders,ledger=self.inputs(); ledger.loc[0,'PurchaseOrderID']=999
        with self.assertRaises(ValueError): reconcile_supplier_invoices(orders,ledger)
        orders,ledger=self.inputs(); ledger.loc[0,'SupplierID']=8
        with self.assertRaises(ValueError): reconcile_supplier_invoices(orders,ledger)

    def test_duplicate_keys_fail(self):
        orders,ledger=self.inputs()
        with self.assertRaises(ValueError): reconcile_supplier_invoices(pd.concat([orders,orders.iloc[:1]]),ledger)
        with self.assertRaises(ValueError): reconcile_supplier_invoices(orders,pd.concat([ledger,ledger.iloc[:1]]))
        customers=self.customers(); customers.loc[0,'CustomerID']=None
        with self.assertRaises(ValueError): validate_customers(customers,pd.DataFrame({'BuyingGroupID':[1]}))

    def test_invoice_precision_and_negative_profit(self):
        lines=pd.DataFrame({'InvoiceLineID':[1], 'UnitPrice':[D('0.10')], 'TaxRate':[D('15.000')],
                            'TaxAmount':[D('0.03')], 'LineProfit':[D('-0.01')], 'ExtendedPrice':[D('0.23')]})
        result=invoice_line_amounts(lines)
        self.assertEqual(result.BilledNet.iloc[0],D('0.20'))
        self.assertTrue(result.IsLossLine.iloc[0])
        pd.testing.assert_frame_equal(result[lines.columns],lines)
        pd.testing.assert_frame_equal(result,invoice_line_amounts(result))

    def schema(self):
        return [{'name':'ID','type':'int','nullable':False},
                {'name':'Amount','type':'decimal','precision':18,'scale':2,'nullable':True}]

    def test_loader_plan_preserves_exact_parameters_and_reorders_only_columns(self):
        frame=pd.DataFrame({'Amount':[D('9999999999999999.99'),None],'ID':[1,2]})
        sql,rows=prepare_insert('Example',frame,self.schema(),'ID')
        self.assertTrue(sql.startswith('INSERT INTO [silver].[Example]'))
        self.assertEqual(rows,[(1,D('9999999999999999.99')),(2,None)])
        self.assertEqual((sql,rows),prepare_insert('Example',frame,self.schema(),'ID'))

    def test_loader_refuses_schema_loss_and_nonempty_targets(self):
        frame=pd.DataFrame({'ID':[1],'Amount':[D('1.00')]})
        for bad in [frame.drop(columns='Amount'),frame.assign(Extra=1),pd.concat([frame,frame])]:
            with self.assertRaises(ValueError): prepare_insert('Example',bad,self.schema(),'ID')
        with self.assertRaises(ValueError): prepare_insert('Example',frame,self.schema(),'ID',existing_rows=1)
        with self.assertRaises(ValueError): prepare_insert('Example',frame,self.schema(),'ID',foreign_keys=[('ID',pd.DataFrame({'ID':[2]}),'ID')])

    def test_loader_rejects_lossy_conversions(self):
        for value in [D('1.001'),D('10000000000000000'),0.1,D('NaN')]:
            frame=pd.DataFrame({'ID':[1],'Amount':[value]})
            if isinstance(value,D) and value.is_nan():
                # NaN is missing to pandas; SQL NULL is allowed only by explicit nullability.
                schema=self.schema();schema[1]['nullable']=False
            else: schema=self.schema()
            with self.assertRaises(ValueError): prepare_insert('Example',frame,schema,'ID')
        with self.assertRaises(ValueError): sql_value(1.5,{'name':'ID','type':'int','nullable':False})

    def test_datetime2_precision_preserved(self):
        column={'name':'When','type':'datetime2','nullable':True,'scale':7}
        stamp=pd.Timestamp('2016-01-01T12:00:00.1234567')
        self.assertEqual(sql_value(stamp,column),'2016-01-01T12:00:00.123456700')
        with self.assertRaises(ValueError): sql_value(stamp,{**column,'scale':6})
        sentinel='9999-12-31T23:59:59.9999999'
        self.assertEqual(sql_value(sentinel,column),sentinel)
        with self.assertRaises(ValueError): sql_value(sentinel,{**column,'scale':6})
        with self.assertRaises(ValueError): sql_value('2016-02-30T00:00:00',column)

    def test_sql_read_preserves_decimal_and_both_writers_block(self):
        db=DatabaseConnection.__new__(DatabaseConnection);db.engine=MagicMock()
        with patch('database_connection.pd.read_sql') as read:
            db.load('SELECT 1'); self.assertIs(read.call_args.kwargs['coerce_float'],False)
        with self.assertRaises(RuntimeError): db.save_silver('Example',object())
        with self.assertRaises(RuntimeError): execute_load(object())
        db.engine.begin.assert_not_called()


if __name__=='__main__': unittest.main(verbosity=2)
