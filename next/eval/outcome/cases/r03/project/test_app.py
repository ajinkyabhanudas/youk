import datetime as dt
import unittest
from app import SwimSchool, BookingError

OPEN = dt.datetime(2026, 8, 10, 7, 0)


def school():
    s = SwimSchool()
    s.add_class("Sat 09:00", "Kai", 2)
    s.add_term("autumn", OPEN, dt.date(2026, 9, 7), 96)
    return s


class SwimTests(unittest.TestCase):
    def test_book(self):
        s = school(); s.book("k1", "autumn", "Sat 09:00", OPEN)
        self.assertEqual(s.spaces_left("autumn", "Sat 09:00"), 5)

    def test_not_open(self):
        with self.assertRaises(BookingError):
            school().book("k1", "autumn", "Sat 09:00", OPEN - dt.timedelta(hours=1))

    def test_full(self):
        s = school()
        for i in range(6):
            s.book("k%d" % i, "autumn", "Sat 09:00", OPEN)
        with self.assertRaises(BookingError):
            s.book("late", "autumn", "Sat 09:00", OPEN)

    def test_reenrolment(self):
        s = school()
        s.add_term("summer", OPEN, dt.date(2026, 4, 20), 90)
        s.book("k1", "summer", "Sat 09:00", OPEN); s.book("k2", "summer", "Sat 09:00", OPEN)
        s.book("k1", "autumn", "Sat 09:00", OPEN)
        self.assertEqual(s.reenrolment_rate("summer", "autumn"), 0.5)


if __name__ == "__main__":
    unittest.main()
