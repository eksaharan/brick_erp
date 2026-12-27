# BrickERP — release 0.1.0 (staging candidate)

A native Frappe app for one manual-moulding, continuous zig-zag brick kiln, built to work alongside ERPNext. It is **not** a standalone static web app. Daily capacity, plant name, company and season dates are configurable; no actual production data or passwords are included.

## Features in this release

- 16 standard DocTypes, including plant settings, season, contractor and worker masters; soil receipt/preparation, fuel receipt, moulding, drying, firing lot, grading and dispatch registers; labour work, advance, settlement and expenses.
- A responsive role-aware Desk dashboard (open the **Brick ERP** workspace or navigate to `/app/brick-erp-dashboard` after login).
- Submitted production documents, source lot traceability, partial transfers, quantity checks and grade-specific available-stock checks. Cancel downstream documents before cancelling sources.
- Piece-rate wages (INR per 1,000 pieces) and whole/partial daily wages. Wage settlements are chronological within each worker/season; advance recovery cannot exceed accrued wages or the remaining advance.
- Standard ERPNext Customer, Supplier, Company and optionally Sales Order links. ERPNext forms are exposed on the dashboard only to users authorized for them.

**Scope boundary:** this version provides a dedicated operational brick quantity ledger and recorded expenses/wage registers. It does not automatically create ERPNext stock entries, invoices, payment entries, GL postings, GST documents, payroll or contractor accounts. Record financial transactions and ERPNext inventory separately pending reconciliation design; do not post the same wage/expense twice. Raw soil/fuel receipt and use are registers, not yet enforced stock balances. The app does not output a manufacturing cost per brick because reliable input costing, WIP and allocation policies have not been defined. There is no offline mode. No actual VPS deployment has happened.

## Development / existing compatible bench

Target Frappe and ERPNext **version-15** (same major branch). This is a compatibility target, not an assertion of a tested runtime. Use supported versions and pin exact revisions during staging. From an existing bench containing ERPNext:

1. Extract this archive on the development machine.
2. Initialize and commit the source as a local Git repository or push it to your own restricted Git repository. Do not commit credentials.
3. Run `bench get-app <repository-url>` from the bench.
4. Install into a **new staging site** that has ERPNext installed:

```bash
bench --site staging.example.invalid install-app brick_erp
bench --site staging.example.invalid migrate
bench build --app brick_erp
bench --site staging.example.invalid list-apps
```

5. Open the Desk, complete ERPNext company setup, open Brick ERP, then follow [operations setup](OPERATIONS.md).
6. On a disposable test site, enable tests and run `bench --site YOUR_TEST_SITE run-tests --app brick_erp`. Never run integration tests on live records.

For VPS hosting follow [deployment](deploy/DEPLOYMENT.md). Use HTTPS and daily offsite backups before real users enter data.

## Repository structure

- `brick_erp/hooks.py`, `install.py`: app metadata and role creation.
- `brick_erp/brick_erp/doctype/`: Frappe schema, controllers and mobile-friendly native forms.
- `brick_erp/controllers.py`, `domain.py`: server-side validations and pure calculations.
- `brick_erp/api.py`, `brick_erp/brick_erp/page/`: authenticated dashboard.
- `tests/`: pure unit tests (without a Frappe installation).
- `tools/generate_schema.py`: original schema generator (do not run over hand-edited JSON/controller files without review).

## Local verification

```bash
python -m unittest discover -s tests -v
python -m compileall -q brick_erp
```

The local environment has no Frappe bench, MariaDB or Docker, so full installation, role permissions, transactional locks, accounting, mobile rendering and concurrency must be tested on a staging server before production.
