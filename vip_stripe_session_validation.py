"""Offline validation of a server-retrieved Stripe test Checkout Session.

Not a webhook handler. Call only with authenticated provider data and a
server-owned reservation snapshot. No network, allocation or payment writes.
"""
from vip_tier_policy import is_paid_premium_id


def verified_test_checkout(session, *, rku_id, reservation_id, session_id, amount_cents):
    if type(rku_id) is not int or rku_id < 1 or not is_paid_premium_id(rku_id):
        return False
    if type(amount_cents) is not int or amount_cents <= 0:
        return False
    if not isinstance(session_id, str) or not session_id.startswith("cs_test_"):
        return False
    if not isinstance(reservation_id, str) or not reservation_id:
        return False
    if not isinstance(session, dict):
        return False
    metadata = session.get("metadata")
    return (
        session.get("id") == session_id
        and session.get("livemode") is False
        and session.get("mode") == "payment"
        and session.get("status") == "complete"
        and session.get("payment_status") == "paid"
        and session.get("currency") == "usd"
        and type(session.get("amount_total")) is int
        and session["amount_total"] == amount_cents
        and isinstance(metadata, dict)
        and metadata.get("rku_id") == str(rku_id)
        and metadata.get("reservation_id") == reservation_id
    )
