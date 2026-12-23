import sqlite3
import unittest

import app

NOW = "2025-03-01T09:00:00"


class AppTest(unittest.TestCase):
    def setUp(self):
        self.db = sqlite3.connect(":memory:")
        app.init(self.db)
        self.ana, self.ben = app.add_member(self.db, "ana", NOW), app.add_member(self.db, "ben", NOW)
        self.topic = app.add_topic(self.db, self.ana, "Best bread")

    def test_reply_notifies_author(self):
        app.reply(self.db, self.topic, self.ben, "Rye", NOW)
        self.assertEqual([n["text"] for n in app.notifications(self.db, self.ana)], ["ben replied to Best bread"])
        app.mark_read(self.db, self.ana)
        self.assertEqual(app.notifications(self.db, self.ana), [])

    def test_share_link(self):
        self.assertTrue(app.share_options(self.db, self.topic)["link"].endswith("/t/%d" % self.topic))


if __name__ == "__main__":
    unittest.main()
