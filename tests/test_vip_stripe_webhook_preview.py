import hashlib
import hmac
import json
import time
import unittest

from vip_stripe_webhook_preview import verify_test_webhook


class StripeWebhookPreviewTests(unittest.TestCase):
    secret = "whsec_offline_unit_test_only"

    def signed(self, body, timestamp=None):
        timestamp = int(time.time()) if timestamp is None else timestamp
        digest = hmac.new(self.secret.encode(), str(timestamp).encode() + b"." + body,
                          hashlib.sha256).hexdigest()
        return f"t={timestamp},v1={digest}"

    def body(self, live=False, event_type="checkout.session.completed"):
        return json.dumps({"id": "evt_test_example", "object": "event",
                           "livemode": live, "type": event_type,
                           "data": {"object": {"id": "cs_test_example",
                                               "object": "checkout.session",
                                               "livemode": live}}}).encode()

    def test_valid_signed_event(self):
        body = self.body()
        self.assertEqual(verify_test_webhook(body, self.signed(body), self.secret),
                         {"event_id": "evt_test_example", "session_id": "cs_test_example"})

    def test_invalid_signature_and_modified_body(self):
        body = self.body()
        with self.assertRaises(Exception):
            verify_test_webhook(body, "t=1,v1=invalid", self.secret)
        with self.assertRaises(Exception):
            verify_test_webhook(body + b" ", self.signed(body), self.secret)

    def test_expired_signature(self):
        body = self.body()
        with self.assertRaises(Exception):
            verify_test_webhook(body, self.signed(body, int(time.time()) - 600), self.secret)

    def test_live_event_rejected(self):
        body = self.body(live=True)
        with self.assertRaises(ValueError):
            verify_test_webhook(body, self.signed(body), self.secret)

    def test_unrelated_event_ignored(self):
        body = self.body(event_type="payment_intent.created")
        self.assertIsNone(verify_test_webhook(body, self.signed(body), self.secret))
