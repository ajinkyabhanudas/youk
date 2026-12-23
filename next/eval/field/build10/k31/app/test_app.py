import unittest

import app


class AppTest(unittest.TestCase):
    def setUp(self):
        self.db = app.connect()

    def test_followers_get_comments(self):
        order = app.create_order(self.db, "Table", 4)
        app.follow(self.db, order, "ann")
        app.comment(self.db, order, "bob", "Wood is in")
        self.assertEqual(app.inbox(self.db, "ann"), ["bob: Wood is in"])

    def test_quantity_only_when_subscribed(self):
        order = app.create_order(self.db, "Table", 4)
        app.follow(self.db, order, "ann")
        app.follow(self.db, order, "bob")
        app.subscribe(self.db, order, "ann", "quantity")
        app.set_quantity(self.db, order, 6)
        self.assertEqual(app.inbox(self.db, "ann"), ["Quantity is now 6"])
        self.assertEqual(app.inbox(self.db, "bob"), [])


if __name__ == "__main__":
    unittest.main()
