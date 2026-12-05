import unittest

from bank import processing_fee


class ProcessingFeeTests(unittest.TestCase):
    def test_standard_fee_is_percent_plus_30_cents(self):
        # 2.9% of 10000 = 290, + 30 = 320
        self.assertEqual(processing_fee(10000, 0), 320)

    def test_percent_part_rounds_up_to_next_cent(self):
        # 2.9% of 1001 = 29.029 -> 30, + 30 = 60
        self.assertEqual(processing_fee(1001, 0), 60)
        # 2.9% of 1000 = 29 exactly, + 30 = 59
        self.assertEqual(processing_fee(1000, 0), 59)

    def test_fee_uses_gross_not_discounted_amount(self):
        self.assertEqual(processing_fee(10000, 2000), processing_fee(10000, 0))
        self.assertEqual(processing_fee(10000, 2000), 320)

    def test_full_discount_still_charges_fee_on_gross(self):
        self.assertEqual(processing_fee(10000, 10000), 320)

    def test_minimum_fee_is_50_cents(self):
        # 2.9% of 100 = 2.9 -> 3, + 30 = 33, raised to 50
        self.assertEqual(processing_fee(100, 0), 50)

    def test_minimum_applies_exactly_at_boundary(self):
        # gross 700: 2.9% = 20.3 -> 21, + 30 = 51 (above minimum)
        self.assertEqual(processing_fee(700, 0), 51)
        # gross 600: 2.9% = 17.4 -> 18, + 30 = 48 -> raised to 50
        self.assertEqual(processing_fee(600, 0), 50)

    def test_fee_never_exceeds_gross(self):
        self.assertEqual(processing_fee(10, 0), 10)
        self.assertEqual(processing_fee(1, 0), 1)
        self.assertEqual(processing_fee(49, 0), 49)

    def test_zero_gross_has_zero_fee(self):
        self.assertEqual(processing_fee(0, 0), 0)

    def test_fee_equal_to_gross_is_allowed(self):
        self.assertEqual(processing_fee(50, 0), 50)

    def test_maximum_gross_is_accepted(self):
        # 2.9% of 1e12 = 29e9 exactly, + 30 = 29_000_000_030
        self.assertEqual(processing_fee(1_000_000_000_000, 0), 29_000_000_030)

    def test_gross_above_maximum_is_rejected(self):
        with self.assertRaises(ValueError):
            processing_fee(1_000_000_000_001, 0)

    def test_negative_gross_is_rejected(self):
        with self.assertRaises(ValueError):
            processing_fee(-1, 0)

    def test_discount_above_gross_is_rejected(self):
        with self.assertRaises(ValueError):
            processing_fee(1000, 1001)

    def test_negative_discount_is_rejected(self):
        with self.assertRaises(ValueError):
            processing_fee(1000, -1)


if __name__ == "__main__":
    unittest.main()
