import unittest
from bank import billed_amount as b


class T(unittest.TestCase):
    def test_same_ccy(self):
        self.assertEqual(b(1234, 840, 840, 5_000_000), 1234)

    def test_basic(self):
        # 10.00 USD @0.9 = 9.00 EUR, fee 0.09
        self.assertEqual(b(1000, 840, 978, 900_000), 909)

    def test_usd_to_jpy(self):
        # 10.00 USD @150 = 1500 JPY, fee 15
        self.assertEqual(b(1000, 840, 392, 150_000_000), 1515)

    def test_jpy_to_usd(self):
        # 1000 JPY @0.0067 = 6.70 USD -> 670, fee 7 (6.7 half up)
        self.assertEqual(b(1000, 392, 840, 6_700), 670 + 7)

    def test_half_up_conversion(self):
        # 1 minor @0.5 = 0.5 -> 1, fee 0
        self.assertEqual(b(1, 840, 978, 500_000), 1)
        # 0.49 -> 0
        self.assertEqual(b(1, 840, 978, 490_000), 0)

    def test_fee_half_up(self):
        # converted 50 -> fee 0.5 -> 1
        self.assertEqual(b(50, 840, 978, 1_000_000), 51)
        self.assertEqual(b(49, 840, 978, 1_000_000), 49)

    def test_krw(self):
        self.assertEqual(b(100, 410, 392, 100_000), 10 + 0)

    def test_large(self):
        self.assertEqual(b(10**9, 840, 978, 10**8), 10**11 + 10**9)


unittest.main if False else None
