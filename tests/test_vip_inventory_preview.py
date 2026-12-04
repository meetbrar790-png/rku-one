import unittest
from unittest.mock import Mock

from vip_inventory_preview import PAID_IDS, inventory_preview
from vip_pricing_policy import proposed_price_usd


class VIPInventoryPreviewTests(unittest.TestCase):
    def test_complete_priced_inventory(self):
        conn = Mock()
        conn.execute.return_value.fetchall.return_value = []
        rows = inventory_preview(conn)
        self.assertEqual(len(rows), 998)
        self.assertEqual({r["rku_id"] for r in rows}, set(range(2, 1001)) - {11})
        self.assertEqual(len(PAID_IDS), 998)
        for row in rows:
            self.assertEqual(row["price_usd"], proposed_price_usd(row["rku_id"]))
            self.assertGreater(row["price_usd"], 0)
            self.assertFalse(row["availability_verified"])
            self.assertFalse(row["sale_enabled"])

    def test_issued_ids_excluded(self):
        conn = Mock()
        conn.execute.return_value.fetchall.return_value = [(2,), (88,), (1000,)]
        rows = inventory_preview(conn)
        self.assertEqual(len(rows), 995)
        self.assertFalse({2, 88, 1000} & {r["rku_id"] for r in rows})

    def test_database_error_propagates(self):
        conn = Mock()
        conn.execute.side_effect = RuntimeError("database unavailable")
        with self.assertRaises(RuntimeError):
            inventory_preview(conn)
