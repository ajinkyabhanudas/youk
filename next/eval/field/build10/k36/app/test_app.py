import sqlite3
import unittest

import app


class AppTest(unittest.TestCase):
    def setUp(self):
        self.db = sqlite3.connect(":memory:")
        app.init(self.db)
        self.page = app.add_page(self.db, "Home", "Welcome")

    def test_reloading_option_keeps_the_text(self):
        app.edit_content(self.db, self.page, 1, "Welcome back")
        self.assertTrue(app.set_option(self.db, self.page, 1, "header_layout", "wide"))
        self.assertEqual(app.page_content(self.db, self.page), "Welcome back")

    def test_publish_notifies(self):
        app.publish(self.db, self.page, 1)
        self.assertEqual(app.take_notifications(self.db, 1), ["Your page is now online."])
        self.assertEqual(app.take_notifications(self.db, 1), [])


if __name__ == "__main__":
    unittest.main()
