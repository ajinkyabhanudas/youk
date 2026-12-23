import unittest

import app


class AppTest(unittest.TestCase):
    def setUp(self):
        self.db = app.connect()

    def test_topic_author_is_emailed(self):
        ann = app.register(self.db, "Ann", "ann@x.test")
        bob = app.register(self.db, "Bob", "bob@x.test")
        app.reply(self.db, app.create_topic(self.db, ann, "Bees"), bob, "I like bees")
        last = self.db.execute("SELECT * FROM outbox ORDER BY id DESC").fetchone()
        self.assertEqual((last["recipient"], last["body"]), ("ann@x.test", "I like bees"))

    def test_page_title(self):
        app.set_setting(self.db, "title", "Bee Club")
        topic = app.create_topic(self.db, app.register(self.db, "Ann", "ann@x.test"), "Hives")
        self.assertEqual(app.page_title(self.db, topic), "Hives - Bee Club")


if __name__ == "__main__":
    unittest.main()
