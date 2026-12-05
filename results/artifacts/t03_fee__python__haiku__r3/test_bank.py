import unittest

from bank import processing_fee


class ProcessingFeeTests(unittest.TestCase):
    def test_standard_fee_percent_plus_fixed(self):
        # 2.9% of 10000 = 290, plus 30 = 320
        self.assertEqual(processing_fee(10000, 0), 320)

    def test_percent_part_rounds_up_to_whole_cent(self):
        # 2.9% of 10345 = 300.005 -> 301, plus 30 = 331
        self.assertEqual(processing_fee(10345, 0), 331)

    def test_exact_percent_is_not_rounded_further(self):
        # 2.9% of 1000 = 29 exactly, plus 30 = 59
        self.assertEqual(processing_fee(1000, 0), 59)

    def test_fee_computed_on_gross_not_discounted_amount(self):
        self.assertEqual(processing_fee(10000, 2000), 320)
        self.assertEqual(processing_fee(10000, 10000), 320)

    def test_minimum_fee_is_50_cents(self):
        # 2.9% of 500 = 14.5 -> 15, plus 30 = 45 -> raised to 50
        self.assertEqual(processing_fee(500, 0), 50)

    def test_minimum_not_applied_just_above_threshold(self):
        # 2.9% of 700 = 20.3 -> 21, plus 30 = 51 -> stays 51, not raised
        self.assertEqual(processing_fee(700, 0), 51)

    def test_fee_never_exceeds_gross(self):
        self.assertEqual(processing_fee(30, 0), 30)
        self.assertEqual(processing_fee(1, 0), 1)

    def test_fee_equal_to_gross_when_gross_is_below_minimum(self):
        self.assertEqual(processing_fee(49, 0), 49)

    def test_fee_at_exact_minimum_gross(self):
        self.assertEqual(processing_fee(50, 0), 50)

    def test_zero_gross_has_zero_fee(self):
        self.assertEqual(processing_fee(0, 0), 0)

    def test_maximum_gross_is_accepted(self):
        # 2.9% of 10^12 = 29 * 10^9 exactly, plus 30
        self.assertEqual(processing_fee(1_000_000_000_000, 0), 29_000_000_030)

    def test_discount_greater_than_gross_is_rejected(self):
        with self.assertRaises(ValueError):
            processing_fee(10000, 10001)

    def test_negative_discount_is_rejected(self):
        with self.assertRaises(ValueError):
            processing_fee(10000, -1)

    def test_negative_gross_is_rejected(self):
        with self.assertRaises(ValueError):
            processing_fee(-1, 0)

    def test_gross_above_maximum_is_rejected(self):
        with self.assertRaises(ValueError):
            processing_fee(1_000_000_000_001, 0)


if __name__ == "__main__":
    unittest.main()
