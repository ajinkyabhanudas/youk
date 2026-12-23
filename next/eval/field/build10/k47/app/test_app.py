import unittest

import app


class AppTest(unittest.TestCase):
    def setUp(self):
        self.db = app.connect()
        self.ann = app.add_user(self.db, "Ann", "ann@x.test")
        self.bob = app.add_user(self.db, "Bob", "bob@x.test")
        self.first = app.start_topic(self.db, self.ann, "Bees", "Which hive should I buy?")

    def test_reply_is_emailed(self):
        app.reply(self.db, self.first, self.bob, "A wooden one")
        mail = self.db.execute("SELECT * FROM outbox").fetchone()
        self.assertEqual((mail["recipient"], mail["subject"]), ("ann@x.test", "Re: Bees"))
        self.assertIn("A wooden one", mail["body"])

    def test_no_email_when_switched_off(self):
        app.set_wants_email(self.db, self.ann, False)
        app.reply(self.db, self.first, self.bob, "A wooden one")
        self.assertEqual(self.db.execute("SELECT COUNT(*) FROM outbox").fetchone()[0], 0)
        self.assertEqual(len(app.topic_posts(self.db, 1)), 2)


if __name__ == "__main__":
    unittest.main()
