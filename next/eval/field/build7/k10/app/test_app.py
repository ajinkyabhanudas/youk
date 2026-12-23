import unittest

import app


class AppTest(unittest.TestCase):
    def setUp(self):
        self.db = app.connect()

    def test_message_goes_out(self):
        ana = app.create_user(self.db, "Ana Roy", "ana@home.example")
        app.send_message(self.db, ana, "client@shop.example", "Hello")
        row = self.db.execute("SELECT * FROM outbox").fetchone()
        self.assertEqual(row["recipient"], "client@shop.example")
        self.assertIn("Ana Roy", row["body"])

    def test_channel_gets_mail(self):
        app.set_setting(self.db, "incoming_server", "imap.acme.example")
        app.create_channel(self.db, "Sales")
        self.assertEqual(app.receive_mail(self.db, "c@x.example", "sales@acme.example", "Hi"), "delivered")
        self.assertEqual(app.receive_mail(self.db, "c@x.example", "nobody@acme.example", "Hi"), "bounced")


if __name__ == "__main__":
    unittest.main()
