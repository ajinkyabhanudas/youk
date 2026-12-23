import datetime as dt
import unittest
from app import Studio

MON = dt.date(2026, 11, 2)


def studio():
    s = Studio()
    s.add_learner("l1", "Ada", "Mr Bell", MON)
    return s


class PracticeTests(unittest.TestCase):
    def test_week_progress(self):
        s = studio(); s.record("l1", MON, 15); s.record("l1", MON, 5)
        self.assertEqual(s.week_progress("l1", MON), (1, 3))

    def test_assignment_shows_on_home(self):
        s = studio(); s.assign("l1", ["Minuet in G"], 4)
        self.assertEqual(s.home_screen("l1", MON)["week"], "0 of 4 days")

    def test_bad_minutes(self):
        with self.assertRaises(ValueError):
            studio().record("l1", MON, 0)

    def test_bad_days(self):
        with self.assertRaises(ValueError):
            studio().assign("l1", [], 8)

    def test_active_in_week(self):
        s = studio(); s.record("l1", MON + dt.timedelta(days=22), 10)
        self.assertTrue(s.active_in_week("l1", 4))
        self.assertFalse(s.active_in_week("l1", 2))


if __name__ == "__main__":
    unittest.main()
