# Bosco 2004 — Alumni Welfare Platform

A welfare platform for **Bosco Alumni, Class of 2004**. Members register, build
profiles (with an optional photo and their current profession), follow welfare
programs (current + future pipeline), pay dues and make optional benevolent
contributions via **Paystack**, and join activities (get-togethers, birthday
parties, picnics) where they can write on each activity's wall.

Built on the **WAT framework** (Workflows, Agents, Tools) — see [CLAUDE.md](CLAUDE.md).

## Tech stack

- **Flask** (app factory + blueprints), **Jinja2** templates, **Bootstrap 5**
- **PostgreSQL** via SQLAlchemy (database `bttc2k4_db`)
- **Flask-Login** for auth, **Pillow** for image handling
- **Paystack** for dues & contributions

## Setup

```bash
# 1. Environment (already created as "wat")
conda env create -f environment.yml    # or: conda env update -f environment.yml

# 2. Secrets — edit .env and add your Paystack TEST keys
cp .env.example .env                    # already present; just fill in keys

# 3. Create the database tables
conda run -n wat python tools/init_db.py

# 4. (Optional) seed demo data
conda run -n wat python tools/seed_demo.py
#    Demo admin login: admin@bosco2004.org / password123

# 5. Run it
conda run -n wat python app.py
#    open http://localhost:5001
```

> Port 5001 is used because macOS AirPlay Receiver occupies 5000. Override with
> the `PORT` env var.

## Payments (Paystack)

Add your keys from the [Paystack dashboard](https://dashboard.paystack.com/#/settings/developers)
to `.env`:

```
PAYSTACK_SECRET_KEY=sk_test_...
PAYSTACK_PUBLIC_KEY=pk_test_...
PAYSTACK_CURRENCY=GHS
```

Until keys are set, the app runs fine — the "Pay" buttons show a friendly
"not configured" notice, and admins can record payments manually. Test the key
without the app:

```bash
conda run -n wat python tools/paystack_client.py ping
```

## Project layout

```
app.py                # entry point
config.py             # config from .env
bosco/                # the Flask application package
  __init__.py         #   app factory + extensions
  models.py           #   Member, WelfareProgram, Dues, Contribution, Event, WallPost
  auth.py main.py profiles.py welfare.py payments.py activities.py
  paystack.py         #   Paystack client (initialize + verify)
  templates/  static/ #   Jinja2 templates, CSS, uploaded photos
tools/                # WAT tools: init_db, seed_demo, paystack_client, check_setup
workflows/            # WAT SOPs (incl. run_app.md)
```

## First user is admin

The **first** account to register becomes an admin automatically (can create
welfare programs, raise dues, and view the payments overview).
