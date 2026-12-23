import unittest

import app


class AppTest(unittest.TestCase):
    def setUp(self):
        self.db = app.connect()

    def test_locations_of_a_company(self):
        c = app.create_company(self.db, "Acme")
        app.create_warehouse(self.db, c, "North")
        names = [r["name"] for r in app.list_locations(self.db, c)]
        for name in ("Suppliers", "Scrap", "North/Stock"):
            self.assertIn(name, names)

    def test_quantity(self):
        c = app.create_company(self.db, "Acme")
        stock = app.stock_location(self.db, app.create_warehouse(self.db, c, "North"))
        supplier = app.list_locations(self.db, c)[0]["id"]
        app.move(self.db, "bolt", 10, supplier, stock)
        self.assertEqual(app.quantity(self.db, "bolt", stock), 10)


if __name__ == "__main__":
    unittest.main()
