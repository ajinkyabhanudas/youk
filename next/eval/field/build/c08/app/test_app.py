import unittest

import app


class Tests(unittest.TestCase):
    def setUp(self):
        self.db = app.connect()
        self.event = app.add_event(self.db, "Pottery class", waiting_list_enabled=True)
        self.date = app.add_date(self.db, self.event, "2024-06-01")
        self.seat = app.add_product(self.db, self.date, "Seat", 4500, 1)

    def test_last_seat(self):
        app.buy_ticket(self.db, self.seat, "ana@example.com")
        with self.assertRaises(ValueError):
            app.buy_ticket(self.db, self.seat, "ben@example.com")

    def test_join_waiting_list_when_sold_out(self):
        app.buy_ticket(self.db, self.seat, "ana@example.com")
        app.join_waiting_list(self.db, self.seat, "ben@example.com")
        self.assertEqual(self.db.execute("SELECT COUNT(*) FROM waiting_list").fetchone()[0], 1)


if __name__ == "__main__":
    unittest.main()
