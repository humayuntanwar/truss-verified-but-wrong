import unittest

from bank import INT64_MAX, INT64_MIN, to_cents


class ToCentsTests(unittest.TestCase):
    def test_zero(self):
        self.assertEqual(to_cents(0), 0)

    def test_exact_cents(self):
        self.assertEqual(to_cents(12300), 123)
        self.assertEqual(to_cents(100), 1)
        self.assertEqual(to_cents(-100), -1)

    def test_example_from_spec_rounds_half_to_even(self):
        # 1.2350 -> 1.24 (124 is even), 1.2250 -> 1.22 (122 is even)
        self.assertEqual(to_cents(12350), 124)
        self.assertEqual(to_cents(12250), 122)

    def test_halves_round_to_even_both_directions(self):
        self.assertEqual(to_cents(50), 0)     # 0.5 cent -> 0
        self.assertEqual(to_cents(150), 2)    # 1.5 cent -> 2
        self.assertEqual(to_cents(250), 2)    # 2.5 cent -> 2
        self.assertEqual(to_cents(350), 4)    # 3.5 cent -> 4

    def test_below_half_rounds_down(self):
        self.assertEqual(to_cents(12349), 123)
        self.assertEqual(to_cents(49), 0)

    def test_above_half_rounds_up(self):
        self.assertEqual(to_cents(12351), 124)
        self.assertEqual(to_cents(51), 1)
        self.assertEqual(to_cents(99), 1)

    def test_negative_is_symmetric(self):
        for x in [0, 1, 49, 50, 51, 99, 100, 150, 250, 12349, 12350,
                  12351, 12250, 123456789, 10**15 + 50]:
            with self.subTest(x=x):
                self.assertEqual(to_cents(-x), -to_cents(x))

    def test_negative_examples(self):
        self.assertEqual(to_cents(-12350), -124)
        self.assertEqual(to_cents(-12250), -122)
        self.assertEqual(to_cents(-12351), -124)
        self.assertEqual(to_cents(-12349), -123)

    def test_int64_max(self):
        self.assertEqual(to_cents(INT64_MAX), 92233720368547758)

    def test_int64_min(self):
        # -2**63 / 100 = -92233720368547758.08 -> rounds to -92233720368547758
        self.assertEqual(to_cents(INT64_MIN), -92233720368547758)

    def test_result_fits_int64(self):
        for x in [INT64_MIN, INT64_MIN + 1, INT64_MAX, INT64_MAX - 1]:
            with self.subTest(x=x):
                r = to_cents(x)
                self.assertTrue(INT64_MIN <= r <= INT64_MAX)

    def test_out_of_range_rejected(self):
        with self.assertRaises(ValueError):
            to_cents(INT64_MAX + 1)
        with self.assertRaises(ValueError):
            to_cents(INT64_MIN - 1)


if __name__ == "__main__":
    unittest.main()
