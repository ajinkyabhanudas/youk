import unittest

import app


class AppTest(unittest.TestCase):
    def setUp(self):
        self.db = app.connect()

    def test_label(self):
        c = app.add_contact(self.db, "Ana")
        france = [k["id"] for k in app.list_countries(self.db) if k["name"] == "France"][0]
        a = app.add_address(self.db, c, "1 Rue A", "Lyon", "69001", france)
        self.assertEqual(app.address_label(self.db, a), "Ana\n1 Rue A\n69001 Lyon\nFrance")
        self.assertEqual(app.contacts_in_country(self.db, france), ["Ana"])

    def test_title_is_reused(self):
        a, b = app.add_contact(self.db, "Ana"), app.add_contact(self.db, "Bo")
        self.assertEqual(app.set_title(self.db, a, "Dr"), app.set_title(self.db, b, "Dr"))


if __name__ == "__main__":
    unittest.main()
