import datetime as dt
import unittest
from app import Tallybook

D = dt.date(2026, 11, 2)


def book():
    t = Tallybook()
    t.sign_up("jo@example.com", D)
    return t


class TallybookTests(unittest.TestCase):
    def test_setup(self):
        t = book()
        self.assertFalse(t.setup_complete("jo@example.com"))
        t.save_profile("jo@example.com", business_name="Jo", address="1 St", bank_details="x", tax_status="none")
        self.assertTrue(t.setup_complete("jo@example.com"))

    def test_invoice_total(self):
        t = book()
        n = t.create_invoice("jo@example.com", "Acme", [("paint", 2, 12.5)], D)
        self.assertEqual(t.total(n), 25.0)

    def test_trial_ends(self):
        t = book()
        with self.assertRaises(PermissionError):
            t.create_invoice("jo@example.com", "Acme", [("x", 1, 1)], D + dt.timedelta(days=15))

    def test_outstanding(self):
        t = book()
        n = t.create_invoice("jo@example.com", "Acme", [("x", 1, 10)], D)
        t.mark_paid(n, D)
        self.assertEqual(t.outstanding("jo@example.com"), 0)

    def test_conversion(self):
        t = book(); t.subscribe("jo@example.com")
        self.assertEqual(t.conversion_rate(D, D), 1.0)


if __name__ == "__main__":
    unittest.main()
