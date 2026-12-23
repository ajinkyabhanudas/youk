import unittest

import app


class AppTest(unittest.TestCase):
    def setUp(self):
        self.db = app.connect()

    def test_deliver_by_email(self):
        c = app.add_customer(self.db, "Shop", email="pay@shop.example")
        inv = app.create_invoice(self.db, c, 120)
        app.deliver(self.db, inv, "email")
        self.assertEqual(app.deliveries(self.db, inv)[0]["recipient"], "pay@shop.example")
        with self.assertRaises(ValueError):
            app.deliver(self.db, inv, "post")

    def test_paid(self):
        inv = app.create_invoice(self.db, app.add_customer(self.db, "Shop"), 50)
        app.record_payment(self.db, inv, 50)
        self.assertEqual(app.get_invoice(self.db, inv)["status"], "paid")


if __name__ == "__main__":
    unittest.main()
