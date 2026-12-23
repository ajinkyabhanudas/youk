import unittest

import app


class AppTest(unittest.TestCase):
    def setUp(self):
        self.db = app.connect()

    def test_search(self):
        app.add_contact(self.db, "Oak Mill")
        app.add_contact(self.db, "Blue Cafe")
        self.assertEqual([c["name"] for c in app.search_contacts(self.db, "oak")], ["Oak Mill"])

    def test_order(self):
        c = app.add_contact(self.db, "Blue Cafe")
        o = app.create_order(self.db, "quotation", c)
        app.add_line(self.db, o, "Table", 2, 80)
        app.confirm_order(self.db, o)
        self.assertEqual(app.order_total(self.db, o), 160)
        self.assertEqual(app.orders_of(self.db, c)[0]["status"], "confirmed")


if __name__ == "__main__":
    unittest.main()
