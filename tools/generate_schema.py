"""Generate standard, version-controlled Frappe DocType definitions."""
from pathlib import Path
import json
ROOT = Path(__file__).resolve().parents[1] / 'brick_erp' / 'brick_erp' / 'doctype'
OWNER='Brick Owner'; MGR='Brick Plant Manager'; PROD='Brick Production'; LAB='Brick Labour'; STORE='Brick Stores'; SALES='Brick Sales'; ACC='Brick Accounts'
ALL=[OWNER,MGR,PROD,LAB,STORE,SALES,ACC]

def field(n,l,t='Data',**kw): return {'fieldname':n,'label':l,'fieldtype':t,**kw}
def req(n,l,t='Data',**kw): return field(n,l,t,reqd=1,**kw)
def link(n,l,dt,required=True,**kw): return (req if required else field)(n,l,'Link',options=dt,**kw)
def num(n,l,t='Int',required=True,**kw): return (req if required else field)(n,l,t,non_negative=1,**kw)
def money(n,l,**kw): return num(n,l,'Currency',required=False,**kw)
def date(n='record_date',l='Record Date'): return req(n,l,'Date',default='Today',in_list_view=1)
def season(): return link('season','Season','Brick Season',in_list_view=1)
def notes(): return field('remarks','Remarks','Small Text')
def section(n,l): return field(n,l,'Section Break')
def calc(n,l,t='Int'): return field(n,l,t,read_only=1,non_negative=1)
def select(n,l,values,default=None,**kw): return req(n,l,'Select',options='\n'.join(values),**({'default':default} if default else {}),**kw)
def perm(role,write=False,submit=False):
    p={'role':role,'read':1,'report':1,'print':1,'export':1}
    if write: p.update(write=1,create=1,delete=1)
    if submit and write: p.update(submit=1,cancel=1,amend=1)
    return p

def make(name,fields,writers,readers=(),prefix=None,title=None,single=False,sub=False):
    slug=name.lower().replace(' ','_'); p=ROOT/slug;p.mkdir(parents=True,exist_ok=True)
    rs=set(writers)|set(readers)|{OWNER,'System Manager'}; ws=set(writers)|{OWNER,'System Manager'}
    permissions=[perm(r,r in ws,sub) for r in sorted(rs)]
    for r in permissions:
        if r['role'] not in (OWNER,'System Manager',ACC,SALES,LAB):r.pop('export',None)
    if sub:
        fields=fields+[link('amended_from','Amended From',name,False,read_only=1,no_copy=1,print_hide=1)]
    d={'doctype':'DocType','name':name,'module':'Brick ERP','engine':'InnoDB','creation':'2026-12-27 00:00:00.000000','modified':'2026-12-27 00:00:00.000000','modified_by':'Administrator','owner':'Administrator','track_changes':1,'allow_rename':0,'field_order':[f['fieldname'] for f in fields],'fields':fields,'permissions':permissions,'sort_field':'modified','sort_order':'DESC','issingle':int(single),'is_submittable':int(sub)}
    if title: d['title_field']=title;d['search_fields']=title
    if prefix:d['autoname']=f'format:{prefix}-{{#####}}';d['naming_rule']='Expression'
    if name=='Brick Season':d['autoname']='field:season_name';d['naming_rule']='By fieldname'
    (p/'__init__.py').write_text(''); (p/(slug+'.json')).write_text(json.dumps(d,indent=2)+'\n')
    cls=name.replace(' ','')
    (p/(slug+'.py')).write_text(f'from brick_erp.controllers import {cls}\n')

