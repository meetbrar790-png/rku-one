import unittest
from vip_stripe_checkout_parameters import checkout_parameters
from vip_pricing_policy import proposed_price_usd


class CheckoutParametersTests(unittest.TestCase):
    def test_all_paid_ids(self):
        for number in range(2, 1001):
            if number == 11:
                continue
            with self.subTest(number=number):
                cents = proposed_price_usd(number) * 100
                params = checkout_parameters(rku_id=number, reservation_id='test-reservation', amount_cents=cents)
                self.assertEqual(params['mode'], 'payment')
                self.assertEqual(params['metadata']['rku_id'], str(number))
                self.assertEqual(params['line_items'][0]['price_data']['unit_amount'], cents)
                self.assertEqual(params['line_items'][0]['price_data']['currency'], 'usd')
                with self.assertRaises(ValueError):
                    checkout_parameters(rku_id=number, reservation_id='test-reservation', amount_cents=cents-1)

    def test_ineligible_ids(self):
        for number in (1, 11, 1001, 999999999999, True, 0, -1, '88'):
            with self.subTest(number=number), self.assertRaises(ValueError):
                checkout_parameters(rku_id=number, reservation_id='test-reservation', amount_cents=100)

    def test_invalid_reservation(self):
        for ref in ('', None, 'x'*129):
            with self.assertRaises(ValueError):
                checkout_parameters(rku_id=1000, reservation_id=ref, amount_cents=99900)
