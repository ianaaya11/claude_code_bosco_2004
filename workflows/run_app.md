# Workflow: Run the Bosco 2004 web app

## Objective
Get the Bosco 2004 welfare platform running locally against the PostgreSQL
database `bttc2k4_db`, with a verified, working set of pages.

## Required Inputs
- Conda env `wat` (from `environment.yml`)
- Running PostgreSQL (Postgres.app) with database `bttc2k4_db`
- `.env` filled in (DATABASE_URL set; Paystack keys optional for payments)

## Tools to Use
- `tools/init_db.py` — create all tables (idempotent). Run first.
- `tools/seed_demo.py` — optional demo data + an admin account.
- `tools/paystack_client.py` — verify the Paystack key / a transaction.
- `tools/check_setup.py` — confirm dependencies import and env vars are present.

## Steps
1. `conda run -n wat python tools/init_db.py` — create the schema.
2. (optional) `conda run -n wat python tools/seed_demo.py` — seed demo data.
3. `conda run -n wat python app.py` — serve at http://localhost:5001.
4. Register the first account (it becomes admin) or log in with the demo admin
   (`admin@bosco2004.org` / `password123`).

## Expected Outputs
- App reachable at http://localhost:5001.
- Member can register, edit a profile (optional photo), browse welfare, pay
  dues / contribute (Paystack), and post on activity walls.

## Edge Cases / Learnings
- **Port 5000 is taken by macOS AirPlay Receiver** — the app defaults to 5001.
  Override with `PORT`.
- Local Postgres.app uses **trust auth**, so no password in DATABASE_URL.
- **Paystack not configured**: payment buttons show a notice and contributions
  redirect back with a flash message instead of crashing. Admins can still mark
  dues paid manually (cash/bank transfer).
- Amounts are sent to Paystack in the **minor unit** (pesewas/kobo) — handled in
  `bosco/paystack.py`; pass major-unit amounts everywhere else.
