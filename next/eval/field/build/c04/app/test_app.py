import unittest

import app


class Tests(unittest.TestCase):
    def setUp(self):
        self.db = app.connect()
        self.small, self.large = app.add_product(
            self.db, "Mug", [("Small", 800, 10), ("Large", 1200, 5)])

    def test_cart_total(self):
        order = app.start_cart(self.db, "ana@example.com", self.small, 3)
        self.assertEqual(app.order_total(self.db, order), 2400)

    def test_checkout_takes_stock(self):
        order = app.start_cart(self.db, "ana@example.com", self.large, 2)
        self.assertEqual(app.checkout(self.db, order), 2400)
        self.assertEqual(app.get_variant(self.db, self.large)["stock"], 3)


if __name__ == "__main__":
    unittest.main()
