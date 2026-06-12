"""Paystack client used by the payments blueprint.

Wraps the two calls we need: initialize a transaction (returns a hosted
checkout URL) and verify a transaction by reference after the callback.

Amounts are passed in the major unit (e.g. cedis/naira) and converted to the
minor unit (pesewas/kobo) here, as Paystack requires.
"""

from decimal import Decimal

import requests
from flask import current_app

API_BASE = "https://api.paystack.co"


class PaystackError(RuntimeError):
    pass


def _headers():
    secret = current_app.config.get("PAYSTACK_SECRET_KEY")
    if not secret:
        raise PaystackError(
            "PAYSTACK_SECRET_KEY is not set. Add it to .env to enable payments."
        )
    return {"Authorization": f"Bearer {secret}", "Content-Type": "application/json"}


def initialize_transaction(email: str, amount, reference: str, callback_url: str,
                           metadata: dict | None = None) -> str:
    """Create a transaction and return the hosted authorization URL."""
    minor = int((Decimal(str(amount)) * 100).to_integral_value())
    payload = {
        "email": email,
        "amount": minor,
        "reference": reference,
        "currency": current_app.config.get("PAYSTACK_CURRENCY", "GHS"),
        "callback_url": callback_url,
    }
    if metadata:
        payload["metadata"] = metadata

    resp = requests.post(
        f"{API_BASE}/transaction/initialize",
        json=payload, headers=_headers(), timeout=30,
    )
    data = resp.json()
    if not data.get("status"):
        raise PaystackError(data.get("message", "Paystack initialize failed"))
    return data["data"]["authorization_url"]


def verify_transaction(reference: str) -> dict:
    """Verify a transaction. Returns the 'data' dict; check data['status']."""
    resp = requests.get(
        f"{API_BASE}/transaction/verify/{reference}",
        headers=_headers(), timeout=30,
    )
    data = resp.json()
    if not data.get("status"):
        raise PaystackError(data.get("message", "Paystack verify failed"))
    return data["data"]
