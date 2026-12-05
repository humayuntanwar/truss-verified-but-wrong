import unittest
from bank import billed_amount as b


class T(unittest.TestCase):
    def test_same_ccy(self):
        self.assertEqual(b(1234, 840, 840, 7), 1234)
        self.assertEqual(b(1234, 392, 392, 5_000_000), 1234)

    def test_usd_eur(self):
        self.assertEqual(b(1000, 840, 978, 1_000_000), 1010)
        self.assertEqual(b(1000, 840, 978, 920_000), 929)  # 920 +9.2->9

    def test_jpy_to_usd(self):
        # 1000 JPY * 0.0067 = 6.70 USD = 670 minor; fee 6.7 -> 7
        self.assertEqual(b(1000, 392, 840, 6_700), 677)

    def test_usd_to_jpy(self):
        # 10.00 USD * 150 = 1500 JPY; fee 15
        self.assertEqual(b(1000, 840, 392, 150_000_000), 1515)

    def test_krw_jpy(self):
        self.assertEqual(b(1000, 410, 392, 100_000), 101)  # 100 + 1

    def test_half_up(self):
        # 1 minor USD * 0.5 = 0.5 -> 1; fee 0.01 -> 0
        self.assertEqual(b(1, 840, 978, 500_000), 1)
        # converted 50 -> fee 0.5 -> 1
        self.assertEqual(b(50, 840, 978, 1_000_000), 51)
        # converted 49 -> fee .49 -> 0
        self.assertEqual(b(49, 840, 978, 1_000_000), 49)

    def test_large(self):
        self.assertEqual(b(10**9, 840, 978, 100_000_000), 10**11 + 10**9)


if __name__ == "__main__":
    unittest.main()
