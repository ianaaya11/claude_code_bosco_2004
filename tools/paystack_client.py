"""Standalone Paystack CLI tool (WAT Layer 3).

Verify connectivity and check a transaction without running the web app.
Reads PAYSTACK_SECRET_KEY from .env via the shared _env helper.

    conda run -n wat python tools/paystack_client.py ping
    conda run -n wat python tools/paystack_client.py verify <reference>
"""

import sys
from pathlib import Path

import requests

sys.path.insert(0, str(Path(__file__).resolve().parent))
from _env import get_env  # noqa: E402

API_BASE = "https://api.paystack.co"


def _headers():
    return {"Authorization": f"Bearer {get_env('PAYSTACK_SECRET_KEY')}"}


def ping() -> int:
    """List one transaction to confirm the key works."""
    resp = requests.get(f"{API_BASE}/transaction?perPage=1", headers=_headers(), timeout=30)
    data = resp.json()
    if data.get("status"):
        print("Paystack key OK. API reachable.")
        return 0
    print(f"Paystack error: {data.get('message')}")
    return 1


def verify(reference: str) -> int:
    resp = requests.get(f"{API_BASE}/transaction/verify/{reference}",
                        headers=_headers(), timeout=30)
    data = resp.json()
    if not data.get("status"):
        print(f"Error: {data.get('message')}")
        return 1
    d = data["data"]
    print(f"Reference : {d.get('reference')}")
    print(f"Status    : {d.get('status')}")
    print(f"Amount    : {d.get('amount', 0) / 100:.2f} {d.get('currency')}")
    print(f"Paid at   : {d.get('paid_at')}")
    return 0


def main(argv) -> int:
    if not argv:
        print(__doc__)
        return 1
    cmd = argv[0]
    if cmd == "ping":
        return ping()
    if cmd == "verify" and len(argv) > 1:
        return verify(argv[1])
    print(__doc__)
    return 1


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
