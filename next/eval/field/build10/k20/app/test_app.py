import sqlite3
import unittest

import app


class AppTest(unittest.TestCase):
    def setUp(self):
        self.db = sqlite3.connect(":memory:")
        app.init(self.db)
        self.site = app.add_project(self.db, "Site")
        self.ana = app.add_person(self.db, "Ana")

    def test_figures(self):
        task = app.add_task(self.db, self.site, "Logo", self.ana, 3)
        app.add_task(self.db, self.site, "Copy", None, 2)
        app.close_task(self.db, task)
        self.assertEqual(app.task_figures(self.db), {"tasks": 2, "done": 1, "hours": 5})

    def test_my_tasks_by_due_date(self):
        app.add_task(self.db, self.site, "Later", self.ana, due="2025-02-01")
        app.add_task(self.db, self.site, "Sooner", self.ana, due="2025-01-01")
        self.assertEqual(app.my_tasks(self.db, self.ana), ["Sooner", "Later"])


if __name__ == "__main__":
    unittest.main()
