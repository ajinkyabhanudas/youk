import sqlite3
import unittest

import app

ANA = {"login": "ana", "name": "Ana", "mail": "ana@example.com"}


class AppTest(unittest.TestCase):
    def setUp(self):
        self.db = sqlite3.connect(":memory:")
        app.init(self.db)

    def test_sync_creates_and_updates(self):
        app.sync_directory(self.db, [ANA])
        app.sync_directory(self.db, [dict(ANA, name="Ana Diaz")])
        self.assertEqual(app.get_user(self.db, "ana")["name"], "Ana Diaz")
        self.assertTrue(app.can_sign_in(self.db, "ana"))

    def test_inactive_members_are_not_listed(self):
        ben = app.add_user(self.db, "ben", "Ben", "ben@example.com")
        app.add_to_project(self.db, ben, "Site")
        self.assertEqual(app.project_members(self.db, "Site"), ["Ben"])
        app.set_status(self.db, ben, "inactive", "admin")
        self.assertEqual(app.project_members(self.db, "Site"), [])


if __name__ == "__main__":
    unittest.main()
