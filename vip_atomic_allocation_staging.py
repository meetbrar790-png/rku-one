"""Disposable DB atomic receipt + allocation callback prototype.

Not a production allocator. The trusted caller must verify Stripe and lock
the reservation inside the callback before assigning the ID. The callback
must use the same connection and must never commit or perform external I/O.
"""
from vip_payment_receipt_staging import claim_verified_receipt


def atomic_test_allocation(conn, *, event_id, session_id, reservation_id, rku_id, allocate):
    if not conn.info.dbname.endswith("_vip_test"):
        raise ValueError("Refusing non-test database")
    with conn.transaction():
        claimed = claim_verified_receipt(conn, event_id=event_id,
            session_id=session_id, reservation_id=reservation_id, rku_id=rku_id)
        if not claimed:
            return False
        if allocate(conn, reservation_id, rku_id) is not True:
            raise ValueError("Allocation failed; receipt rolled back")
        return True
