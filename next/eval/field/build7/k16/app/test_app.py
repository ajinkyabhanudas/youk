import sqlite3
import unittest

import app


class AppTest(unittest.TestCase):
    def setUp(self):
        self.db = sqlite3.connect(":memory:")
        app.init(self.db)
        app.add_field(self.db, "cost")
        app.add_field(self.db, "revenue")
        app.add_field(self.db, "profit", "revenue - cost * (1 + 1)")

    def test_calculated_field(self):
        project = app.add_project(self.db, "Site")
        app.set_value(self.db, project, "cost", 20)
        app.set_value(self.db, project, "revenue", 100)
        self.assertEqual(app.get_value(self.db, project, "profit"), 60)

    def test_field_suggestions(self):
        self.assertEqual(app.suggest_fields(self.db, "cost + pro"), [{"insert": "profit", "label": "profit (calculated)"}])


if __name__ == "__main__":
    unittest.main()
