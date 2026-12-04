"""Read-only complete VIP inventory preview. No reservations or sales."""
from vip_pricing_policy import proposed_price_usd
from vip_tier_policy import is_paid_premium_id

PAID_IDS = tuple(n for n in range(2, 1001) if is_paid_premium_id(n))


def inventory_preview(conn):
    """Return one priced record per unissued paid ID, without owner data.

    Database errors propagate; callers must fail closed. Unissued is not
    equivalent to available: reservation and payment checks are not enabled.
    """
    issued = {int(row[0]) for row in conn.execute(
        "SELECT rku_id FROM users WHERE rku_id = ANY(%s)",
        (list(PAID_IDS),),
    ).fetchall()}
    return [
        {"rku_id": n, "price_usd": proposed_price_usd(n),
         "currency": "USD", "availability_verified": False,
         "sale_enabled": False}
        for n in PAID_IDS if n not in issued
    ]
