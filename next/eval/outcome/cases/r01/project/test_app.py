import datetime as dt
import unittest
from app import HireDesk, HireError

D = dt.date(2026, 11, 2)
day = lambda n: D + dt.timedelta(days=n)


def desk():
    d = HireDesk()
    d.add_item("mixer1", "mixer", 20.0, "north")
    d.add_customer("c1", "Lee", mobile="07000 000000")
    return d


class HireTests(unittest.TestCase):
    def test_on_time_charge(self):
        d = desk(); h = d.hire("c1", "mixer1", D, day(2))
        self.assertEqual(d.return_item(h, day(2)), 60.0)

    def test_late_charge(self):
        d = desk(); h = d.hire("c1", "mixer1", D, D)
        self.assertEqual(d.return_item(h, day(1)), 50.0)

    def test_no_double_booking(self):
        d = desk(); d.hire("c1", "mixer1", D, day(2))
        with self.assertRaises(HireError):
            d.hire("c1", "mixer1", day(1), day(3))

    def test_due_and_overdue(self):
        d = desk(); h = d.hire("c1", "mixer1", D, day(1))
        self.assertEqual(d.due_on(day(1)), [h])
        self.assertEqual(d.overdue(day(2)), [h])


if __name__ == "__main__":
    unittest.main()
