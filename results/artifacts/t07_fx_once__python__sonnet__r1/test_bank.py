import unittest
from bank import billed_amount as b


class T(unittest.TestCase):
    def test_same_ccy_no_fee(self):
        self.assertEqual(b(1234, 840, 840, 5_000_000), 1234)

    def test_same_scale(self):
        self.assertEqual(b(1000, 840, 978, 1_000_000), 1010)

    def test_usd_to_jpy(self):
        # 10.00 USD * 150 = 1500 JPY, fee 15
        self.assertEqual(b(1000, 840, 392, 150_000_000), 1515)

    def test_jpy_to_usd(self):
        # 1000 JPY * 0.0065 = 6.50 USD = 650; fee 6.5 -> 7
        self.assertEqual(b(1000, 392, 840, 6_500), 657)

    def test_krw_to_jpy(self):
        self.assertEqual(b(1000, 410, 392, 100_000), 101)

    def test_round_half_up_conversion(self):
        # 1 cent * 0.5 = 0.5 cent -> 1
        self.assertEqual(b(1, 840, 978, 500_000), 1)
        # 0.49 -> 0
        self.assertEqual(b(1, 840, 978, 490_000), 0)

    def test_fee_half_up(self):
        # conv 50 -> fee 0.5 -> 1
        self.assertEqual(b(50, 840, 978, 1_000_000), 51)
        self.assertEqual(b(49, 840, 978, 1_000_000), 49)

    def test_large(self):
        self.assertEqual(b(10**9, 840, 978, 100_000_000), 10**9 * 100 + 10**9)


if __name__ == "__main__":
    unittest.main()
