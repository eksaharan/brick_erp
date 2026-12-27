# BrickERP operations and acceptance plan

## First-time setup

1. Administrator: complete ERPNext initial setup, currency INR, legal company name, fiscal year and chart of accounts. Create real customer/supplier records as needed.
2. Open Brick Plant Settings: enter plant name, location, ERPNext company and daily green brick capacity if known.
3. Create an open Brick Season with start/end dates. Every transaction requires a season and date within it.
4. Create workers and labour contractors. Labour worker rate is entered per work record; no default rate is assumed.
5. Create separate System Users with only the required BrickERP role and standard ERPNext permissions needed for their jobs. The **Brick Owner** is the business owner role, not a substitute for granting appropriate ERPNext finance permissions. Never give everyone Administrator.
6. Grant appropriate standard ERPNext read/link permissions for Supplier, Customer and optionally Sales Order to operators who require those fields. Check each user's menus and permissions with test accounts.

| Role | Primary access |
|---|---|
| Brick Owner | All custom records and dashboards; controls plant settings |
| Brick Plant Manager | Seasons and operational monitoring, not labour amounts or expense records |
| Brick Production | Soil preparation, moulding, drying, firing, grading |
| Brick Stores | Soil/fuel receipts, grading, inventory and dispatch visibility |
| Brick Labour | Contractor/worker masters, work, wages, advances, settlements |
| Brick Sales | Grading visibility, dispatch; use ERPNext for orders/invoices |
| Brick Accounts | Labour records and expense ledger; standard ERPNext accounting when separately authorized |

Use submitted documents for the official operational quantities. Drafts are intentionally excluded from stock and wage totals. Superusers and relevant roles can cancel documents, subject to dependencies. Establish a plant approval SOP before enabling production use.

## Daily workflow

1. Soil receipt: actual weighbridge tonnes and supplier; soil preparation: prepared tonnes, water, fuel and machine hours.
2. Moulding: count the bricks made and discarded at this step. Good green bricks are automatically calculated.
3. Drying: choose a submitted moulding batch; enter bricks taken and the drying loss. Split a moulding batch across multiple drying records where necessary.
4. Firing: choose a submitted drying batch, enter the loaded bricks, firing loss, coal and biomass quantities. A firing document represents a lot in a continuous zig-zag kiln. Complete it after firing results are known.
5. Grading: choose a fired lot, count first/second/third class and rejects. The grading sum must balance input.
6. Dispatch: choose grading batch and grade, enter quantity, customer, truck and challan. The system prevents dispatch above remaining batch stock. Select an optional submitted ERPNext sales order. Enter standard ERPNext invoice and payment separately.
7. Labour: record work by individual worker and task. Piece-rate amount = pieces × rate per 1,000 / 1,000. Daily amount = days × rate per day. Enter advances separately. Create and submit a wage settlement to establish net payable. A settlement is not evidence that wages have been paid.
8. Expense records: record operational spend and ERPNext voucher reference where used. Reconcile with ERPNext accounting.
9. Review owner dashboard: submitted quantity flow, grade stock, fuel consumed, accrued wages, advances and expenses.

## Suggested staged acceptance test

Use fictional quantities and parties in a NEW test site.

| Test | Expected |
|---|---|
| Mould 10,000, reject 100 | 9,900 green |
| Dry 9,900, lose 200 | 9,700 dry |
| Fire 9,700, lose 100 | 9,600 for grading |
| Grade 8,000 first, 1,000 second, 500 third, 100 rejects | 9,500 saleable |
| Dispatch 1,000 first class | 7,000 first class remaining |
| Attempt 7,001 first class from same batch | Rejected |
| Moulding source cancelled while drying exists | Rejected |
| Piece wages 2,250 at ₹600/1,000 | ₹1,350 |
| Daily wages 0.5 days at ₹500/day | ₹250 |
| Settle gross ₹1,600 with ₹300 advance recovery | ₹1,300 net; no automatic payment |
| Backdated work in settled period | Rejected |
| Use production-only test login | Wage totals and expenses unavailable |
| Use sales test login | Dispatch and grading, not payroll |
| Simultaneous dispatch on two sessions | Neither transaction can exceed stock |
| Login on phone, submit a production entry, review dashboard | Responsive form and correct quantity |
| Backup and restore to separate staging site | Same document counts and attachments |

## Further development after user validation

Phase 2: actual plant-specific labour groups, contractor/mistri agreements, attendance, advances across seasons, payroll/payment audit, raw material consumption and opening balances.

Phase 3: define ERPNext stock warehouses/items/UOM, manufacturing accounting, freight, production cost allocation, opening receivables/payables, invoices and Indian GST. Confirm how to treat bats/broken bricks and stock carried into a new season.

Phase 4: printable gate pass and settlement sheets, machinery service register, fuel inventory/reconciliation and notifications; real mobile/desktop user acceptance and deployment.
