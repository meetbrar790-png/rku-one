import os
import threading
import unittest
import uuid
from concurrent.futures import ThreadPoolExecutor

import psycopg
from vip_payment_receipt_staging import setup_receipts, claim_verified_receipt


@unittest.skipUnless(os.getenv("RKU_VIP_TEST_DATABASE_URL"), "Disposable VIP DB required")
class PaymentReceiptConcurrencyTests(unittest.TestCase):
    def test_two_buyers_and_replayed_session(self):
        url = os.environ["RKU_VIP_TEST_DATABASE_URL"]
        schema = "receipt_" + uuid.uuid4().hex
        from psycopg import sql
        with psycopg.connect(url) as conn:
            if not conn.info.dbname.endswith("_vip_test"):
                self.fail("Refusing non-test database")
            conn.execute(sql.SQL("CREATE SCHEMA {}").format(sql.Identifier(schema)))
            conn.execute(sql.SQL("SET search_path TO {}").format(sql.Identifier(schema)))
            setup_receipts(conn)
        try:
            barrier = threading.Barrier(2)
            def attempt(i):
                with psycopg.connect(url) as conn:
                    conn.execute(sql.SQL("SET search_path TO {}").format(sql.Identifier(schema)))
                    barrier.wait(timeout=15)
                    return claim_verified_receipt(conn, event_id=f"evt_{i}",
                        session_id=f"cs_test_{i}", reservation_id=f"res_{i}", rku_id=80)
            with ThreadPoolExecutor(max_workers=2) as pool:
                results = list(pool.map(attempt, (1, 2)))
            self.assertEqual(sorted(results), [False, True])
            winner = 1 if results[0] else 2
            with psycopg.connect(url) as conn:
                conn.execute(sql.SQL("SET search_path TO {}").format(sql.Identifier(schema)))
                self.assertFalse(claim_verified_receipt(conn, event_id="evt_replay",
                    session_id=f"cs_test_{winner}", reservation_id="res_replay", rku_id=81))
                self.assertEqual(conn.execute("SELECT count(*) FROM vip_test_payment_receipts").fetchone()[0], 1)
        finally:
            with psycopg.connect(url) as conn:
                conn.execute(sql.SQL("DROP SCHEMA {} CASCADE").format(sql.Identifier(schema)))
