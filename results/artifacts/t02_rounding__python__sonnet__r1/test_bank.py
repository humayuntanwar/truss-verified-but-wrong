import unittest
from bank import to_cents


class T(unittest.TestCase):
    def test_basic(self):
        self.assertEqual(to_cents(0), 0)
        self.assertEqual(to_cents(12345), 123)
        self.assertEqual(to_cents(12351), 124)
        self.assertEqual(to_cents(12349), 123)

    def test_halves_even(self):
        self.assertEqual(to_cents(12350), 124)
        self.assertEqual(to_cents(12250), 122)
        self.assertEqual(to_cents(50), 0)
        self.assertEqual(to_cents(150), 2)

    def test_negative_symmetric(self):
        for x in (12350, 12250, 50, 150, 12345, 99, 51, 49):
            self.assertEqual(to_cents(-x), -to_cents(x))
        self.assertEqual(to_cents(-12350), -124)
        self.assertEqual(to_cents(-12250), -122)

    def test_extremes(self):
        mx, mn = 2**63 - 1, -2**63
        self.assertEqual(to_cents(mx), 92233720368547758)
        self.assertEqual(to_cents(mn), -92233720368547758)
        self.assertEqual(to_cents(mn + 1), -to_cents(mx))


if __name__ == "__main__":
    unittest.main()
