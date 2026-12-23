import unittest

import app


class AppTest(unittest.TestCase):
    def setUp(self):
        self.db = app.connect()

    def test_install_brings_what_an_app_needs(self):
        self.assertIn("contacts", app.install(self.db, "hr_leave"))
        self.assertLessEqual({"hr", "hr_leave", "chat", "contacts"}, app.installed(self.db))
        with self.assertRaises(ValueError):
            app.uninstall(self.db, "contacts")

    def test_bot_greets_new_users(self):
        app.install(self.db, "chat_bot")
        ann = app.add_user(self.db, "Ann", "ann@x.test")
        self.assertEqual(app.chat_messages(self.db, ann), [{"sender": "bot", "text": "Hi Ann!"}])


if __name__ == "__main__":
    unittest.main()