make('Brick Plant Settings',[req('plant_name','Plant Name',default='My Brick Kiln'),field('kiln_type','Kiln Type',default='Zig-Zag',read_only=1),field('moulding_method','Moulding Method',default='Manual',read_only=1),num('daily_capacity','Daily Green Brick Capacity',required=False,description='Leave zero/blank until known.'),link('company','ERPNext Company','Company',False),field('location','Plant Location'),field('currency','Currency',default='INR',read_only=1)], [OWNER],[MGR,ACC],single=True)
make('Brick Season',[req('season_name','Season Name',unique=1,in_list_view=1),req('start_date','Start Date','Date'),req('end_date','End Date','Date'),select('status','Status',['Open','Closed'],'Open'),notes()],[MGR],[PROD,LAB,STORE,SALES,ACC],title='season_name')
make('Brick Labour Contractor',[req('contractor_name','Contractor Name',in_list_view=1),field('phone','Mobile','Data'),field('address','Address','Small Text'),field('active','Active','Check',default='1'),notes()],[LAB],[MGR,ACC],prefix='BLC',title='contractor_name')
make('Brick Worker',[req('worker_name','Worker Name',in_list_view=1),link('contractor','Contractor','Brick Labour Contractor',False),select('default_basis','Default Wage Basis',['Piece Rate','Daily Wage'],'Piece Rate'),field('phone','Mobile'),field('active','Active','Check',default='1'),notes()],[LAB],[MGR,ACC],prefix='BW',title='worker_name')
make('Brick Soil Receipt',[date(),season(),link('supplier','Supplier','Supplier',False),field('source','Soil Source'),field('vehicle','Vehicle Number'),num('tonnes','Soil Received (tonnes)','Float',in_list_view=1),field('purchase_reference','Purchase / Weighbridge Reference'),notes()],[STORE],[MGR,PROD,ACC],prefix='BSR',sub=True)
make('Brick Soil Preparation',[date(),season(),num('soil_tonnes','Soil Prepared (tonnes)','Float',in_list_view=1),num('water_litres','Water (litres)','Float',required=False),num('equipment_hours','Equipment Hours','Float',required=False),num('diesel_litres','Diesel (litres)','Float',required=False),field('equipment','Equipment / Tractor'),notes()],[PROD],[MGR,STORE],prefix='BSP',sub=True)
make('Brick Moulding',[date(),season(),link('soil_preparation','Soil Preparation','Brick Soil Preparation',False),field('crew','Crew / Contractor Name'),num('moulded_qty','Bricks Moulded',in_list_view=1),num('rejected_qty','Moulding Rejections',default='0'),calc('green_qty','Good Green Bricks'),notes()],[PROD],[MGR,STORE,LAB],prefix='BMO',sub=True)
make('Brick Drying',[date(),season(),link('moulding','Moulding Batch','Brick Moulding'),num('input_qty','Green Bricks Taken',in_list_view=1),num('loss_qty','Drying Loss',default='0'),calc('dry_qty','Dry Bricks Available'),field('drying_area','Drying Area'),notes()],[PROD],[MGR,STORE],prefix='BDR',sub=True)
make('Brick Fuel Receipt',[date(),season(),select('fuel_type','Fuel',['Coal','Biomass','Other'],'Coal'),num('quantity_kg','Received Quantity (kg)','Float',in_list_view=1),link('supplier','Supplier','Supplier',False),field('purchase_reference','Purchase Reference'),notes()],[STORE],[MGR,ACC,PROD],prefix='BFR',sub=True)
make('Brick Firing',[date(),season(),link('drying','Drying Batch','Brick Drying'),field('kiln_zone','Kiln Zone / Firing Lot',description='Track a lot within the continuous zig-zag kiln.'),num('loaded_qty','Dry Bricks Loaded',in_list_view=1),num('firing_loss','Firing Loss',default='0'),calc('fired_qty','Fired Bricks for Grading'),num('coal_kg','Coal Consumed (kg)','Float',required=False),num('biomass_kg','Biomass Consumed (kg)','Float',required=False),notes()],[PROD],[MGR,STORE],prefix='BFI',sub=True)
make('Brick Grading',[date(),season(),link('firing','Firing Lot','Brick Firing'),num('input_qty','Fired Bricks Graded',in_list_view=1),num('grade_a','First Class',default='0'),num('grade_b','Second Class',default='0'),num('grade_c','Third Class',default='0'),num('reject_qty','Broken / Rejected',default='0'),calc('saleable_qty','Saleable Bricks'),notes()],[STORE,PROD],[MGR,SALES],prefix='BGR',sub=True)
make('Brick Dispatch',[date(),season(),link('grading','Grading Batch','Brick Grading'),select('grade','Brick Grade',['First Class','Second Class','Third Class'],'First Class'),num('quantity','Dispatch Quantity',in_list_view=1),link('customer','Customer','Customer'),field('vehicle','Vehicle Number',reqd=1),field('destination','Delivery Destination'),link('sales_order','ERPNext Sales Order','Sales Order',False),field('challan_reference','Challan / Gate Pass Reference'),notes()],[SALES],[MGR,STORE,ACC],prefix='BDP',sub=True)
make('Brick Labour Work',[date(),season(),link('worker','Worker','Brick Worker'),select('work_type','Work Type',['Soil Preparation','Moulding','Drying','Loading','Firing','Unloading','Grading','Dispatch','Other'],'Moulding'),select('wage_basis','Wage Basis',['Piece Rate','Daily Wage'],'Piece Rate'),num('piece_qty','Bricks / Pieces','Int',required=False,depends_on='eval:doc.wage_basis=="Piece Rate"'),num('days','Work Days','Float',required=False,depends_on='eval:doc.wage_basis=="Daily Wage"'),num('rate','Rate (₹ per 1,000 bricks or per day)','Currency'),calc('amount','Calculated Wages (₹)','Currency'),link('moulding','Moulding Batch','Brick Moulding',False),notes()],[LAB],[ACC],prefix='BLW',sub=True)
make('Brick Labour Advance',[date(),season(),link('worker','Worker','Brick Worker'),num('amount','Advance Paid (₹)','Currency',in_list_view=1),field('payment_reference','Payment Reference'),notes()],[LAB,ACC],prefix='BLA',sub=True)
make('Brick Labour Settlement',[date(),season(),link('worker','Worker','Brick Worker'),req('period_start','Period Start','Date'),req('period_end','Period End','Date'),calc('gross_wages','Gross Wages (₹)','Currency'),calc('available_advance','Unrecovered Advances (₹)','Currency'),money('advance_recovery','Advance Recovered (₹)',default='0'),calc('net_payable','Net Wages Payable (₹)','Currency'),field('payment_reference','Payment Reference (if paid)'),notes()],[ACC,LAB],prefix='BLS',sub=True)
make('Brick Expense',[date(),season(),select('category','Category',['Soil','Fuel','Diesel','Electricity','Water','Equipment','Transport','Repair','Other'],'Other'),num('amount','Expense (₹)','Currency',in_list_view=1),field('vendor','Vendor / Payee'),field('payment_reference','ERPNext Voucher / Reference'),notes()],[ACC],prefix='BEX',sub=True)
