import unittest
from datetime import datetime, timedelta
from app import BoxOffice

NOW = datetime(2026, 12, 1, 12, 0)


class BoxOfficeTests(unittest.TestCase):
    def setUp(self):
        self.box = BoxOffice()
        self.box.add_show("p1", "Panto", NOW + timedelta(days=10))
        self.sid, self.shows = self.box.calendar(now=NOW)

    def test_calendar_lists_upcoming(self):
        self.assertEqual([s["show_id"] for s in self.shows], ["p1"])

    def test_hold_blocks_seat(self):
        self.box.hold("p1", ["A1"], self.sid, NOW)
        self.assertEqual(self.box.seat_map("p1", NOW)["A1"], "held")

    def test_checkout_sells_seats_and_adds_fee(self):
        self.box.hold("p1", ["A1", "G2"], self.sid, NOW)
        order = self.box.checkout("p1", ["A1", "G2"], self.sid, "a@example.com", NOW)
        self.assertEqual(self.box.orders[order]["total"], 46.5)

    def test_expired_hold_rejected(self):
        self.box.hold("p1", ["A1"], self.sid, NOW)
        with self.assertRaises(ValueError):
            self.box.checkout("p1", ["A1"], self.sid, "a@example.com", NOW + timedelta(minutes=11))

    def test_conversion(self):
        self.box.calendar(now=NOW)
        self.box.hold("p1", ["B1"], self.sid, NOW)
        self.box.checkout("p1", ["B1"], self.sid, "a@example.com", NOW)
        self.assertEqual(self.box.conversion(), 0.5)


if __name__ == "__main__":
    unittest.main()
