"""Check that large numeric IDs survive signed session token round trips."""
import unittest
from unittest.mock import patch
from mail_auth import issue_token, authenticated_id


class LargeRkuIdAuthTests(unittest.TestCase):
    @patch.dict("os.environ", {"RKU_SESSION_SECRET": "offline-test-secret-not-for-production"})
    def test_large_id_round_trip(self):
        for number in (50000, 200000, 88888888, 2147483648, 999999999999):
            with self.subTest(number=number):
                token = issue_token(number)
                result = authenticated_id("Bearer " + token)
                self.assertEqual(result, number)
                self.assertIs(type(result), int)
