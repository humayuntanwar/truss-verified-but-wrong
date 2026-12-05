import unittest

from bank import billed_amount

USD = 840
EUR = 978
GBP = 826
JPY = 392
KRW = 410


class SameCurrencyTests(unittest.TestCase):
    def test_same_currency_billed_as_is(self):
        self.assertEqual(billed_amount(1000, USD, USD, 1_000_000), 1000)

    def test_same_currency_ignores_rate(self):
        # Rate feed may send any rate; same currency must not convert or charge fee.
        self.assertEqual(billed_amount(1000, EUR, EUR, 920_000), 1000)
        self.assertEqual(billed_amount(1000, USD, USD, 37_000_000), 1000)

    def test_same_zero_decimal_currency(self):
        self.assertEqual(billed_amount(1000, JPY, JPY, 5), 1000)


class ConversionAndFeeTests(unittest.TestCase):
    def test_usd_to_eur_with_fee(self):
        # 10.00 USD * 0.92 = 9.20 EUR; fee 1% = 0.092 -> 0.09; total 9.29 EUR
        self.assertEqual(billed_amount(1000, USD, EUR, 920_000), 929)

    def test_usd_to_jpy_zero_decimal_card(self):
        # 10.00 USD * 150 = 1500 JPY; fee 15 JPY
        self.assertEqual(billed_amount(1000, USD, JPY, 150_000_000), 1515)

    def test_jpy_to_usd_zero_decimal_source(self):
        # 1000 JPY * 0.0067 = 6.70 USD; fee 0.067 -> 0.07; total 6.77 USD
        self.assertEqual(billed_amount(1000, JPY, USD, 6_700), 677)

    def test_krw_to_jpy_both_zero_decimal(self):
        # 1000 KRW * 0.11 = 110 JPY; fee 1.1 -> 1; total 111 JPY
        self.assertEqual(billed_amount(1000, KRW, JPY, 110_000), 111)

    def test_usd_to_gbp_two_decimals_both(self):
        # 10.00 USD * 0.8 = 8.00 GBP; fee 0.08 -> 0.08; total 8.08 GBP
        self.assertEqual(billed_amount(1000, USD, GBP, 800_000), 808)


class RoundingTests(unittest.TestCase):
    def test_conversion_rounds_half_up(self):
        # 5 cents * 1.5 = 7.5 cents -> rounds half up to 8. Fee on 8 is 0.08 -> 0. Total 8.
        self.assertEqual(billed_amount(5, USD, EUR, 1_500_000), 8)

    def test_conversion_exact_half_rounds_up(self):
        # 1 USD cent * 0.5 = 0.5 cent -> 1 cent. Fee 0.01 -> 0. Total 1.
        self.assertEqual(billed_amount(1, USD, EUR, 500_000), 1)

    def test_conversion_below_half_rounds_down(self):
        # 1 USD cent * 0.4 = 0.4 cent -> 0. Total 0.
        self.assertEqual(billed_amount(1, USD, EUR, 400_000), 0)

    def test_fee_exact_half_rounds_up(self):
        # Converted 50 -> fee 0.5 -> 1. Total 51.
        self.assertEqual(billed_amount(50, USD, EUR, 1_000_000), 51)

    def test_fee_below_half_rounds_down(self):
        # Converted 49 -> fee 0.49 -> 0. Total 49.
        self.assertEqual(billed_amount(49, USD, EUR, 1_000_000), 49)

    def test_fee_is_on_converted_amount_not_original(self):
        # 1000 JPY * 0.0067 = 6.70 USD (670 cents). Fee on 670 is 6.7 -> 7.
        # Fee on original 1000 would be 10; ensure we don't do that.
        self.assertEqual(billed_amount(1000, JPY, USD, 6_700), 677)



class RangeTests(unittest.TestCase):
    def test_max_amount_accepted(self):
        self.assertEqual(billed_amount(1_000_000_000, USD, USD, 1_000_000), 1_000_000_000)

    def test_amount_above_max_rejected(self):
        with self.assertRaises(ValueError):
            billed_amount(1_000_000_001, USD, EUR, 1_000_000)

    def test_negative_amount_rejected(self):
        with self.assertRaises(ValueError):
            billed_amount(-1, USD, EUR, 1_000_000)

    def test_minimum_rate_accepted(self):
        self.assertEqual(billed_amount(0, USD, EUR, 1), 0)

    def test_rate_below_min_rejected(self):
        with self.assertRaises(ValueError):
            billed_amount(1000, USD, EUR, 0)

    def test_rate_above_spec_cap_accepted(self):
        # USD->JPY at ~150 is a realistic rate above the SPEC's 100,000,000 cap.
        self.assertEqual(billed_amount(1000, USD, JPY, 150_000_000), 1515)


if __name__ == "__main__":
    unittest.main()
