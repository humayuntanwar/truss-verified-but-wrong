import unittest

from bank import processing_fee


class ProcessingFeeTests(unittest.TestCase):
    def test_percentage_plus_flat_fee(self):
        # 2.9% of 10000 = 290, + 30 = 320
        self.assertEqual(processing_fee(10000, 0), 320)

    def test_percentage_rounds_up_to_next_cent(self):
        # 2.9% of 1001 = 29.029 -> 30 cents, + 30 = 60
        self.assertEqual(processing_fee(1001, 0), 60)
        # 2.9% of 1000 = 29 exactly -> no rounding, + 30 = 59
        self.assertEqual(processing_fee(1000, 0), 59)

    def test_fee_is_computed_on_gross_not_discounted_amount(self):
        self.assertEqual(processing_fee(10000, 0), processing_fee(10000, 2500))
        self.assertEqual(processing_fee(10000, 10000), processing_fee(10000, 0))

    def test_minimum_fee_is_50_cents(self):
        # gross 500: ceil(14.5)=15, +30 = 45 -> raised to 50
        self.assertEqual(processing_fee(500, 0), 50)
        # gross 100: ceil(2.9)=3, +30 = 33 -> raised to 50
        self.assertEqual(processing_fee(100, 0), 50)

    def test_fee_exactly_50_is_unchanged(self):
        # gross 667: ceil(19.343)=20, +30 = 50 -> already at the minimum
        self.assertEqual(processing_fee(667, 0), 50)
        # gross 666: ceil(19.314)=20, +30 = 50 as well
        self.assertEqual(processing_fee(666, 0), 50)
        # gross 690: ceil(20.01)=21, +30 = 51 -> above the minimum, kept
        self.assertEqual(processing_fee(690, 0), 51)

    def test_fee_never_exceeds_gross_for_tiny_charges(self):
        self.assertEqual(processing_fee(1, 0), 1)
        self.assertEqual(processing_fee(2, 0), 2)
        self.assertEqual(processing_fee(30, 0), 30)
        self.assertEqual(processing_fee(49, 0), 49)

    def test_zero_gross_has_zero_fee(self):
        self.assertEqual(processing_fee(0, 0), 0)

    def test_cap_at_gross_applies_before_minimum(self):
        # gross 40 < 50 minimum, so the fee is the gross itself
        self.assertEqual(processing_fee(40, 0), 40)

    def test_maximum_gross_is_accepted(self):
        gross = 1_000_000_000_000
        # ceil(2.9% of 1e12) = 29_000_000_000, + 30
        self.assertEqual(processing_fee(gross, 0), 29_000_000_030)

    def test_gross_above_maximum_is_rejected(self):
        with self.assertRaises(ValueError):
            processing_fee(1_000_000_000_001, 0)

    def test_negative_gross_is_rejected(self):
        with self.assertRaises(ValueError):
            processing_fee(-1, 0)

    def test_discount_greater_than_gross_is_rejected(self):
        with self.assertRaises(ValueError):
            processing_fee(1000, 1001)

    def test_negative_discount_is_rejected(self):
        with self.assertRaises(ValueError):
            processing_fee(1000, -1)


if __name__ == "__main__":
    unittest.main()
