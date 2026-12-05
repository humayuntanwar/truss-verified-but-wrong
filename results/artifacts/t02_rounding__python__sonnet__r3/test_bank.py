import unittest
from bank import to_cents

class T(unittest.TestCase):
    def test_basic(self):
        self.assertEqual(to_cents(0), 0)
        self.assertEqual(to_cents(12345), 123)
        self.assertEqual(to_cents(12355), 124)
        self.assertEqual(to_cents(12350), 124)
        self.assertEqual(to_cents(12250), 122)
        self.assertEqual(to_cents(12251), 123)
        self.assertEqual(to_cents(49), 0)
        self.assertEqual(to_cents(50), 0)
        self.assertEqual(to_cents(150), 2)
        self.assertEqual(to_cents(51), 1)

    def test_negative_symmetric(self):
        for x in [0, 1, 49, 50, 51, 150, 12250, 12350, 12345, 99999]:
            self.assertEqual(to_cents(-x), -to_cents(x))

    def test_extremes(self):
        mx = 2**63 - 1
        mn = -2**63
        self.assertEqual(to_cents(mx), 92233720368547758)
        self.assertEqual(to_cents(mn), -92233720368547758)
        self.assertEqual(to_cents(mn + 1), to_cents(-mx))
        for v in (mx, mn):
            self.assertTrue(-2**63 <= to_cents(v) < 2**63)

if __name__ == "__main__":
    unittest.main()
