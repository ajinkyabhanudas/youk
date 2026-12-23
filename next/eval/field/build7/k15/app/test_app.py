import unittest

import app


class AppTest(unittest.TestCase):
    def setUp(self):
        self.db = app.connect()
        self.shelf = app.add_location(self.db, "Shelf A")
        self.dock = app.add_location(self.db, "Dock")
        self.lot = app.add_lot(self.db, "L001", app.add_product(self.db, "Glue"))

    def test_receive_shows_in_the_list(self):
        app.receive(self.db, self.lot, self.dock, 5)
        self.assertEqual([(l["name"], l["product"], l["quantity"]) for l in app.list_lots(self.db)],
                         [("L001", "Glue", 5)])

    def test_move(self):
        app.receive(self.db, self.lot, self.dock, 5)
        app.move(self.db, self.lot, self.dock, self.shelf, 5)
        self.assertEqual(app.quantity_at(self.db, self.lot, self.shelf), 5)
        self.assertEqual(app.quantity_at(self.db, self.lot, self.dock), 0)


if __name__ == "__main__":
    unittest.main()
