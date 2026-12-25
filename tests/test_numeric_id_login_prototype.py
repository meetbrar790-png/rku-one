import unittest
from unittest.mock import Mock
from pwdlib import PasswordHash
from numeric_id_login_prototype import validate_numeric_id, verify_numeric_id_password


class NumericLoginPrototypeTests(unittest.TestCase):
    def test_validation_preserves_short_vip_and_free_ids(self):
        for value, expected in (("2", 2), ("10", 10), ("13", 13), ("786", 786), ("1001", 1001)):
            with self.subTest(value=value):
                self.assertEqual(validate_numeric_id(value), expected)

    def test_validation_rejects_malformed_and_overlength_ids(self):
        for invalid in (
            "", "0", "0002", "-2", "2.0", "٢", "1000000000000",
            "9223372036854775807", True, None, "1001 ", "+1001",
        ):
            with self.subTest(invalid=invalid):
                self.assertIsNone(validate_numeric_id(invalid))

    def test_twelve_digit_boundary(self):
        for value in ("999999999999", 999999999999):
            self.assertEqual(validate_numeric_id(value), 999999999999)
        self.assertIsNone(validate_numeric_id("1000000000000"))

    def test_huge_input_is_rejected_before_database_query(self):
        conn = Mock()
        self.assertIsNone(verify_numeric_id_password(conn, "9" * 10000, "password"))
        self.assertIsNone(verify_numeric_id_password(conn, 10 ** 5000, "password"))
        conn.execute.assert_not_called()

    def test_correct_password_is_read_only(self):
        conn = Mock()
        conn.execute.return_value.fetchone.return_value = (
            PasswordHash.recommended().hash("secure-password-123"),
        )
        self.assertEqual(
            verify_numeric_id_password(conn, "1001", "secure-password-123"),
            {"rku_id": 1001},
        )
        conn.execute.assert_called_once_with(
            "SELECT password_hash FROM users WHERE rku_id = %s", (1001,)
        )

    def test_incorrect_password(self):
        conn = Mock()
        conn.execute.return_value.fetchone.return_value = (
            PasswordHash.recommended().hash("secure-password-123"),
        )
        self.assertIsNone(verify_numeric_id_password(conn, "1001", "incorrect"))

    def test_missing_user(self):
        conn = Mock()
        conn.execute.return_value.fetchone.return_value = None
        self.assertIsNone(verify_numeric_id_password(conn, "1001", "secure-password-123"))

    def test_invalid_input_does_not_query_database(self):
        conn = Mock()
        self.assertIsNone(verify_numeric_id_password(conn, "0001", "pass"))
        conn.execute.assert_not_called()


if __name__ == "__main__":
    unittest.main()
