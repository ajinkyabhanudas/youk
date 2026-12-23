import unittest
from datetime import date, datetime
from app import Portal

MORNING = datetime(2026, 12, 1, 9, 0)


class PortalTests(unittest.TestCase):
    def setUp(self):
        self.p = Portal()
        self.p.add_account("c1", "Bean Bar", "hi@beanbar.example")

    def test_cutoff(self):
        self.assertEqual(self.p.earliest_delivery(MORNING), date(2026, 12, 2))
        self.assertEqual(self.p.earliest_delivery(MORNING.replace(hour=15)), date(2026, 12, 3))

    def test_order_total(self):
        oid = self.p.place_order("c1", {"sourdough": 10}, date(2026, 12, 2), MORNING)
        self.assertEqual(self.p.orders[oid]["total"], 32.0)

    def test_minimum(self):
        with self.assertRaises(ValueError):
            self.p.place_order("c1", {"baguette": 2}, date(2026, 12, 2), MORNING)

    def test_bake_list_excludes_cancelled(self):
        oid = self.p.place_order("c1", {"rye": 10}, date(2026, 12, 3), MORNING)
        self.p.cancel_order(oid, MORNING)
        self.assertEqual(self.p.bake_list(date(2026, 12, 3)), {})

    def test_history_newest_first(self):
        a = self.p.place_order("c1", {"rye": 10}, date(2026, 12, 3), MORNING)
        b = self.p.place_order("c1", {"rye": 10}, date(2026, 12, 4), MORNING.replace(hour=10))
        self.assertEqual([o["id"] for o in self.p.history("c1")], [b, a])


if __name__ == "__main__":
    unittest.main()
