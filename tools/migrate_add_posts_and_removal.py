"""Add member status feed + removal-voting support.

- Adds soft-removal columns to `members` (removed, removal_reason, removed_at).
- Creates the new tables (member_posts, removal_proposals, removal_votes) via
  SQLAlchemy create_all. Idempotent; safe to re-run.

    conda run -n wat python tools/migrate_add_posts_and_removal.py
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from sqlalchemy import text

from bosco import create_app, db
from bosco import models  # noqa: F401  (registers new tables on the metadata)

COLUMN_STATEMENTS = [
    "ALTER TABLE members ADD COLUMN IF NOT EXISTS removed BOOLEAN NOT NULL DEFAULT FALSE",
    "ALTER TABLE members ADD COLUMN IF NOT EXISTS removal_reason TEXT",
    "ALTER TABLE members ADD COLUMN IF NOT EXISTS removed_at TIMESTAMP",
    "CREATE INDEX IF NOT EXISTS ix_members_removed ON members (removed)",
]


def main() -> int:
    app = create_app()
    with app.app_context():
        print(f"Migrating: {app.config['SQLALCHEMY_DATABASE_URI']}")
        for stmt in COLUMN_STATEMENTS:
            db.session.execute(text(stmt))
            print(f"  ok: {stmt[:70]}...")
        db.session.commit()
        # Create any new tables (member_posts, removal_proposals, removal_votes).
        db.create_all()
        print("  ok: create_all() for new tables")
    print("\nMigration complete.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
