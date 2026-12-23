import unittest

import app


class AppTest(unittest.TestCase):
    def setUp(self):
        self.db = app.connect()

    def test_login(self):
        app.create_user(self.db, "ann@x.test", "secret")
        self.assertIsNone(app.login(self.db, "ann@x.test", "wrong"))
        self.assertTrue(app.login(self.db, "Ann@x.test", "secret"))

    def test_login_page_follows_settings(self):
        self.assertIn("Remember me", app.login_page(self.db))
        app.set_setting(self.db, "remember_me", "0")
        self.assertNotIn("Remember me", app.login_page(self.db))


if __name__ == "__main__":
    unittest.main()
