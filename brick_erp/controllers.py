"""Server-side authorization-independent validation for standard Frappe DocTypes.

Submitted source documents are locked before consuming quantities, serializing
competing transactions against one source lot. Locking reads avoid stale sums.
No custom records post GL entries or ERPNext Stock Ledger Entries.
"""
import frappe
from frappe.model.document import Document
from frappe.utils import getdate
from brick_erp import domain

def fail(message):
    frappe.throw(message)

def calc(fn, *args):
    try:
        return fn(*args)
    except (ValueError, ArithmeticError) as exc:
        fail(str(exc))

def positive(value, label):
    if domain.dec(value) <= 0:
        fail(f"{label} must be greater than zero.")

def nonnegative(value, label):
    if domain.dec(value) < 0:
        fail(f"{label} cannot be negative.")

def locked(doctype, name):
    # All doctype/column names below are internal constants, never user input.
    rows = frappe.db.sql(f"SELECT * FROM `tab{doctype}` WHERE name=%s FOR UPDATE", (name,), as_dict=True)
    if not rows:
        fail(f"{doctype} {name} was not found.")
    return rows[0]

def rows_locked(doctype, where, values):
    return frappe.db.sql(f"SELECT * FROM `tab{doctype}` WHERE {where} FOR UPDATE", values, as_dict=True)

def ensure_no_dependents(doc, downstream, field):
    rows = rows_locked(downstream, f"`{field}`=%s AND docstatus=1", (doc.name,))
    if rows:
        fail(f"Cancel linked submitted {downstream} records first.")

def linked(doc, doctype, name, lock=False):
    source = locked(doctype, name) if lock else frappe.db.get_value(doctype, name, ["name","docstatus","season","record_date"], as_dict=True)
    if not source or source.docstatus != 1:
        fail(f"Select a submitted {doctype}.")
    if source.season != doc.season:
        fail("Source record must belong to the same season.")
    if getdate(source.record_date) > getdate(doc.record_date):
        fail("Record date cannot precede source record date.")
    return source

def consume(doc, source_dt, source_name, output_field, child_dt, link_field, qty_field, extra_field=None, extra_value=None):
    source = linked(doc, source_dt, source_name, lock=True)
    where = f"`{link_field}`=%s AND docstatus=1 AND name!=%s"
    vals = [source_name, doc.name or ""]
    if extra_field:
        where += f" AND `{extra_field}`=%s"
        vals.append(extra_value)
    used = sum(domain.dec(row[qty_field]) for row in rows_locked(child_dt, where, tuple(vals)))
    available = domain.dec(source[output_field]) - used
    calc(domain.require_available, doc.get(qty_field), available)

class BrickPlantSettings(Document):
    def validate(self):
        nonnegative(self.daily_capacity, "Daily capacity")
        self.kiln_type = "Zig-Zag"
        self.moulding_method = "Manual"
        self.currency = "INR"

class BrickSeason(Document):
    def validate(self):
        if getdate(self.start_date) > getdate(self.end_date):
            fail("Season end date cannot precede start date.")

class BrickLabourContractor(Document):
    pass

class BrickWorker(Document):
    pass

class SeasonRecord(Document):
    def validate(self):
        season = frappe.db.get_value("Brick Season", self.season, ["status","start_date","end_date"], as_dict=True)
        self.check_season(season)

    def check_season(self, season):
        if not season or season.status != "Open":
            fail("Choose an open manufacturing season.")
        if not getdate(season.start_date) <= getdate(self.record_date) <= getdate(season.end_date):
            fail("Record date must be within the selected season.")

    def before_submit(self):
        # Also locks season against concurrent close; for a single kiln this
        # deliberately serializes submissions in a season.
        self.check_season(locked("Brick Season", self.season))

class BrickSoilReceipt(SeasonRecord):
    def validate(self):
        super().validate()
        positive(self.tonnes, "Soil received")

class BrickSoilPreparation(SeasonRecord):
    def validate(self):
        super().validate()
        positive(self.soil_tonnes, "Soil prepared")
        for name in ("water_litres", "equipment_hours", "diesel_litres"):
            nonnegative(self.get(name), name)

    def on_cancel(self):
        ensure_no_dependents(self, "Brick Moulding", "soil_preparation")

