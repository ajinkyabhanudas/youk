import unittest

import app


class Tests(unittest.TestCase):
    def setUp(self):
        self.db = app.connect()
        self.acme = app.add_customer(self.db, "Acme")
        app.add_plan(self.db, "basic", 100)

    def test_billing_covers_each_new_day(self):
        sub = app.subscribe(self.db, self.acme, "acme-1", "basic", "2024-01-01")
        app.bill_subscription(self.db, sub, "2024-01-11")
        app.bill_subscription(self.db, sub, "2024-01-16")
        self.assertEqual([i["amount"] for i in app.list_invoices(self.db, self.acme)], [1000, 500])

    def test_external_id_in_use_is_refused(self):
        app.subscribe(self.db, self.acme, "acme-1", "basic", "2024-01-01")
        with self.assertRaises(ValueError):
            app.subscribe(self.db, self.acme, "acme-1", "basic", "2024-01-05")


if __name__ == "__main__":
    unittest.main()
