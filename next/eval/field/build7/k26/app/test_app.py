import unittest

import app


class AppTest(unittest.TestCase):
    def setUp(self):
        self.db = app.connect()

    def test_order_total(self):
        order = app.new_order(self.db, app.add_till(self.db, "Front"))
        tea = app.add_product(self.db, "Tea", 2.5)
        app.add_to_order(self.db, order, tea)
        app.add_to_order(self.db, order, tea)
        self.assertEqual(app.order_total(self.db, order), 5.0)

    def test_options(self):
        till = app.add_till(self.db, "Front")
        self.assertTrue(app.get_option(self.db, till, "print_receipt"))
        app.set_option(self.db, till, "cash_drawer", True)
        self.assertTrue(app.get_option(self.db, till, "cash_drawer"))


if __name__ == "__main__":
    unittest.main()
