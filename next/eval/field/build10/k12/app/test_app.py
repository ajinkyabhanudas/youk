import sqlite3
import unittest

import app


class AppTest(unittest.TestCase):
    def setUp(self):
        self.db = sqlite3.connect(":memory:")
        app.init(self.db)
        self.ana = app.add_user(self.db, "Ana")

    def test_agenda(self):
        app.create_event(self.db, self.ana, "Standup", "2025-03-03T09:00")
        app.create_event(self.db, self.ana, "Lunch", "2025-03-04T12:00")
        self.assertEqual(app.agenda(self.db, self.ana, "2025-03-03"), [("Standup", "2025-03-03T09:00")])

    def test_new_event_reaches_external_calendar(self):
        app.connect_calendar(self.db, self.ana, "ana@ext", "2025-03-01T08:00")
        app.create_event(self.db, self.ana, "Demo", "2025-03-05T10:00", ["bo@example.com"])
        self.assertEqual(self.db.execute("SELECT title, attendees FROM external_events").fetchall(),
                         [("Demo", "bo@example.com")])
        self.assertEqual(self.db.execute("SELECT subject FROM external_mail").fetchall(), [("Invitation: Demo",)])


if __name__ == "__main__":
    unittest.main()
