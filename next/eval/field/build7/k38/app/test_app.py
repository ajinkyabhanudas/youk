import unittest

import app


class AppTest(unittest.TestCase):
    def setUp(self):
        self.db = app.connect()

    def signed_in(self):
        app.create_account(self.db, "ana", "pw")
        s = app.open_app(self.db)
        app.sign_in(self.db, s, "ana", "pw")
        return s

    def test_sign_in_shows_rooms(self):
        s = self.signed_in()
        app.join_room(self.db, "ana", "Design")
        self.assertEqual(app.current_page(self.db, s)["text"], "Design")

    def test_menu(self):
        s = self.signed_in()
        self.assertEqual(app.click_menu(self.db, s, "Settings")["title"], "Settings")
        app.click_menu(self.db, s, "Sign out")
        self.assertIsNone(app.get_session(self.db, s)["user"])


if __name__ == "__main__":
    unittest.main()
