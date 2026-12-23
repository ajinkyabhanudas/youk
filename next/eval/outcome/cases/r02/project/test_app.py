import unittest
from datetime import date
from app import Brightside

DAY = date(2026, 12, 1)


class BrightsideTests(unittest.TestCase):
    def setUp(self):
        self.b = Brightside()
        self.b.add_cleaner("near", (0, 0), max_per_day=1)
        self.b.add_cleaner("far", (9, 9))
        self.b.add_customer("u1", (1, 1))
        self.b.add_customer("u2", (1, 2))

    def test_nearest_cleaner(self):
        v = self.b.book("u1", DAY)
        self.assertEqual(self.b.visits[v]["cleaner"], "near")

    def test_full_cleaner_skipped(self):
        self.b.book("u1", DAY)
        v = self.b.book("u2", DAY)
        self.assertEqual(self.b.visits[v]["cleaner"], "far")

    def test_complete_and_history(self):
        v = self.b.book("u1", DAY)
        self.b.complete(v, 5)
        self.assertEqual(len(self.b.history("u1")), 1)
        self.assertEqual(self.b.revenue(), 64.0)

    def test_bad_rating(self):
        v = self.b.book("u1", DAY)
        with self.assertRaises(ValueError):
            self.b.complete(v, 0)

    def test_rebooked(self):
        self.b.book("u1", DAY)
        self.assertFalse(self.b.rebooked("u1"))


if __name__ == "__main__":
    unittest.main()
