import sqlite3
import unittest

import app

NOW = "2025-03-01T09:00:00"


class AppTest(unittest.TestCase):
    def setUp(self):
        self.db = sqlite3.connect(":memory:")
        app.init(self.db)
        self.ana = app.add_user(self.db, "Ana", NOW)
        self.general = app.add_channel(self.db, "general")

    def test_sidebar_lists_channels_and_topics(self):
        app.join_channel(self.db, self.ana, self.general)
        app.send_message(self.db, self.ana, self.general, "lunch", "Pizza?", NOW)
        self.assertEqual(app.sidebar(self.db, self.ana, NOW)["channels"], [{"name": "general", "topics": ["lunch"]}])

    def test_topic_messages(self):
        app.send_message(self.db, self.ana, self.general, "lunch", "Pizza?", NOW)
        app.send_message(self.db, self.ana, self.general, "travel", "Train?", NOW)
        self.assertEqual(app.topic_messages(self.db, self.general, "lunch"), [("Ana", "Pizza?")])


if __name__ == "__main__":
    unittest.main()
