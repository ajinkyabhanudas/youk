import unittest

import app


class AppTest(unittest.TestCase):
    def setUp(self):
        self.db = app.connect()

    def test_lists(self):
        a = app.add_topic(self.db, "Hello", "support", ["intro"])
        app.add_topic(self.db, "Bug", "support")
        app.like_topic(self.db, a)
        app.read_topic(self.db, "ana", a)
        self.assertEqual(app.open_url(self.db, "ana", "/c/support/l/top"), ["Hello", "Bug"])
        self.assertEqual(app.open_url(self.db, "ana", "/new"), ["Bug"])

    def test_sidebar(self):
        app.add_topic(self.db, "Hello", "support", ["intro"])
        app.add_to_sidebar(self.db, "ana", "tag", "intro")
        link = app.sidebar_links(self.db, "ana")[0]
        self.assertEqual(link["label"], "intro")
        self.assertEqual(app.open_url(self.db, "ana", link["url"]), ["Hello"])


if __name__ == "__main__":
    unittest.main()