class BrickMoulding(SeasonRecord):
    def validate(self):
        super().validate()
        self.green_qty = calc(domain.good_quantity, self.moulded_qty, self.rejected_qty)
        if self.soil_preparation:
            linked(self, "Brick Soil Preparation", self.soil_preparation)

    def before_submit(self):
        super().before_submit()
        if self.soil_preparation:
            linked(self, "Brick Soil Preparation", self.soil_preparation, lock=True)

    def on_cancel(self):
        locked("Brick Moulding", self.name)
        ensure_no_dependents(self, "Brick Drying", "moulding")
        ensure_no_dependents(self, "Brick Labour Work", "moulding")

class BrickDrying(SeasonRecord):
    def validate(self):
        super().validate()
        linked(self, "Brick Moulding", self.moulding)
        self.dry_qty = calc(domain.good_quantity, self.input_qty, self.loss_qty)
    def before_submit(self):
        super().before_submit()
        consume(self, "Brick Moulding", self.moulding, "green_qty", "Brick Drying", "moulding", "input_qty")
    def on_cancel(self):
        locked("Brick Drying", self.name)
        ensure_no_dependents(self, "Brick Firing", "drying")

class BrickFuelReceipt(SeasonRecord):
    def validate(self):
        super().validate()
        positive(self.quantity_kg, "Fuel received")

class BrickFiring(SeasonRecord):
    def validate(self):
        super().validate()
        linked(self, "Brick Drying", self.drying)
        self.fired_qty = calc(domain.good_quantity, self.loaded_qty, self.firing_loss)
        nonnegative(self.coal_kg, "Coal")
        nonnegative(self.biomass_kg, "Biomass")
    def before_submit(self):
        super().before_submit()
        consume(self, "Brick Drying", self.drying, "dry_qty", "Brick Firing", "drying", "loaded_qty")
    def on_cancel(self):
        locked("Brick Firing", self.name)
        ensure_no_dependents(self, "Brick Grading", "firing")

class BrickGrading(SeasonRecord):
    def validate(self):
        super().validate()
        linked(self, "Brick Firing", self.firing)
        self.saleable_qty = calc(domain.grade_total, self.input_qty, self.grade_a, self.grade_b, self.grade_c, self.reject_qty)
    def before_submit(self):
        super().before_submit()
        consume(self, "Brick Firing", self.firing, "fired_qty", "Brick Grading", "firing", "input_qty")
    def on_cancel(self):
        locked("Brick Grading", self.name)
        ensure_no_dependents(self, "Brick Dispatch", "grading")

GRADES = {"First Class":"grade_a", "Second Class":"grade_b", "Third Class":"grade_c"}
class BrickDispatch(SeasonRecord):
    def validate(self):
        super().validate()
        linked(self, "Brick Grading", self.grading)
        positive(self.quantity, "Dispatch quantity")
        if self.grade not in GRADES:
            fail("Select a valid brick grade.")
        if self.sales_order:
            order = frappe.db.get_value("Sales Order", self.sales_order, ["customer","docstatus"], as_dict=True)
            if not order or order.customer != self.customer or order.docstatus != 1:
                fail("Sales order must be submitted and belong to this customer.")
    def before_submit(self):
        super().before_submit()
        consume(self,"Brick Grading",self.grading,GRADES[self.grade],"Brick Dispatch","grading","quantity","grade",self.grade)

def worker_lock(doc, active=True):
    worker = locked("Brick Worker", doc.worker)
    if active and not worker.active:
        fail("Worker is inactive.")

def existing_settlements(doc, lock=True):
    where = "worker=%s AND season=%s AND docstatus=1 AND name!=%s"
    vals = (doc.worker, doc.season, doc.name or "")
    return rows_locked("Brick Labour Settlement",where,vals) if lock else frappe.get_all("Brick Labour Settlement",filters={"worker":doc.worker,"season":doc.season,"docstatus":1,"name":["!=",doc.name or ""]},fields=["*"])

