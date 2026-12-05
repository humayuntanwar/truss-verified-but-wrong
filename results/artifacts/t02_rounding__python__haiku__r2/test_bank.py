import unittest

from bank import INT64_MAX, INT64_MIN, to_cents


class ToCentsTests(unittest.TestCase):
    def test_spec_examples(self):
        # 1.2350 -> 1.24 (tie, 123 is odd so round up to even 124)
        self.assertEqual(to_cents(12350), 124)
        # 1.2250 -> 1.22 (tie, 122 is already even)
        self.assertEqual(to_cents(12250), 122)

    def test_zero(self):
        self.assertEqual(to_cents(0), 0)

    def test_exact_cents_unchanged(self):
        self.assertEqual(to_cents(12300), 123)
        self.assertEqual(to_cents(100), 1)

    def test_below_half_rounds_down(self):
        self.assertEqual(to_cents(12349), 123)
        self.assertEqual(to_cents(12301), 123)
        self.assertEqual(to_cents(49), 0)    # 0.49 cent -> 0

    def test_above_half_rounds_up(self):
        self.assertEqual(to_cents(12351), 124)
        self.assertEqual(to_cents(12399), 124)
        self.assertEqual(to_cents(51), 1)    # 0.51 cent -> 1
        self.assertEqual(to_cents(99), 1)    # 0.99 cent -> 1

    def test_exact_half_rounds_to_even(self):
        self.assertEqual(to_cents(50), 0)    # 0.5 cent -> 0 (even)
        self.assertEqual(to_cents(150), 2)   # 1.5 cent -> 2 (even)
        self.assertEqual(to_cents(250), 2)   # 2.5 cent -> 2 (even)
        self.assertEqual(to_cents(350), 4)   # 3.5 cent -> 4 (even)
        self.assertEqual(to_cents(12450), 124)  # 124.5 cent -> 124 (even)
        self.assertEqual(to_cents(12550), 126)  # 125.5 cent -> 126 (even)

    def test_negative_mirrors_positive(self):
        self.assertEqual(to_cents(-12350), -124)
        self.assertEqual(to_cents(-12250), -122)
        self.assertEqual(to_cents(-12349), -123)
        self.assertEqual(to_cents(-12351), -124)
        self.assertEqual(to_cents(-50), 0)
        self.assertEqual(to_cents(-150), -2)

    def test_symmetry_over_range(self):
        for x in range(-2000, 2001):
            with self.subTest(x=x):
                self.assertEqual(to_cents(-x), -to_cents(x))

    def test_int64_max(self):
        # 92233720368547758.07 -> ...758 (remainder 7 rounds down)
        self.assertEqual(to_cents(INT64_MAX), 92233720368547758)

    def test_int64_min(self):
        # -922337203685477580.8 cents -> -...581 (remainder 8 rounds away from zero)
        self.assertEqual(to_cents(INT64_MIN), -92233720368547758)

    def test_result_fits_in_int64(self):
        self.assertTrue(INT64_MIN <= to_cents(INT64_MIN) <= INT64_MAX)
        self.assertTrue(INT64_MIN <= to_cents(INT64_MAX) <= INT64_MAX)

    def test_out_of_range_rejected(self):
        with self.assertRaises(ValueError):
            to_cents(INT64_MAX + 1)
        with self.assertRaises(ValueError):
            to_cents(INT64_MIN - 1)


if __name__ == "__main__":
    unittest.main()
