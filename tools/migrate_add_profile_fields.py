"""Add username + social-media columns to the existing `members` table.

SQLAlchemy's create_all does NOT alter existing tables, so this applies the new
columns with idempotent `ADD COLUMN IF NOT EXISTS` statements. Safe to re-run.

    conda run -n wat python tools/migrate_add_profile_fields.py
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from sqlalchemy import text

from bosco import create_app, db

STATEMENTS = [
    "ALTER TABLE members ADD COLUMN IF NOT EXISTS username VARCHAR(80)",
    "ALTER TABLE members ADD COLUMN IF NOT EXISTS facebook VARCHAR(255)",
    "ALTER TABLE members ADD COLUMN IF NOT EXISTS tiktok VARCHAR(255)",
    "ALTER TABLE members ADD COLUMN IF NOT EXISTS linkedin VARCHAR(255)",
    "ALTER TABLE members ADD COLUMN IF NOT EXISTS instagram VARCHAR(255)",
    "ALTER TABLE members ADD COLUMN IF NOT EXISTS x_handle VARCHAR(255)",
    "ALTER TABLE members ADD COLUMN IF NOT EXISTS whatsapp VARCHAR(40)",
    # Unique username, but allow many NULLs (partial unique index).
    "CREATE UNIQUE INDEX IF NOT EXISTS ix_members_username_unique "
    "ON members (username) WHERE username IS NOT NULL",
    "CREATE INDEX IF NOT EXISTS ix_members_phone ON members (phone)",
]


def main() -> int:
    app = create_app()
    with app.app_context():
        print(f"Migrating: {app.config['SQLALCHEMY_DATABASE_URI']}")
        for stmt in STATEMENTS:
            db.session.execute(text(stmt))
            print(f"  ok: {stmt.split(chr(10))[0][:70]}...")
        db.session.commit()
    print("\nMigration complete.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
