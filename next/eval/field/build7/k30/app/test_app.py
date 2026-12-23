import unittest

import app


class AppTest(unittest.TestCase):
    def setUp(self):
        self.db = app.connect()

    def test_page(self):
        e = app.create_event(self.db, "Spring Fair", "2021-04-10", "2021-04-12", seats=5)
        app.register(self.db, e, "ana@home.example")
        page = app.open_page(self.db, app.event_address(self.db, e))
        self.assertEqual((page["event_id"], page["seats_left"]), (e, 4))
        self.assertIsNone(app.open_page(self.db, "nothing-here"))

    def test_invitation_links_to_page(self):
        e = app.create_event(self.db, "Spring Fair", "2021-04-10", "2021-04-12")
        app.send_invitation(self.db, e, "ana@home.example")
        link = self.db.execute("SELECT body FROM outbox").fetchone()["body"].split()[-1]
        self.assertEqual(app.open_page(self.db, link[len(app.SITE):])["event_id"], e)


if __name__ == "__main__":
    unittest.main()
