"""Authenticated BrickERP dashboard endpoints; no guest access."""
from collections import defaultdict
import frappe
from frappe.utils import today, add_days, getdate
from brick_erp.install import ROLES

DOCTYPES = [
    ("Brick Plant Settings","Plant settings","Setup"),
    ("Brick Season","Manufacturing seasons","Setup"),
    ("Brick Soil Receipt","Soil receipts","Materials"),
    ("Brick Soil Preparation","Soil preparation","Materials"),
    ("Brick Fuel Receipt","Fuel receipts","Materials"),
    ("Brick Moulding","Manual moulding","Manufacturing"),
    ("Brick Drying","Drying batches","Manufacturing"),
    ("Brick Firing","Firing lots","Manufacturing"),
    ("Brick Grading","Brick grading","Manufacturing"),
    ("Brick Dispatch","Dispatch register","Sales"),
    ("Brick Labour Contractor","Labour contractors","Labour"),
    ("Brick Worker","Workers","Labour"),
    ("Brick Labour Work","Work and wages","Labour"),
    ("Brick Labour Advance","Labour advances","Labour"),
    ("Brick Labour Settlement","Wage settlements","Labour"),
    ("Brick Expense","Expenses","Finance"),
    ("Sales Order","Sales orders","ERPNext"),
    ("Sales Invoice","Sales invoices","ERPNext"),
    ("Purchase Invoice","Purchase invoices","ERPNext"),
    ("Payment Entry","Payments","ERPNext"),
]

def can_read(doctype):
    return frappe.has_permission(doctype, ptype="read")

def get_rows(doctype, season, fields):
    if not can_read(doctype):
        return []
    return frappe.get_list(doctype, filters={"docstatus":1,"season":season}, fields=fields, limit_page_length=0)

@frappe.whitelist()
def dashboard(season=None):
    roles=set(frappe.get_roles())
    if not roles.intersection({*ROLES,"System Manager"}) and frappe.session.user!="Administrator":
        frappe.throw("BrickERP access is required.", frappe.PermissionError)
    quick=[]
    for dt, label, group in DOCTYPES:
        if can_read(dt):
            quick.append({"doctype":dt,"label":label,"group":group,"create":bool(frappe.has_permission(dt,ptype="create")),"single":bool(frappe.get_meta(dt).issingle)})
    seasons=frappe.get_list("Brick Season",fields=["name","status","start_date","end_date"],order_by="start_date desc",limit_page_length=0) if can_read("Brick Season") else []
    if season and season not in {s.name for s in seasons}:
        frappe.throw("You cannot access the selected season.", frappe.PermissionError)
    if not season and seasons:
        season=next((s.name for s in seasons if s.status=="Open"),seasons[0].name)
    result={"season":season,"seasons":seasons,"quick":quick,"date":today(),"metrics":[],"trend":[],"stock":[]}
    if can_read("Brick Plant Settings"):
        result["plant"]=frappe.db.get_single_value("Brick Plant Settings","plant_name") or "My Brick Kiln"
        result["capacity"]=frappe.db.get_single_value("Brick Plant Settings","daily_capacity") or 0
    if not season:
        return result
    metrics=result["metrics"]
    def metric(label, value, unit):
        metrics.append({"label":label,"value":value,"unit":unit})
    def total(rows,field):
        return sum((r.get(field) or 0) for r in rows)
    if can_read("Brick Moulding"):
        mould=get_rows("Brick Moulding",season,["record_date","green_qty","moulded_qty","rejected_qty"])
        current=[r for r in mould if getdate(r.record_date)==getdate(today())]
        metric("Green bricks today",total(current,"green_qty"),"bricks")
        metric("Season moulded",total(mould,"moulded_qty"),"bricks")
        by_date=defaultdict(int)
        for r in mould:
            by_date[str(getdate(r.record_date))]+=r.green_qty or 0
        result["trend"]=[{"date":str(add_days(today(),i)),"quantity":by_date[str(add_days(today(),i))]} for i in range(-6,1)]
    if can_read("Brick Drying") and can_read("Brick Moulding"):
        dry=get_rows("Brick Drying",season,["input_qty","dry_qty","loss_qty"])
        metric("Green bricks awaiting drying",total(mould,"green_qty")-total(dry,"input_qty"),"bricks")
        if can_read("Brick Firing"):
            fired=get_rows("Brick Firing",season,["loaded_qty","fired_qty","coal_kg","biomass_kg"])
            metric("Dry bricks awaiting firing",total(dry,"dry_qty")-total(fired,"loaded_qty"),"bricks")
            metric("Coal consumed",total(fired,"coal_kg"),"kg")
            if can_read("Brick Grading"):
                graded=get_rows("Brick Grading",season,["input_qty","grade_a","grade_b","grade_c"])
                metric("Awaiting grading",total(fired,"fired_qty")-total(graded,"input_qty"),"bricks")
    if can_read("Brick Grading") and can_read("Brick Dispatch"):
        graded=get_rows("Brick Grading",season,["grade_a","grade_b","grade_c"])
        dispatch=get_rows("Brick Dispatch",season,["record_date","grade","quantity"])
        result["stock"]=[{"grade":label,"quantity":total(graded,key)-sum(r.quantity or 0 for r in dispatch if r.grade==label)} for label,key in [("First Class","grade_a"),("Second Class","grade_b"),("Third Class","grade_c")]]
        metric("Finished stock",sum(r["quantity"] for r in result["stock"]),"bricks")
        metric("Dispatched today",total([r for r in dispatch if getdate(r.record_date)==getdate(today())],"quantity"),"bricks")
    if can_read("Brick Labour Work"):
        work=get_rows("Brick Labour Work",season,["amount"])
        metric("Season accrued wages",total(work,"amount"),"INR")
    if can_read("Brick Labour Advance") and can_read("Brick Labour Settlement"):
        adv=get_rows("Brick Labour Advance",season,["amount"])
        settlements=get_rows("Brick Labour Settlement",season,["advance_recovery","net_payable"])
        metric("Unrecovered advances",total(adv,"amount")-total(settlements,"advance_recovery"),"INR")
        metric("Settled net wages",total(settlements,"net_payable"),"INR")
    if can_read("Brick Expense"):
        expenses=get_rows("Brick Expense",season,["amount"])
        metric("Recorded expenses",total(expenses,"amount"),"INR")
    return result
