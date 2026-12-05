import unittest

from bank import to_cents

INT64_MIN = -(2**63)
INT64_MAX = 2**63 - 1


class ToCentsTests(unittest.TestCase):
    def test_example_from_spec_rounds_down_to_cents(self):
        # 12345 is 1.2345 -> 1.23
        self.assertEqual(to_cents(12345), 123)

    def test_exact_cents_are_unchanged(self):
        self.assertEqual(to_cents(12300), 123)
        self.assertEqual(to_cents(0), 0)
        self.assertEqual(to_cents(100), 1)

    def test_below_half_rounds_down(self):
        self.assertEqual(to_cents(149), 1)
        self.assertEqual(to_cents(12349), 123)

    def test_above_half_rounds_up(self):
        self.assertEqual(to_cents(151), 2)
        self.assertEqual(to_cents(12351), 124)
        self.assertEqual(to_cents(12399), 124)

    def test_exact_half_rounds_to_even_up(self):
        # 1.2350 -> 1.24 (123 is odd, so the half goes up to the even 124)
        self.assertEqual(to_cents(12350), 124)

    def test_exact_half_rounds_to_even_down(self):
        # 1.2250 -> 1.22 (122 is even, stays)
        self.assertEqual(to_cents(12250), 122)

    def test_half_cent_bankers_rounding_sequence(self):
        # 0.0050 -> 0, 0.0150 -> 2, 0.0250 -> 2, 0.0350 -> 4
        self.assertEqual(to_cents(50), 0)
        self.assertEqual(to_cents(150), 2)
        self.assertEqual(to_cents(250), 2)
        self.assertEqual(to_cents(350), 4)

    def test_negative_amounts_round_symmetrically(self):
        for x in [1, 49, 50, 149, 150, 151, 12345, 12350, 12250, 99999, 2**40 + 37]:
            with self.subTest(x=x):
                self.assertEqual(to_cents(-x), -to_cents(x))

    def test_negative_example(self):
        self.assertEqual(to_cents(-12345), -123)
        self.assertEqual(to_cents(-12350), -124)
        self.assertEqual(to_cents(-12250), -122)

    def test_negative_exact_half_rounds_to_even(self):
        self.assertEqual(to_cents(-50), 0)
        self.assertEqual(to_cents(-150), -2)
        self.assertEqual(to_cents(-250), -2)

    def test_zero_is_zero(self):
        self.assertEqual(to_cents(0), 0)

    def test_int64_max(self):
        # 9223372036854775807 / 100 = 92233720368547758.07 -> rounds down
        self.assertEqual(to_cents(INT64_MAX), 92233720368547758)

    def test_int64_min_does_not_overflow(self):
        # Most negative input: result is the negated rounding of 2**63
        result = to_cents(INT64_MIN)
        self.assertEqual(result, -to_cents(2**63))
        self.assertEqual(result, -92233720368547758)
        self.assertGreaterEqual(result, INT64_MIN)
        self.assertLessEqual(result, INT64_MAX)

    def test_result_is_signed_64_bit_for_extremes(self):
        for x in [INT64_MIN, INT64_MIN + 1, INT64_MAX, INT64_MAX - 1]:
            with self.subTest(x=x):
                r = to_cents(x)
                self.assertGreaterEqual(r, INT64_MIN)
                self.assertLessEqual(r, INT64_MAX)


if __name__ == "__main__":
    unittest.main()
