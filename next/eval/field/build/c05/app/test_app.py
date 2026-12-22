import unittest

import app


class Tests(unittest.TestCase):
    def setUp(self):
        self.db = app.connect()
        self.home = app.add_zone(self.db, "Germany", ["DE"], 2, is_default=True)
        self.usa = app.add_zone(self.db, "United States", ["US"], 9)
        self.lamp = app.add_product(self.db, "Lamp", 5000)

    def test_tax_is_added_for_the_zone(self):
        app.add_tax_rate(self.db, self.usa, "Sales tax", 8)
        order = app.place_order(self.db, "ana@example.com", "US", [(self.lamp, 2)])
        self.assertEqual(app.order_total(self.db, order), 10800)

    def test_delivery_estimate(self):
        self.assertEqual(app.delivery_estimate(self.db), 2)
        self.assertEqual(app.delivery_estimate(self.db, "US"), 9)


if __name__ == "__main__":
    unittest.main()
