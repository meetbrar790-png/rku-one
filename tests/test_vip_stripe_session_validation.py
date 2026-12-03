import unittest
from vip_stripe_session_validation import verified_test_checkout


class StripeSessionValidationTests(unittest.TestCase):
    def setUp(self):
        self.expected = dict(rku_id=80, reservation_id="reservation-1",
                             session_id="cs_test_example", amount_cents=149900)
        self.session = dict(id="cs_test_example", livemode=False, mode="payment",
                            status="complete", payment_status="paid", currency="usd",
                            amount_total=149900,
                            metadata={"rku_id": "80", "reservation_id": "reservation-1"})

    def test_valid_test_payment(self):
        self.assertTrue(verified_test_checkout(self.session, **self.expected))

    def test_reject_invalid_provider_fields(self):
        for field, value in [
            ("id", "cs_test_other"), ("livemode", True), ("livemode", None),
            ("mode", "subscription"), ("status", "open"),
            ("payment_status", "unpaid"), ("currency", "aud"),
            ("amount_total", 1), ("amount_total", 149900.0),
            ("metadata", None), ("metadata", {"rku_id": "81", "reservation_id": "reservation-1"}),
            ("metadata", {"rku_id": "80", "reservation_id": "other"})
        ]:
            with self.subTest(field=field, value=value):
                self.assertFalse(verified_test_checkout(dict(self.session, **{field: value}), **self.expected))

    def test_reject_reserved_and_free_ids(self):
        for number in (1, 11, 1001, 0, True):
            expected = dict(self.expected, rku_id=number)
            self.assertFalse(verified_test_checkout(self.session, **expected))

    def test_missing_fields_fail_closed(self):
        for field in self.session:
            session = dict(self.session)
            del session[field]
            self.assertFalse(verified_test_checkout(session, **self.expected))
