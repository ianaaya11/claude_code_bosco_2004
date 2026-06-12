"""Create all Bosco 2004 database tables in the configured PostgreSQL database.

Idempotent: SQLAlchemy's create_all skips tables that already exist. Run:

    conda run -n wat python tools/init_db.py
"""

import sys
from pathlib import Path

# Make the project root importable so `bosco` and `config` resolve.
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from bosco import create_app, db
from bosco import models  # noqa: F401  (registers models on the metadata)


def main() -> int:
    app = create_app()
    with app.app_context():
        print(f"Connecting to: {app.config['SQLALCHEMY_DATABASE_URI']}")
        db.create_all()
        tables = sorted(db.metadata.tables.keys())
        print("Tables ready:")
        for t in tables:
            print(f"  - {t}")
    print("\nDatabase initialised.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
