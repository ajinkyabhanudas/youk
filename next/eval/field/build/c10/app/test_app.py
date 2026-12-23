import unittest

import app


class Tests(unittest.TestCase):
    def setUp(self):
        self.db = app.connect()
        self.event = app.add_event(self.db, "Book club", "Library")

    def test_weekly_dates(self):
        days = app.add_repeating_dates(self.db, self.event, "2024-02-20", "19:00", "week", 3)
        self.assertEqual(days, ["2024-02-20", "2024-02-27", "2024-03-05"])
        self.assertEqual([d["day"] for d in app.list_dates(self.db, self.event)], days)

    def test_register(self):
        day = app.add_date(self.db, self.event, "2024-02-20", "19:00")
        self.assertTrue(app.register(self.db, day, "ana@example.com"))


if __name__ == "__main__":
    unittest.main()
