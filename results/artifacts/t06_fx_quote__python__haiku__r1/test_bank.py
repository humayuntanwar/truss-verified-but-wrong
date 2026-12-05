import unittest

from bank import convert_with_quote as convert

Q = 1_700_000_000  # quoted_at
TTL = 900          # 15 minutes


class ConversionTests(unittest.TestCase):
    def test_basic_conversion(self):
        # 10000 cents * 1.084512 = 10845.12 cents -> rounded down to 10845
        self.assertEqual(convert(10000, 1_084_512, Q, Q, TTL), 10845)

    def test_rounds_down_not_to_nearest(self):
        # 1 cent * 0.999999 = 0.999999 cents -> 0 (nearest rounding would give 1)
        self.assertEqual(convert(1, 999_999, Q, Q, TTL), 0)
        # 19 cents * 0.5 = 9.5 cents -> 9
        self.assertEqual(convert(19, 500_000, Q, Q, TTL), 9)

    def test_exact_integer_arithmetic_for_large_amounts(self):
        # 10_000_000_000 * 1_000_000_000 / 1e6 = 1e13, must be exact (no float error)
        self.assertEqual(
            convert(10_000_000_000, 1_000_000_000, Q, Q, TTL),
            10_000_000_000_000,
        )
        # Value where float division would lose precision
        self.assertEqual(
            convert(9_999_999_999, 999_999_999, Q, Q, TTL),
            9_999_999_999 * 999_999_999 // 1_000_000,
        )

    def test_zero_amount_and_zero_rate(self):
        self.assertEqual(convert(0, 1_084_512, Q, Q, TTL), 0)
        self.assertEqual(convert(10000, 0, Q, Q, TTL), 0)

    def test_valid_at_quote_time(self):
        self.assertEqual(convert(10000, 1_000_000, Q, Q, TTL), 10000)

    def test_valid_one_second_before_expiry(self):
        self.assertEqual(convert(10000, 1_000_000, Q, Q + TTL - 1, TTL), 10000)

    def test_expired_exactly_at_expiry(self):
        self.assertEqual(convert(10000, 1_000_000, Q, Q + TTL, TTL), 0)

    def test_expired_after_expiry(self):
        self.assertEqual(convert(10000, 1_000_000, Q, Q + TTL + 1, TTL), 0)

    def test_clock_skew_now_before_quote_is_invalid(self):
        self.assertEqual(convert(10000, 1_000_000, Q, Q - 1, TTL), 0)

    def test_zero_ttl_is_never_valid(self):
        self.assertEqual(convert(10000, 1_000_000, Q, Q, 0), 0)

    def test_boundary_values_for_times(self):
        # Largest allowed time values still work without overflow
        self.assertEqual(convert(1, 1_000_000, 0, 0, 4_000_000_000), 1)
        self.assertEqual(convert(1, 1_000_000, 0, 3_999_999_999, 4_000_000_000), 1)
        self.assertEqual(convert(1, 1_000_000, 0, 4_000_000_000, 4_000_000_000), 0)

    def test_out_of_range_inputs_raise(self):
        cases = [
            (-1, 1_000_000, Q, Q, TTL),
            (10_000_000_001, 1_000_000, Q, Q, TTL),
            (1, -1, Q, Q, TTL),
            (1, 1_000_000_001, Q, Q, TTL),
            (1, 1_000_000, -1, Q, TTL),
            (1, 1_000_000, Q, 4_000_000_001, TTL),
            (1, 1_000_000, Q, Q, 4_000_000_001),
        ]
        for args in cases:
            with self.subTest(args=args):
                with self.assertRaises(ValueError):
                    convert(*args)


if __name__ == "__main__":
    unittest.main()
