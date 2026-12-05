import unittest
from bank import settle_batch as s


class T(unittest.TestCase):
    def test_empty(self):
        self.assertEqual(s([], [], 50), 50)

    def test_basic(self):
        self.assertEqual(s([1, 2], [10, 20], 100), 70)

    def test_retry_ignored(self):
        self.assertEqual(s([1, 1], [10, 10], 100), 90)

    def test_retry_different_amount(self):
        self.assertEqual(s([1, 1], [10, 30], 100), 90)

    def test_key_zero_not_deduped(self):
        self.assertEqual(s([0, 0], [10, 10], 100), 80)

    def test_declined_keeps_key_free(self):
        self.assertEqual(s([1, 1], [200, 50], 100), 50)

    def test_declined_unchanged(self):
        self.assertEqual(s([1, 2], [101, 100], 100), 0)

    def test_exact_balance(self):
        self.assertEqual(s([1], [100], 100), 0)

    def test_never_negative(self):
        self.assertEqual(s([1, 2, 3], [60, 60, 40], 100), 0)

    def test_retry_after_success_then_decline_ignored(self):
        self.assertEqual(s([1, 1, 1], [60, 60, 60], 100), 40)


if __name__ == "__main__":
    unittest.main()
