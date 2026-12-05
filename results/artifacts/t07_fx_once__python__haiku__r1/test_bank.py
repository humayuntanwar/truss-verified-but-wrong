import unittest

from bank import billed_amount

USD, EUR, GBP, JPY, KRW = 840, 978, 826, 392, 410


class SameCurrencyTests(unittest.TestCase):
    def test_same_currency_billed_as_is(self):
        self.assertEqual(billed_amount(1000, USD, USD, 1_000_000), 1000)

    def test_same_currency_ignores_rate(self):
        # Rate feed may send any rate; no conversion and no fee.
        self.assertEqual(billed_amount(1000, EUR, EUR, 1_234_567), 1000)
        self.assertEqual(billed_amount(1000, USD, USD, 1), 1000)
        self.assertEqual(billed_amount(1000, USD, USD, 100_000_000), 1000)

    def test_same_zero_decimal_currency(self):
        self.assertEqual(billed_amount(1000, JPY, JPY, 999_999), 1000)

    def test_zero_amount(self):
        self.assertEqual(billed_amount(0, USD, USD, 1_000_000), 0)
        self.assertEqual(billed_amount(0, USD, EUR, 900_000), 0)


class ConversionAndFeeTests(unittest.TestCase):
    def test_usd_to_eur_with_fee(self):
        # 10.00 USD * 0.9 = 9.00 EUR; fee 1% = 0.09 EUR; total 9.09 EUR
        self.assertEqual(billed_amount(1000, USD, EUR, 900_000), 909)

    def test_fee_is_on_converted_amount(self):
        # 100.00 USD at parity -> 100.00 EUR, fee 1.00 EUR -> 101.00 EUR
        self.assertEqual(billed_amount(10_000, USD, EUR, 1_000_000), 10_100)

    def test_usd_to_jpy(self):
        # 10.00 USD * 100 = 1000 JPY; fee 10 JPY; total 1010 JPY
        self.assertEqual(billed_amount(1000, USD, JPY, 100_000_000), 1010)

    def test_jpy_to_usd(self):
        # 1000 JPY * 0.0067 = 6.70 USD; fee 0.067 -> 0.07 USD; total 6.77 USD
        self.assertEqual(billed_amount(1000, JPY, USD, 6_700), 677)

    def test_krw_to_usd(self):
        # 1000 KRW * 0.00074 = 0.74 USD; fee 0.0074 -> 0.01 USD; total 0.75 USD
        self.assertEqual(billed_amount(1000, KRW, USD, 740), 75)

    def test_gbp_to_eur(self):
        # 20.00 GBP * 1.15 = 23.00 EUR; fee 0.23 EUR; total 23.23 EUR
        self.assertEqual(billed_amount(2000, GBP, EUR, 1_150_000), 2323)

    def test_conversion_rounds_half_up(self):
        # 1 cent * 0.5 = 0.5 cent -> 1 cent (half up); fee 0.01 cent -> 0
        self.assertEqual(billed_amount(1, USD, EUR, 500_000), 1)

    def test_conversion_just_below_half_rounds_down(self):
        # 1 cent * 0.4 = 0.4 cent -> 0; fee 0
        self.assertEqual(billed_amount(1, USD, EUR, 400_000), 0)

    def test_conversion_half_up_not_bankers_rounding(self):
        # 5 cents * 0.5 = 2.5 cents -> 3 (banker's rounding would give 2)
        # fee on 3 cents = 0.03 -> 0; total 3
        self.assertEqual(billed_amount(5, USD, EUR, 500_000), 3)

    def test_fee_rounds_half_up(self):
        # converted 50 cents -> fee 0.5 cent -> rounds up to 1; total 51
        self.assertEqual(billed_amount(50, USD, EUR, 1_000_000), 51)

    def test_fee_just_below_half_rounds_down(self):
        # converted 49 cents -> fee 0.49 cent -> 0; total 49
        self.assertEqual(billed_amount(49, USD, EUR, 1_000_000), 49)

    def test_fee_half_up_on_larger_value(self):
        # converted 150 cents -> fee 1.5 cents -> 2; total 152
        self.assertEqual(billed_amount(150, USD, EUR, 1_000_000), 152)

    def test_jpy_target_has_no_decimals(self):
        # 1.00 USD * 100 = 100 JPY; fee 1 JPY; total 101 JPY
        self.assertEqual(billed_amount(100, USD, JPY, 100_000_000), 101)

    def test_jpy_conversion_rounds_half_up(self):
        # 1.00 USD * 50.5 = 50.5 JPY -> 51; fee 0.51 JPY -> 1; total 52
        self.assertEqual(billed_amount(100, USD, JPY, 50_500_000), 52)

    def test_rate_min_value(self):
        # 1 unit of rate (1e-6) on 1e9 cents: 1e9 * 1e-6 = 1000 cents; fee 10
        self.assertEqual(billed_amount(1_000_000_000, USD, EUR, 1), 1010)

    def test_rate_max_value(self):
        # 1e9 cents * 100 = 1e11 cents; fee 1e9 cents
        self.assertEqual(billed_amount(1_000_000_000, USD, EUR, 100_000_000),
                         100_000_000_000 + 1_000_000_000)

    def test_max_amount_accepted(self):
        self.assertEqual(billed_amount(1_000_000_000, USD, USD, 1_000_000), 1_000_000_000)


class ValidationTests(unittest.TestCase):
    def test_amount_above_max_rejected(self):
        with self.assertRaises(ValueError):
            billed_amount(1_000_000_001, USD, EUR, 1_000_000)

    def test_negative_amount_rejected(self):
        with self.assertRaises(ValueError):
            billed_amount(-1, USD, EUR, 1_000_000)

    def test_rate_below_min_rejected(self):
        with self.assertRaises(ValueError):
            billed_amount(1000, USD, EUR, 0)

    def test_rate_above_max_rejected(self):
        with self.assertRaises(ValueError):
            billed_amount(1000, USD, EUR, 100_000_001)


if __name__ == "__main__":
    unittest.main()
