import unittest
from pathlib import Path
import json, ast

ROOT=Path(__file__).resolve().parents[1]/"brick_erp"/"brick_erp"
class SchemaTests(unittest.TestCase):
    def test_doctype_fields_and_permissions(self):
        paths=list((ROOT/"doctype").glob("*/*.json"))
        self.assertEqual(len(paths),16)
        for p in paths:
            doc=json.loads(p.read_text()); fields=[f["fieldname"] for f in doc["fields"]]
            self.assertEqual(fields,doc["field_order"])
            self.assertEqual(len(fields),len(set(fields)))
            self.assertIn("Brick Owner",{r["role"] for r in doc["permissions"]})
            if doc["is_submittable"]:
                self.assertIn("season",fields)
                self.assertIn("record_date",fields)
                self.assertIn("amended_from",fields)
            if doc["name"] in ("Brick Labour Work","Brick Labour Advance","Brick Labour Settlement","Brick Expense"):
                self.assertNotIn("Brick Production",{r["role"] for r in doc["permissions"]})
            if doc["name"]=="Brick Dispatch":
                self.assertIn("grading",fields)
    def test_json_and_python_parse(self):
        for p in ROOT.rglob("*.json"): json.loads(p.read_text())
        for p in ROOT.parent.rglob("*.py"): ast.parse(p.read_text())
    def test_workspace_content(self):
        p=ROOT/"workspace"/"brick_erp"/"brick_erp.json"
        workspace=json.loads(p.read_text())
        self.assertTrue(json.loads(workspace["content"]))
        self.assertEqual(workspace["shortcuts"][0]["link_to"],"brick-erp-dashboard")

if __name__=="__main__": unittest.main()
