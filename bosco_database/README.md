# bosco_database/

The PostgreSQL schema for the Bosco 2004 platform — the structure of database
`bttc2k4_db` as built so far.

## Files

- **`schema.sql`** — full DDL dumped with `pg_dump --schema-only` (no owner/privs).
  Contains all tables, sequences, primary keys, foreign keys, and indexes.

## Tables

| Table | Purpose |
|-------|---------|
| `members` | Member accounts + profiles: full name, username/nickname, email, phone, profession, company, location, bio, photo, and social handles (facebook, tiktok, linkedin, instagram, x, whatsapp). |
| `welfare_programs` | Welfare programs with status `active` / `pipeline` / `completed`. |
| `dues` | Member dues (period, amount, paid/pending, Paystack reference). |
| `contributions` | Optional benevolent contributions (member, program, amount, anonymous). |
| `events` | Activities: get-togethers, birthdays, picnics. |
| `wall_posts` | Messages members write on an event's wall. |

## Recreate the schema

From an empty database:

```bash
createdb bttc2k4_db                      # if it doesn't exist
psql -d bttc2k4_db -f bosco_database/schema.sql
```

Or, equivalently, let SQLAlchemy build it from the models:

```bash
conda run -n wat python tools/init_db.py
```

## Refresh this dump after model changes

```bash
pg_dump --schema-only --no-owner --no-privileges -d bttc2k4_db -f bosco_database/schema.sql
```

> Note: this is the **schema only** (no member data). Data lives in the running
> database; use `tools/seed_demo.py` for sample rows.
