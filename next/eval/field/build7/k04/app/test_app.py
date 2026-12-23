import sqlite3
import unittest

import app


class AppTest(unittest.TestCase):
    def setUp(self):
        self.db = sqlite3.connect(":memory:")
        app.init(self.db)
        self.ana, self.ben = app.add_person(self.db, "Ana"), app.add_person(self.db, "Ben")

    def test_followers_get_posts(self):
        order = app.add_record(self.db, "order", "SO-1")
        app.follow(self.db, order, self.ben)
        app.post_on_record(self.db, order, self.ana, "Shipped")
        self.assertEqual(app.inbox(self.db, self.ben), ["Shipped"])

    def test_channel_unread(self):
        channel = app.add_channel(self.db, "sales", [self.ana, self.ben])
        app.post_in_channel(self.db, channel, self.ana, "Morning")
        self.assertEqual(app.unread_count(self.db, channel, self.ben), 1)
        app.mark_channel_read(self.db, channel, self.ben)
        self.assertEqual(app.unread_count(self.db, channel, self.ben), 0)


if __name__ == "__main__":
    unittest.main()
