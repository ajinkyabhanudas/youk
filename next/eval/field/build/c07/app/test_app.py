import unittest

import app


class Tests(unittest.TestCase):
    def setUp(self):
        self.db = app.connect()
        app.add_cost_centre(self.db, "Sales", "Ana")

    def test_salary_is_booked(self):
        entry = app.book_salary(self.db, "2024-04-30", 320000, "Sales")
        self.assertEqual(app.get_entry(self.db, entry)["status"], "submitted")
        self.assertEqual(app.cost_centre_spend(self.db, "Sales"), 320000)

    def test_entry_is_submitted_once(self):
        entry = app.book_salary(self.db, "2024-04-30", 320000, "Sales")
        with self.assertRaises(ValueError):
            app.submit_entry(self.db, entry)


if __name__ == "__main__":
    unittest.main()
