import unittest

import app


class Tests(unittest.TestCase):
    def setUp(self):
        self.db = app.connect()
        app.sign_up(self.db, "ana@example.com", "Ana", "blue-kettle-7")
        self.token = app.sign_in(self.db, "ana@example.com", "blue-kettle-7")

    def test_update_profile(self):
        app.update_profile(self.db, self.token, {"name": "Ana M", "phone": "555 0100"})
        self.assertEqual(app.current_user(self.db, self.token)["phone"], "555 0100")

    def test_book_appointment(self):
        app.book(self.db, self.token, "Dr Lee", "2024-05-02T09:00")
        self.assertEqual(len(app.my_appointments(self.db, self.token)), 1)

    def test_signed_out_session_stops_working(self):
        app.sign_out(self.db, self.token)
        with self.assertRaises(PermissionError):
            app.my_appointments(self.db, self.token)


if __name__ == "__main__":
    unittest.main()
