import unittest

from bank import convert_with_quote as convert

T0 = 1_700_000_000
TTL = 300


class ConversionTests(unittest.TestCase):
    def test_basic_conversion(self):
        # 100.00 units at 1.084512 -> 108.4512 -> 10845 minor units (floored)
        self.assertEqual(convert(10000, 1084512, T0, T0, TTL), 10845)

    def test_rounds_down_not_nearest(self):
        # 1 cent at rate 0.5 -> 0.5 cents -> 0
        self.assertEqual(convert(1, 500000, T0, T0, TTL), 0)
        # 3 cents at rate 0.5 -> 1.5 -> 1
        self.assertEqual(convert(3, 500000, T0, T0, TTL), 1)

    def test_rate_of_one(self):
        self.assertEqual(convert(12345, 1_000_000, T0, T0, TTL), 12345)

    def test_zero_amount(self):
        self.assertEqual(convert(0, 1084512, T0, T0, TTL), 0)

    def test_zero_rate(self):
        self.assertEqual(convert(10000, 0, T0, T0, TTL), 0)

    def test_maximum_inputs(self):
        # 1e10 * 1e9 / 1e6 = 1e13
        self.assertEqual(
            convert(10_000_000_000, 1_000_000_000, T0, T0, TTL), 10_000_000_000_000
        )


class ValidityWindowTests(unittest.TestCase):
    def test_valid_at_quote_time(self):
        self.assertEqual(convert(10000, 1000000, T0, T0, TTL), 10000)

    def test_valid_just_before_expiry(self):
        self.assertEqual(convert(10000, 1000000, T0, T0 + TTL - 1, TTL), 10000)

    def test_expired_exactly_at_quoted_plus_ttl(self):
        self.assertEqual(convert(10000, 1000000, T0, T0 + TTL, TTL), 0)

    def test_expired_after_ttl(self):
        self.assertEqual(convert(10000, 1000000, T0, T0 + TTL + 1, TTL), 0)

    def test_clock_skew_now_before_quote_is_invalid(self):
        self.assertEqual(convert(10000, 1000000, T0, T0 - 1, TTL), 0)

    def test_zero_ttl_is_never_valid(self):
        self.assertEqual(convert(10000, 1000000, T0, T0, 0), 0)

    def test_ttl_boundary_with_large_timestamps(self):
        q = 3_999_999_000
        self.assertEqual(convert(100, 1000000, q, q + 999, 1000), 100)
        self.assertEqual(convert(100, 1000000, q, q + 1000, 1000), 0)


class InputRangeTests(unittest.TestCase):
    def test_amount_above_max_raises(self):
        with self.assertRaises(ValueError):
            convert(10_000_000_001, 1000000, T0, T0, TTL)

    def test_negative_amount_raises(self):
        with self.assertRaises(ValueError):
            convert(-1, 1000000, T0, T0, TTL)

    def test_rate_above_max_raises(self):
        with self.assertRaises(ValueError):
            convert(100, 1_000_000_001, T0, T0, TTL)

    def test_negative_rate_raises(self):
        with self.assertRaises(ValueError):
            convert(100, -1, T0, T0, TTL)

    def test_time_above_max_raises(self):
        with self.assertRaises(ValueError):
            convert(100, 1000000, 4_000_000_001, 4_000_000_001, TTL)

    def test_negative_now_raises(self):
        with self.assertRaises(ValueError):
            convert(100, 1000000, T0, -1, TTL)

    def test_negative_ttl_raises(self):
        with self.assertRaises(ValueError):
            convert(100, 1000000, T0, T0, -1)

    def test_non_int_amount_raises_type_error(self):
        with self.assertRaises(TypeError):
            convert(100.0, 1000000, T0, T0, TTL)

    def test_bool_amount_raises_type_error(self):
        with self.assertRaises(TypeError):
            convert(True, 1000000, T0, T0, TTL)


if __name__ == "__main__":
    unittest.main()
