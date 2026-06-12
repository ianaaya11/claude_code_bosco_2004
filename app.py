"""Bosco 2004 entry point.

Run locally:
    conda run -n wat python app.py
Then open http://localhost:5001

Initialise the database schema first with:
    conda run -n wat python tools/init_db.py
"""

import os

from bosco import create_app

app = create_app()

if __name__ == "__main__":
    # Port 5000 is taken by macOS AirPlay Receiver, so default to 5001.
    port = int(os.getenv("PORT", "5001"))
    app.run(host="127.0.0.1", port=port, debug=app.config.get("DEBUG", False),
            threaded=True)
