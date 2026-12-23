import sqlite3
import unittest

import app


class AppTest(unittest.TestCase):
    def setUp(self):
        self.db = sqlite3.connect(":memory:")
        app.init(self.db)
        customer = app.add_customer(self.db, "Acme", "pay@example.com")
        self.invoice = app.create_invoice(self.db, customer, "INV-1", 120)

    def test_paid_invoices_are_not_open(self):
        self.assertEqual(app.open_invoices(self.db), [("INV-1", 120)])
        app.register_payment(self.db, self.invoice)
        self.assertEqual(app.open_invoices(self.db), [])

    def test_send_with_own_file(self):
        email = app.compose_email(self.db, self.invoice)
        app.add_attachment(self.db, email, "terms.txt")
        sent = app.send_email(self.db, email)
        self.assertEqual(sent["to"], "pay@example.com")
        self.assertIn("INV-1.pdf", sent["attachments"])
        self.assertIn("terms.txt", sent["attachments"])


if __name__ == "__main__":
    unittest.main()
