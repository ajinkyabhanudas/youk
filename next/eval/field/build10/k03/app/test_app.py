import unittest

import app


class AppTest(unittest.TestCase):
    def setUp(self):
        self.db = app.connect()

    def test_note_is_emailed_to_other_followers(self):
        ann = app.add_user(self.db, "Ann", "ann@x.test")
        bob = app.add_user(self.db, "Bob", "bob@x.test")
        lead = app.add_lead(self.db, "New roof", "Hill Ltd")
        app.follow(self.db, lead, ann)
        app.follow(self.db, lead, bob)
        app.add_note(self.db, lead, ann, "They called back")
        mails = self.db.execute("SELECT * FROM outbox").fetchall()
        self.assertEqual([m["recipient"] for m in mails], ["bob@x.test"])
        self.assertIn("They called back", mails[0]["body"])

    def test_stage_and_owner(self):
        ann = app.add_user(self.db, "Ann", "ann@x.test")
        lead = app.add_lead(self.db, "New roof", "Hill Ltd")
        app.assign(self.db, lead, ann)
        app.set_stage(self.db, lead, "qualified")
        self.assertEqual(app.get_lead(self.db, lead)["owner_id"], ann)
        self.assertEqual(app.get_lead(self.db, lead)["stage"], "qualified")


if __name__ == "__main__":
    unittest.main()
