import unittest

from bank import billed_amount

USD, EUR, GBP, JPY, KRW = 840, 978, 826, 392, 410


class SameCurrencyTests(unittest.TestCase):
    def test_bills_amount_exactly(self):
        self.assertEqual(billed_amount(1234, USD, USD, 1_000_000), 1234)

    def test_ignores_rate_that_is_not_one(self):
        self.assertEqual(billed_amount(1234, EUR, EUR, 77_000_000), 1234)
        self.assertEqual(billed_amount(1234, EUR, EUR, 1), 1234)

    def test_no_fee(self):
        self.assertEqual(billed_amount(10_000, GBP, GBP, 1_000_000), 10_000)

    def test_zero_decimal_same_currency(self):
        self.assertEqual(billed_amount(1000, JPY, JPY, 1_000_000), 1000)


class ConversionTests(unittest.TestCase):
    def test_usd_to_eur_with_fee(self):
        # 10.00 USD * 0.9 = 9.00 EUR = 900 minor; fee 9 -> 909
        self.assertEqual(billed_amount(1000, USD, EUR, 900_000), 909)

    def test_rate_one_with_half_up_fee(self):
        # 50 * 1.0 = 50; fee 0.5 rounds half up to 1 -> 51
        self.assertEqual(billed_amount(50, USD, EUR, 1_000_000), 51)

    def test_zero_amount(self):
        self.assertEqual(billed_amount(0, USD, EUR, 900_000), 0)

    def test_jpy_source_scales_to_two_decimal_card(self):
        # 1000 JPY * 0.0065 USD/JPY = 6.50 USD = 650 minor; fee 6.5 -> 7 -> 657
        self.assertEqual(billed_amount(1000, JPY, USD, 6_500), 657)

    def test_two_decimal_source_scales_to_zero_decimal_card(self):
        # 10.00 USD * 90 JPY/USD = 900 JPY; fee 9 -> 909
        self.assertEqual(billed_amount(1000, USD, JPY, 90_000_000), 909)

    def test_krw_is_zero_decimal(self):
        # 10.00 USD * 50 KRW/USD = 500 KRW; fee 5 -> 505
        self.assertEqual(billed_amount(1000, USD, KRW, 50_000_000), 505)

    def test_krw_source_is_zero_decimal(self):
        # 1 KRW * 0.00077 USD/KRW = 0.00077 USD = 0.077 cents -> 0
        self.assertEqual(billed_amount(1, KRW, USD, 770), 0)

    def test_conversion_rounds_half_up(self):
        # 1 cent * 0.5 = 0.5 -> 1; fee 0.01 -> 0; total 1
        self.assertEqual(billed_amount(1, USD, EUR, 500_000), 1)

    def test_conversion_rounds_below_half_down(self):
        # 1 cent * 0.4 = 0.4 -> 0; total 0
        self.assertEqual(billed_amount(1, USD, EUR, 400_000), 0)

    def test_fee_rounds_half_up(self):
        # converted 49 -> fee 0.49 -> 0 -> 49
        self.assertEqual(billed_amount(49, USD, EUR, 1_000_000), 49)
        # converted 50 -> fee 0.5 -> 1 -> 51
        self.assertEqual(billed_amount(50, USD, EUR, 1_000_000), 51)

    def test_fee_is_on_converted_amount(self):
        # 200.00 USD * 0.5 = 100.00 EUR = 10000 minor; fee 100 -> 10100
        self.assertEqual(billed_amount(20_000, USD, EUR, 500_000), 10_100)

    def test_conversion_done_once_then_fee(self):
        # 1000 * 1.333333 = 1333.333 -> 1333; fee 13.33 -> 13 -> 1346
        self.assertEqual(billed_amount(1000, USD, EUR, 1_333_333), 1346)

    def test_max_amount_and_max_rate(self):
        # 1e9 * 100 = 1e11 converted; fee 1e9 -> 101_000_000_000
        self.assertEqual(billed_amount(1_000_000_000, USD, EUR, 100_000_000),
                         101_000_000_000)

    def test_min_rate(self):
        # 100000 * 0.000001 = 0.1 -> 0
        self.assertEqual(billed_amount(100_000, USD, EUR, 1), 0)


class ValidationTests(unittest.TestCase):
    def test_amount_above_max_rejected(self):
        with self.assertRaises(ValueError):
            billed_amount(1_000_000_001, USD, EUR, 1_000_000)

    def test_negative_amount_rejected(self):
        with self.assertRaises(ValueError):
            billed_amount(-1, USD, EUR, 1_000_000)

    def test_rate_below_min_rejected_when_converting(self):
        with self.assertRaises(ValueError):
            billed_amount(100, USD, EUR, 0)

    def test_rate_above_max_rejected_when_converting(self):
        with self.assertRaises(ValueError):
            billed_amount(100, USD, EUR, 100_000_001)


if __name__ == "__main__":
    unittest.main()
