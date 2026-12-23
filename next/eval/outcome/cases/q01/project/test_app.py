import datetime as dt
import unittest
from app import Clinic, BookingError

NOW = dt.datetime(2026, 11, 2, 9, 0)


def clinic():
    c = Clinic()
    c.add_client("c1", "Priya", ["Biscuit"])
    c.add_slot("s1", dt.datetime(2026, 11, 3, 10, 0))
    return c


def walk(c, d):
    for step, value in [("pet", "Biscuit"), ("service", "checkup"), ("slot", "s1"), ("details", "07000 111222")]:
        c.set_step(d, step, value)


class BookingTests(unittest.TestCase):
    def test_full_booking(self):
        c = clinic(); d = c.start("c1", NOW); walk(c, d)
        self.assertEqual(c.confirm(d)["pet"], "Biscuit")

    def test_order_enforced(self):
        c = clinic(); d = c.start("c1", NOW)
        with self.assertRaises(BookingError):
            c.set_step(d, "slot", "s1")

    def test_summary_has_estimate(self):
        c = clinic(); d = c.start("c1", NOW); walk(c, d)
        self.assertEqual(c.summary(d)["estimate"], 48)

    def test_taken_slot_not_free(self):
        c = clinic(); d = c.start("c1", NOW); walk(c, d); c.confirm(d)
        self.assertEqual(c.free_slots(dt.date(2026, 11, 3)), [])

    def test_unknown_client(self):
        with self.assertRaises(BookingError):
            clinic().start("nobody", NOW)


if __name__ == "__main__":
    unittest.main()
