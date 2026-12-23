import unittest
from datetime import date
from app import Tallybird


class TallybirdTests(unittest.TestCase):
    def setUp(self):
        self.t = Tallybird()
        self.a = self.t.sign_up("sam@example.com", "Sam")
        self.t.add_client(self.a, "Acme")

    def test_overdue(self):
        inv = self.t.create_invoice(self.a, "Acme", 100, date(2026, 1, 1))
        self.assertEqual(self.t.overdue(self.a, date(2026, 2, 1)), [inv])

    def test_unknown_client(self):
        with self.assertRaises(KeyError):
            self.t.create_invoice(self.a, "Nobody", 10, date(2026, 1, 1))

    def test_import_needs_bank(self):
        with self.assertRaises(RuntimeError):
            self.t.import_bank(self.a, [])

    def test_import_skips_duplicates(self):
        self.t.connect_bank(self.a, "Monzo")
        rows = [(date(2026, 1, 2), "Trainline", 20.0)]
        self.assertEqual(self.t.import_bank(self.a, rows), 1)
        self.assertEqual(self.t.import_bank(self.a, rows), 0)

    def test_profit(self):
        inv = self.t.create_invoice(self.a, "Acme", 100, date(2026, 1, 1))
        self.t.mark_paid(inv)
        self.t.add_expense(self.a, "Adobe", 30, date(2026, 1, 3))
        self.assertEqual(self.t.profit(self.a), 70)


if __name__ == "__main__":
    unittest.main()
