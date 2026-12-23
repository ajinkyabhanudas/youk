import unittest

import app


class AppTest(unittest.TestCase):
    def setUp(self):
        self.db = app.connect()

    def test_saved_view(self):
        app.add_work_package(self.db, "Site", "Fix menu", assignee="ana")
        v = app.save_view(self.db, "ana", "Mine", ["subject", "assignee"])
        self.assertEqual(app.show_table(self.db, v), [["subject", "assignee"], ["Fix menu", "ana"]])
        self.assertEqual(app.list_views(self.db, "ana"), ["Mine"])

    def test_new_table_uses_defaults(self):
        app.set_default_columns(self.db, ["id", "status"])
        self.assertEqual(app.view_columns(self.db), ["id", "status"])


if __name__ == "__main__":
    unittest.main()
