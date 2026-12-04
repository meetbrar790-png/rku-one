"""Offline Stripe test checkout request builder; never sends a payment request."""
from vip_pricing_policy import proposed_price_usd
from vip_tier_policy import is_paid_premium_id


def checkout_parameters(*, rku_id, reservation_id, amount_cents):
    """Use only a server-owned, active reservation snapshot.

    The caller must verify ownership, expiry and availability transactionally.
    No client-supplied price or redirect URL is trusted.
    """
    if type(rku_id) is not int or rku_id < 1 or not is_paid_premium_id(rku_id):
        raise ValueError("Not a paid VIP ID")
    if not isinstance(reservation_id, str) or not reservation_id or len(reservation_id) > 128:
        raise ValueError("Invalid reservation reference")
    if type(amount_cents) is not int or amount_cents != proposed_price_usd(rku_id) * 100:
        raise ValueError("Price mismatch")
    return {
        "mode": "payment",
        "payment_method_types": ["card"],
        "line_items": [{"price_data": {"currency": "usd", "unit_amount": amount_cents,
                        "product_data": {"name": f"RKU ONE VIP ID {rku_id}"}},
                        "quantity": 1}],
        "metadata": {"rku_id": str(rku_id), "reservation_id": reservation_id},
        "success_url": "https://rkuone.com/?vip_checkout=returned",
        "cancel_url": "https://rkuone.com/?vip_checkout=cancelled",
    }
