import unittest
from datetime import datetime, timedelta
from app import Studio

START = datetime(2026, 12, 1, 18, 0)
EARLY = START - timedelta(days=2)


class StudioTests(unittest.TestCase):
    def setUp(self):
        self.s = Studio()
        self.s.add_class("spin", "Spin", START, 1)

    def test_full_class(self):
        self.s.book("ana", "spin", now=EARLY)
        with self.assertRaises(ValueError):
            self.s.book("ben", "spin", now=EARLY)

    def test_cancel_promotes_waitlist(self):
        b = self.s.book("ana", "spin", now=EARLY)
        self.s.join_waitlist("ben", "spin")
        self.assertEqual(self.s.cancel(b, now=EARLY), "cancelled")
        self.assertEqual([x["member"] for x in self.s.booked("spin")], ["ben"])

    def test_late_cancel(self):
        b = self.s.book("ana", "spin", now=EARLY)
        self.assertEqual(self.s.cancel(b, now=START - timedelta(hours=1)), "late_cancel")

    def test_no_show_fee(self):
        self.s.book("ana", "spin", now=EARLY)
        self.s.close_class("spin")
        self.assertEqual(self.s.fees["ana"], 5.0)

    def test_no_show_rate(self):
        b = self.s.book("ana", "spin", now=EARLY)
        self.s.check_in(b)
        self.assertEqual(self.s.no_show_rate(), 0.0)


if __name__ == "__main__":
    unittest.main()
