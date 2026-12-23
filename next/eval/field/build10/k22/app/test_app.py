import unittest

import app


class AppTest(unittest.TestCase):
    def setUp(self):
        self.db = app.connect()

    def test_post_makes_pdf(self):
        inv = app.create_invoice(self.db, "Shop", [("Chair", 2, 40.0)])
        self.assertEqual(app.post_invoice(self.db, inv), "INV-0001")
        pdf = self.db.execute("SELECT content FROM pdfs WHERE invoice_id = ?", (inv,)).fetchone()["content"]
        self.assertIn("Total 80.00", pdf)

    def test_history_with_file(self):
        inv = app.create_invoice(self.db, "Shop", [("Chair", 1, 40.0)])
        app.add_message(self.db, inv, "Signed order", [("order.pdf", "...")])
        self.assertEqual(app.history(self.db, inv), [{"body": "Signed order", "files": ["order.pdf"]}])


if __name__ == "__main__":
    unittest.main()
