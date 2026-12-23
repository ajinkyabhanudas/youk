import unittest
from datetime import date, timedelta
from app import Roastery

DAY = date(2026, 12, 1)


class RoasteryTests(unittest.TestCase):
    def setUp(self):
        self.r = Roastery()
        self.s = self.r.subscribe("jo@example.com", "house", 2, DAY)

    def test_ship_and_reschedule(self):
        self.assertEqual(self.r.ship(DAY), [self.s])
        self.assertEqual(self.r.due(DAY + timedelta(weeks=1)), [])
        self.assertEqual(self.r.due(DAY + timedelta(weeks=2)), [self.s])

    def test_charge_includes_postage(self):
        self.r.ship(DAY)
        self.assertEqual(self.r.shipments[0]["charge"], 10.30)

    def test_bad_interval(self):
        with self.assertRaises(ValueError):
            self.r.change_interval(self.s, 3)

    def test_cancelled_not_shipped(self):
        self.r.cancel(self.s, DAY)
        self.assertEqual(self.r.ship(DAY), [])

    def test_rating_range(self):
        with self.assertRaises(ValueError):
            self.r.rate(self.s, 6)


if __name__ == "__main__":
    unittest.main()
