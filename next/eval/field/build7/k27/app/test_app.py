import unittest

import app


class AppTest(unittest.TestCase):
    def setUp(self):
        self.db = app.connect()

    def test_message_with_a_file(self):
        order = app.add_record(self.db, "Order 7")
        message = app.post_message(self.db, order, "Ann", "Signed <copy>")
        file_id = app.attach_file(self.db, message, "order.pdf", b"pdf")
        shown = app.conversation(self.db, order)[0]
        self.assertEqual(shown["body"], "<p>Signed &lt;copy&gt;</p>")
        self.assertEqual([a["filename"] for a in shown["attachments"]], ["order.pdf"])
        self.assertEqual(app.download(self.db, file_id), b"pdf")

    def test_files_tab(self):
        order = app.add_record(self.db, "Order 7")
        for name in ("a.pdf", "b.pdf"):
            app.attach_file(self.db, app.post_message(self.db, order, "Ann", "Here"), name, b"x")
        self.assertEqual([f["filename"] for f in app.record_files(self.db, order)], ["a.pdf", "b.pdf"])


if __name__ == "__main__":
    unittest.main()
