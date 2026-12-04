"""Staging-only payment receipt uniqueness prototype.

Use a disposable PostgreSQL database ending in _vip_test. Receipt insertion
and allocation must ultimately share one transaction. No production wiring.
"""
def _require_test_db(conn):
    if not conn.info.dbname.endswith("_vip_test"):
        raise ValueError("Refusing non-test database")


def setup_receipts(conn):
    _require_test_db(conn)
    conn.execute("""
        CREATE TABLE IF NOT EXISTS vip_test_payment_receipts (
            event_id TEXT PRIMARY KEY,
            session_id TEXT NOT NULL UNIQUE,
            reservation_id TEXT NOT NULL UNIQUE,
            rku_id BIGINT NOT NULL UNIQUE CHECK (rku_id BETWEEN 2 AND 1000 AND rku_id <> 11)
        )
    """)


def claim_verified_receipt(conn, *, event_id, session_id, reservation_id, rku_id):
    """Call only after trusted payment verification and reservation checks.

    Returns False on duplicate. Caller owns transaction; no commit here.
    """
    _require_test_db(conn)
    if not isinstance(event_id, str) or not event_id.startswith("evt_"):
        raise ValueError("Invalid event")
    if not isinstance(session_id, str) or not session_id.startswith("cs_test_"):
        raise ValueError("Invalid test session")
    if not isinstance(reservation_id, str) or not reservation_id:
        raise ValueError("Invalid reservation")
    if type(rku_id) is not int or not 2 <= rku_id <= 1000 or rku_id == 11:
        raise ValueError("Invalid paid ID")
    return conn.execute("""
        INSERT INTO vip_test_payment_receipts (event_id, session_id, reservation_id, rku_id)
        VALUES (%s, %s, %s, %s)
        ON CONFLICT DO NOTHING RETURNING event_id
    """, (event_id, session_id, reservation_id, rku_id)).fetchone() is not None
