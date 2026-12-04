import os
import unittest
import uuid
import psycopg
from psycopg import sql
from vip_payment_receipt_staging import setup_receipts
from vip_atomic_allocation_staging import atomic_test_allocation


@unittest.skipUnless(os.getenv("RKU_VIP_TEST_DATABASE_URL"), "Disposable VIP DB required")
class AtomicAllocationTests(unittest.TestCase):
    def test_rollback_retry_and_replay(self):
        url = os.environ["RKU_VIP_TEST_DATABASE_URL"]
        schema = "atomic_" + uuid.uuid4().hex
        with psycopg.connect(url) as conn:
            if not conn.info.dbname.endswith("_vip_test"):
                self.fail("Refusing non-test database")
            conn.execute(sql.SQL("CREATE SCHEMA {}").format(sql.Identifier(schema)))
            conn.execute(sql.SQL("SET search_path TO {}").format(sql.Identifier(schema)))
            setup_receipts(conn)
            conn.execute("CREATE TABLE allocations (rku_id BIGINT PRIMARY KEY)")
        try:
            with psycopg.connect(url) as conn:
                conn.execute(sql.SQL("SET search_path TO {}").format(sql.Identifier(schema)))
                args = dict(event_id="evt_atomic", session_id="cs_test_atomic",
                            reservation_id="res_atomic", rku_id=80)
                def allocate(c, reservation, number):
                    c.execute("INSERT INTO allocations VALUES (%s)", (number,))
                    return True
                def fail(c, reservation, number):
                    allocate(c, reservation, number)
                    return False
                with self.assertRaises(ValueError):
                    atomic_test_allocation(conn, **args, allocate=fail)
                self.assertEqual(conn.execute("SELECT count(*) FROM allocations").fetchone()[0], 0)
                self.assertEqual(conn.execute("SELECT count(*) FROM vip_test_payment_receipts").fetchone()[0], 0)
                self.assertTrue(atomic_test_allocation(conn, **args, allocate=allocate))
                self.assertFalse(atomic_test_allocation(conn, **args, allocate=allocate))
            with psycopg.connect(url) as conn:
                conn.execute(sql.SQL("SET search_path TO {}").format(sql.Identifier(schema)))
                self.assertEqual(conn.execute("SELECT count(*) FROM allocations").fetchone()[0], 1)
                self.assertEqual(conn.execute("SELECT count(*) FROM vip_test_payment_receipts").fetchone()[0], 1)
        finally:
            with psycopg.connect(url) as conn:
                conn.execute(sql.SQL("DROP SCHEMA {} CASCADE").format(sql.Identifier(schema)))
