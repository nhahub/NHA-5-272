"""Offline tests for the isolated SQL integration loader; no SQL connection."""
from pathlib import Path
from decimal import Decimal
import sys
import unittest
from unittest.mock import MagicMock, patch
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from test_etl import guard, wire, canonical_value, frame_digest, load_once, create_table


class LoaderTests(unittest.TestCase):
    def test_guard_rejects_protected_databases(self):
        for database in ['WideWorldImporters', 'WideWorldImportersDW', 'WWI_Ahmed_Audit']:
            connection = MagicMock()
            connection.execute.return_value.fetchone.return_value = ('OMAR\\SQLEXPRESS', database)
            with self.assertRaises(RuntimeError):
                guard(connection)

    def test_guard_accepts_only_test_server_and_database(self):
        connection = MagicMock()
        connection.execute.return_value.fetchone.return_value = ('OMAR\\SQLEXPRESS', 'WWI_Cleaning_Test')
        guard(connection)
        connection.execute.return_value.fetchone.return_value = ('OTHER', 'WWI_Cleaning_Test')
        with self.assertRaises(RuntimeError):
            guard(connection)

    def test_exact_decimal_and_null_wire_values(self):
        column = dict(name='Amount', type='decimal', nullable=True, precision=18, scale=2)
        self.assertEqual(wire(Decimal('-1234567890123456.78'), column), '-1234567890123456.78')
        self.assertEqual(wire(Decimal('0'), column), '0.00')
        self.assertIsNone(wire(None, column))
        for value in [0.1, Decimal('1.001')]:
            with self.assertRaises(ValueError):
                wire(value, column)

    def test_datetime2_seventh_digit_and_sentinel(self):
        column = dict(name='ValidTo', type='datetime2', nullable=True, scale=7)
        value = '9999-12-31T23:59:59.9999999'
        self.assertEqual(wire(value, column), value)
        self.assertEqual(wire(pd.Timestamp('2020-01-01T01:02:03.123456700'), column), '2020-01-01T01:02:03.1234567')
        with self.assertRaises(ValueError):
            wire(pd.Timestamp('2020-01-01T01:02:03.123456789'), column)

    def test_pandas_nullable_boolean_scalars(self):
        column = dict(name='ReferencedInFacts', type='bit', nullable=True)
        values = pd.Series([True, False, None], dtype='boolean')
        self.assertEqual([wire(row[0], column) for row in values.to_frame().itertuples(index=False, name=None)], [1, 0, None])
        for value in [1.0, 'True', 2]:
            with self.assertRaises(ValueError):
                wire(value, column)

    def test_decimal_signed_zero_is_numerically_identical(self):
        column = dict(name='UnmetMarginEstimate', type='decimal', nullable=True, precision=18, scale=4)
        original = Decimal('-0.0000')
        self.assertEqual(wire(original, column), canonical_value(Decimal('0.0000'), column))
        self.assertEqual(original.as_tuple().sign, 1)  # input was not mutated
        self.assertNotEqual(wire(Decimal('-0.0001'), column), wire(Decimal('0.0001'), column))

    def test_sql_readback_canonicalization_matches_validated_input(self):
        import datetime
        examples = [
            (datetime.date(2016,5,31), dict(name='Date',type='date',nullable=False)),
            (True, dict(name='Flag',type='bit',nullable=False)),
            (123, dict(name='ID',type='int',nullable=False)),
            ('9999-12-31T23:59:59.9999999', dict(name='ValidTo',type='datetime2',scale=7,nullable=False)),
            (Decimal('-123.4500'), dict(name='Amount',type='decimal',precision=18,scale=4,nullable=False)),
            ('Unicode: القاهرة', dict(name='Text',type='nvarchar',max_length=100,nullable=False)),
            (0.25, dict(name='Rate',type='float',nullable=False)),
            (None, dict(name='Optional',type='int',nullable=True)),
        ]
        for value,column in examples:
            self.assertEqual(canonical_value(value,column),wire(value,column))

    def test_composite_key_hash_is_row_order_independent(self):
        frame = pd.DataFrame({'StockItemID': [1, 1, 2], 'StockGroupID': [2, 1, 1]})
        columns = [dict(name=name, type='int', nullable=False) for name in frame.columns]
        keys = list(frame.columns)
        self.assertEqual(frame_digest(frame, columns, keys), frame_digest(frame.iloc[::-1], columns, keys))

    def test_baseline_schema_writes_rejected(self):
        connection = MagicMock()
        connection.execute.return_value.fetchone.return_value = ('OMAR\\SQLEXPRESS', 'WWI_Cleaning_Test')
        with self.assertRaises(ValueError):
            create_table(connection, 'silver', 'Orders', [], [])
        with self.assertRaises(ValueError):
            load_once(connection, 'silver', 'Orders', pd.DataFrame(), [], [], '')
        self.assertEqual(connection.execute.call_count, 2)  # identity SELECTs only

    def test_existing_candidate_is_noop_or_refused(self):
        frame = pd.DataFrame({'ID': [1]})
        for actual, expected in [((1, 'same'), 'IDENTICAL_NO_OP'), ((1, 'changed'), None)]:
            connection = MagicMock()
            connection.execute.return_value.fetchone.side_effect = [
                ('OMAR\\SQLEXPRESS', 'WWI_Cleaning_Test'), (1,)
            ]
            with patch('test_etl.table_digest', return_value=actual):
                if expected:
                    self.assertEqual(load_once(connection, 'candidate_silver', 'Example', frame, [], ['ID'], 'same'), expected)
                else:
                    with self.assertRaises(RuntimeError):
                        load_once(connection, 'candidate_silver', 'Example', frame, [], ['ID'], 'same')
            connection.cursor.assert_not_called()  # no INSERT, append or replacement


if __name__ == '__main__':
    unittest.main(verbosity=2)
