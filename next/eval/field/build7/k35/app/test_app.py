import unittest

import app


class AppTest(unittest.TestCase):
    def setUp(self):
        self.db = app.connect()

    def test_signup(self):
        gold = app.add_tier(self.db, "Gold", 9)
        app.signup(self.db, "Ann@x.test", gold)
        self.assertEqual([(m["email"], m["tier"]) for m in app.list_members(self.db)], [("ann@x.test", "Gold")])
        self.assertEqual(self.db.execute("SELECT COUNT(*) FROM outbox").fetchone()[0], 1)

    def test_popup_lists_tiers_by_price(self):
        app.add_tier(self.db, "Gold", 9)
        app.add_tier(self.db, "Silver", 5)
        self.assertEqual([t["name"] for t in app.signup_popup(self.db)["tiers"]], ["Free", "Silver", "Gold"])


if __name__ == "__main__":
    unittest.main()
