"""Run on a disposable Frappe + ERPNext site: bench --site ... run-tests --app brick_erp."""
import uuid
import frappe
from frappe.tests.utils import FrappeTestCase
from frappe.utils import today

class TestBrickMoulding(FrappeTestCase):
    def setUp(self):
        self.season = frappe.get_doc({"doctype":"Brick Season","season_name":"TEST-"+uuid.uuid4().hex[:10],"start_date":today(),"end_date":today(),"status":"Open"}).insert().name

    def submit(self, doctype, **fields):
        doc=frappe.get_doc({"doctype":doctype,"season":self.season,"record_date":today(),**fields})
        doc.insert()
        doc.submit()
        return doc

    def test_complete_manufacturing_balance(self):
        m=self.submit("Brick Moulding",moulded_qty=1000,rejected_qty=20)
        self.assertEqual(m.green_qty,980)
        d=self.submit("Brick Drying",moulding=m.name,input_qty=980,loss_qty=30)
        self.assertEqual(d.dry_qty,950)
        f=self.submit("Brick Firing",drying=d.name,loaded_qty=950,firing_loss=10,coal_kg=100)
        self.assertEqual(f.fired_qty,940)
        g=self.submit("Brick Grading",firing=f.name,input_qty=940,grade_a=800,grade_b=100,grade_c=30,reject_qty=10)
        self.assertEqual(g.saleable_qty,930)

    def test_prevent_double_consumption(self):
        m=self.submit("Brick Moulding",moulded_qty=1000,rejected_qty=20)
        self.submit("Brick Drying",moulding=m.name,input_qty=900,loss_qty=0)
        with self.assertRaises(frappe.ValidationError):
            self.submit("Brick Drying",moulding=m.name,input_qty=81,loss_qty=0)
