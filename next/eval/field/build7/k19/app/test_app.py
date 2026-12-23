import unittest

import app


class AppTest(unittest.TestCase):
    def setUp(self):
        self.db = app.connect()

    def test_invoice_is_posted(self):
        ann = app.add_customer(self.db, "Ann")
        app.create_invoice(self.db, ann, 80)
        self.assertEqual([(e["account"], e["debit"]) for e in app.customer_ledger(self.db, ann)],
                         [(app.RECEIVABLE, 80)])

    def test_invoice_is_paid_in_full(self):
        invoice = app.create_invoice(self.db, app.add_customer(self.db, "Ann"), 80)
        card = app.add_payment_method(self.db, "Card", "101500 Card clearing")
        app.register_payment(self.db, invoice, card, 30)
        state = "SELECT state FROM invoices"
        self.assertEqual(self.db.execute(state).fetchone()["state"], "open")
        app.register_payment(self.db, invoice, card, 50)
        self.assertEqual(self.db.execute(state).fetchone()["state"], "paid")


if __name__ == "__main__":
    unittest.main()
