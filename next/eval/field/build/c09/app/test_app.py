import unittest

import app


class Tests(unittest.TestCase):
    def setUp(self):
        self.db = app.connect()
        self.acme = app.add_customer(self.db, "Acme", "America/New_York")
        self.invoice = app.create_invoice(self.db, self.acme, "INV-1")

    def test_total_of_all_fees(self):
        sub = app.add_subscription(self.db, self.acme, "Team")
        app.bill_period(self.db, self.invoice, sub, "2024-01-01T05:00:00+00:00", "2024-02-01T04:59:59+00:00",
                        [("Team plan", 9900), ("API calls", 1250)])
        app.bill_add_on(self.db, self.invoice, "Training", 50000,
                        "2024-01-08T05:00:00+00:00", "2024-01-13T04:59:59+00:00")
        self.assertEqual(app.invoice_total(self.db, self.invoice), 61150)

    def test_empty_invoice_is_not_finalized(self):
        with self.assertRaises(ValueError):
            app.finalize_invoice(self.db, self.invoice)


if __name__ == "__main__":
    unittest.main()
