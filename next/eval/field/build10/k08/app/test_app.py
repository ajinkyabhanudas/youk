import sqlite3
import unittest

import app


class AppTest(unittest.TestCase):
    def setUp(self):
        self.db = sqlite3.connect(":memory:")
        app.init(self.db)

    def test_home_screen_counts(self):
        ana = app.add_staff(self.db, "Ana", "editor", "2025-01-01T09:00:00")
        app.write_post(self.db, ana, "Hello")
        app.add_member(self.db, "r@example.com", paid=True)
        home = app.visit_admin(self.db, ana, "2025-01-02T09:00:00")
        self.assertEqual((home["drafts"], home["members"], home["paid_members"]), (1, 1, 1))

    def test_changelog_newest_first(self):
        app.add_changelog_entry(self.db, "Dark mode", "2025-01-01T09:00:00")
        app.add_changelog_entry(self.db, "Polls", "2025-02-01T09:00:00")
        self.assertEqual([e["title"] for e in app.changelog(self.db)], ["Polls", "Dark mode"])


if __name__ == "__main__":
    unittest.main()