def prevent_settled(doc):
    for s in existing_settlements(doc):
        if getdate(s.period_start) <= getdate(doc.record_date) <= getdate(s.period_end):
            fail("This date is in a submitted wage settlement. Cancel the settlement before changing wages.")

class BrickLabourWork(SeasonRecord):
    def validate(self):
        super().validate()
        self.amount = calc(domain.wage,self.wage_basis,self.piece_qty,self.days,self.rate)
        if self.moulding:
            linked(self,"Brick Moulding",self.moulding)
    def before_submit(self):
        super().before_submit()
        worker_lock(self)
        prevent_settled(self)
        if self.moulding:
            linked(self,"Brick Moulding",self.moulding,lock=True)
        if self.wage_basis == "Daily Wage":
            rows = rows_locked("Brick Labour Work","worker=%s AND record_date=%s AND wage_basis='Daily Wage' AND docstatus=1 AND name!=%s",(self.worker,self.record_date,self.name or ""))
            if sum(domain.dec(r.days) for r in rows)+domain.dec(self.days)>1:
                fail("Total daily-wage attendance cannot exceed one day per worker.")
    def on_cancel(self):
        worker_lock(self,active=False)
        prevent_settled(self)

class BrickLabourAdvance(SeasonRecord):
    def validate(self):
        super().validate()
        positive(self.amount, "Advance amount")
    def before_submit(self):
        super().before_submit()
        worker_lock(self)
        if any(getdate(s.period_end)>=getdate(self.record_date) for s in existing_settlements(self)):
            fail("Advance date is before an existing settlement cutoff. Review settlements first.")
    def on_cancel(self):
        worker_lock(self,active=False)
        if any(getdate(s.period_end)>=getdate(self.record_date) for s in existing_settlements(self)):
            fail("Cancel affected wage settlements before cancelling this advance.")

class BrickLabourSettlement(SeasonRecord):
    def validate(self):
        super().validate()
        if not getdate(self.period_start)<=getdate(self.period_end)<=getdate(self.record_date):
            fail("Period start must precede end, and end must not be after settlement date.")
        season=frappe.db.get_value("Brick Season",self.season,["start_date","end_date"],as_dict=True)
        if getdate(self.period_start)<getdate(season.start_date) or getdate(self.period_end)>getdate(season.end_date):
            fail("Settlement period must lie in the selected season.")
        self.calculate(lock=False)
    def calculate(self,lock):
        past=existing_settlements(self,lock)
        for s in past:
            if getdate(s.period_end)>=getdate(self.period_start):
                fail("Settlements must be chronological and may not overlap. Cancel later settlements first.")
        filters={"worker":self.worker,"season":self.season,"docstatus":1}
        if lock:
            work=rows_locked("Brick Labour Work","worker=%s AND season=%s AND docstatus=1 AND record_date BETWEEN %s AND %s",(self.worker,self.season,self.period_start,self.period_end))
            advances=rows_locked("Brick Labour Advance","worker=%s AND season=%s AND docstatus=1 AND record_date<=%s",(self.worker,self.season,self.period_end))
        else:
            work=frappe.get_all("Brick Labour Work",filters={**filters,"record_date":["between",[self.period_start,self.period_end]]},fields=["amount"])
            advances=frappe.get_all("Brick Labour Advance",filters={**filters,"record_date":["<=",self.period_end]},fields=["amount"])
        self.gross_wages=sum(domain.dec(w.amount) for w in work)
        self.available_advance=sum(domain.dec(a.amount) for a in advances)-sum(domain.dec(s.advance_recovery) for s in past)
        self.net_payable=calc(domain.settlement,self.gross_wages,self.available_advance,self.advance_recovery)
    def before_submit(self):
        super().before_submit()
        worker_lock(self,active=False)
        self.calculate(lock=True)
    def on_cancel(self):
        worker_lock(self,active=False)
        if any(getdate(s.period_start)>getdate(self.period_end) for s in existing_settlements(self)):
            fail("Cancel later wage settlements for the worker first.")

class BrickExpense(SeasonRecord):
    def validate(self):
        super().validate()
        positive(self.amount,"Expense amount")
