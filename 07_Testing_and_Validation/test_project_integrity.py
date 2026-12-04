"""Read-only structural checks; does not run notebooks or contact SQL Server."""
from pathlib import Path
import hashlib
import json
import ast
import unittest
import nbformat

ROOT = Path(__file__).resolve().parents[1]

class ProjectIntegrity(unittest.TestCase):
    def test_raw_files_and_docs(self):
        schema=json.loads((ROOT / "03_Data_Cleaning/scripts/cleaning_schema.json").read_text(encoding="utf8"))["datasets"]
        names={p.stem for p in (ROOT / "00_Source_Data/CSV_Exports").glob("*.csv")}
        self.assertEqual(names,set(schema))
        self.assertEqual(len(names),16)
        self.assertEqual(len(list((ROOT / "01_Project_Planning_and_Documentation").glob("*.docx"))), 5)
    def test_provenance(self):
        manifest = ROOT / "07_Testing_and_Validation/public_file_hashes.json"
        records = json.loads(manifest.read_text(encoding="utf8"))
        self.assertTrue(records)
        for location, expected in records.items():
            with self.subTest(location=location):
                payload = (ROOT / location).read_bytes()
                self.assertEqual(hashlib.sha256(payload).hexdigest(), expected)

    def test_notebooks_and_python(self):
        for path in ROOT.rglob("*.ipynb"):
            if path.relative_to(ROOT).parts[0] in {"_Validation", ".git"}: continue
            nb=nbformat.read(path,as_version=4)
            nbformat.validate(nb)
            for cell in nb.cells:
                if cell.cell_type == "code": ast.parse(cell.source)
        for path in ROOT.rglob("*.py"):
            if path.relative_to(ROOT).parts[0] not in {"_Validation", ".git"}: ast.parse(path.read_text(encoding="utf-8-sig"))
    def test_sql_and_write_guard(self):
        base=ROOT / "06_ETL_and_Data_Warehouse"
        for f in ["sql/data warehouse/Extract/ddl_bronze_layer.sql.reference", "sql/data warehouse/Extract/ddl_silver_layer.sql.reference", "sql/data warehouse/Extract/loading_data_to_bronze.sql.reference", "sql/data warehouse/Load/gold_layer.sql.reference"]:
            self.assertTrue((base / f).is_file(),f)
        tree=ast.parse((base / "source/OOB/database_connection.py").read_text(encoding="utf8"))
        method=next(n for n in ast.walk(tree) if isinstance(n,ast.FunctionDef) and n.name=="save_silver")
        ns={}
        exec(compile(ast.Module(body=[method],type_ignores=[]),"<guard>","exec"),ns)
        with self.assertRaises(RuntimeError): ns["save_silver"](object(),"Orders",object())

if __name__ == "__main__": unittest.main(verbosity=2)
