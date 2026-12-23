import datetime as dt
import unittest
from app import Bakery, OrderError

NOW = dt.datetime(2026, 11, 2, 9, 0)
TUE = dt.date(2026, 11, 3)


def bakery():
    b = Bakery()
    b.add_cafe("fig", "Fig", "2 Mill Lane")
    return b


class OrderTests(unittest.TestCase):
    def test_place_and_total(self):
        b = bakery()
        o = b.place_order("fig", TUE, {"sourdough": 2, "croissant": 10}, NOW)
        self.assertEqual(b.total(o), 16.7)

    def test_cutoff(self):
        with self.assertRaises(OrderError):
            bakery().place_order("fig", TUE, {"rye": 1}, dt.datetime(2026, 11, 2, 16, 30))

    def test_one_order_per_day(self):
        b = bakery(); b.place_order("fig", TUE, {"rye": 1}, NOW)
        with self.assertRaises(OrderError):
            b.place_order("fig", TUE, {"rye": 1}, NOW)

    def test_history_newest_first(self):
        b = bakery()
        b.place_order("fig", TUE, {"rye": 1}, NOW)
        b.place_order("fig", dt.date(2026, 11, 4), {"rye": 1}, NOW)
        self.assertEqual(b.history("fig")[0]["date"], dt.date(2026, 11, 4))

    def test_rota(self):
        b = bakery(); b.set_rota("fig", 1, {"rye": 3})
        self.assertEqual(len(b.run_rotas(TUE, NOW)), 1)


if __name__ == "__main__":
    unittest.main()
