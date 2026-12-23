import sqlite3
import unittest

import app


class AppTest(unittest.TestCase):
    def setUp(self):
        self.db = sqlite3.connect(":memory:")
        app.init(self.db)
        self.ana, self.ben = app.add_user(self.db, "ana"), app.add_user(self.db, "ben")
        self.chat = app.open_conversation(self.db, "Lunch", [self.ana, self.ben])

    def test_mentions(self):
        app.post_message(self.db, self.chat, self.ana, "Hi @ben, pizza?")
        self.assertEqual(app.my_mentions(self.db, self.ben), ["Hi @ben, pizza?"])

    def test_help_is_shown_to_the_person_asking(self):
        app.post_message(self.db, self.chat, self.ana, "/help")
        self.assertEqual(len(app.read_conversation(self.db, self.chat, self.ana)), 1)
        self.assertEqual(app.read_conversation(self.db, self.chat, self.ben), [])


if __name__ == "__main__":
    unittest.main()
