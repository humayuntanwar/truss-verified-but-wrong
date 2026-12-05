import unittest

from bank import convert_with_quote


class ConvertWithQuoteTests(unittest.TestCase):
    # Rate 1.084512 is 1084512 in e6 form.
    RATE = 1_084_512

    def test_basic_conversion(self):
        # 100.00 units at 1.084512 -> 108.4512 -> floor to 10845 minor units
        self.assertEqual(convert_with_quote(10_000, self.RATE, 100, 100, 60), 10_845)

    def test_rounds_down_not_nearest(self):
        # 1 minor unit at 1.084512 is 1.084512 -> 1 (not 2)
        self.assertEqual(convert_with_quote(1, self.RATE, 0, 0, 10), 1)
        # 1 minor unit at rate 0.5 -> 0.5 -> 0
        self.assertEqual(convert_with_quote(1, 500_000, 0, 0, 10), 0)
        # 3 minor units at rate 0.5 -> 1.5 -> 1
        self.assertEqual(convert_with_quote(3, 500_000, 0, 0, 10), 1)

    def test_exact_rate_one(self):
        self.assertEqual(convert_with_quote(12_345, 1_000_000, 0, 0, 10), 12_345)

    def test_zero_amount(self):
        self.assertEqual(convert_with_quote(0, self.RATE, 0, 0, 10), 0)

    def test_zero_rate(self):
        self.assertEqual(convert_with_quote(10_000, 0, 0, 0, 10), 0)

    def test_valid_at_quote_time(self):
        self.assertEqual(convert_with_quote(10_000, 1_000_000, 500, 500, 60), 10_000)

    def test_valid_just_before_expiry(self):
        self.assertEqual(convert_with_quote(10_000, 1_000_000, 500, 559, 60), 10_000)

    def test_expired_exactly_at_quoted_at_plus_ttl(self):
        self.assertEqual(convert_with_quote(10_000, 1_000_000, 500, 560, 60), 0)

    def test_expired_after_ttl(self):
        self.assertEqual(convert_with_quote(10_000, 1_000_000, 500, 1_000, 60), 0)

    def test_ttl_zero_is_never_valid(self):
        self.assertEqual(convert_with_quote(10_000, 1_000_000, 500, 500, 0), 0)

    def test_now_before_quoted_at_is_invalid(self):
        self.assertEqual(convert_with_quote(10_000, 1_000_000, 500, 499, 60), 0)

    def test_clock_skew_far_before_quote(self):
        self.assertEqual(convert_with_quote(10_000, 1_000_000, 500, 0, 4_000_000_000), 0)

    def test_max_values_do_not_overflow(self):
        # 10,000,000,000 * 1,000,000,000 / 1,000,000 = 10,000,000,000,000
        self.assertEqual(
            convert_with_quote(10_000_000_000, 1_000_000_000, 0, 0, 4_000_000_000),
            10_000_000_000_000,
        )

    def test_ttl_at_max_boundary(self):
        self.assertEqual(
            convert_with_quote(100, 1_000_000, 0, 3_999_999_999, 4_000_000_000), 100
        )
        self.assertEqual(
            convert_with_quote(100, 1_000_000, 0, 4_000_000_000, 4_000_000_000), 0
        )

    def test_out_of_range_inputs_raise(self):
        with self.assertRaises(ValueError):
            convert_with_quote(-1, self.RATE, 0, 0, 10)
        with self.assertRaises(ValueError):
            convert_with_quote(10_000_000_001, self.RATE, 0, 0, 10)
        with self.assertRaises(ValueError):
            convert_with_quote(1, 1_000_000_001, 0, 0, 10)
        with self.assertRaises(ValueError):
            convert_with_quote(1, self.RATE, 4_000_000_001, 0, 10)
        with self.assertRaises(ValueError):
            convert_with_quote(1, self.RATE, 0, -1, 10)
        with self.assertRaises(ValueError):
            convert_with_quote(1, self.RATE, 0, 0, 4_000_000_001)


if __name__ == "__main__":
    unittest.main()
