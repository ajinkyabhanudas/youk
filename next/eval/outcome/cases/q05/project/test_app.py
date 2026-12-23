import datetime as dt
import unittest
from app import Studio

NOW = dt.datetime(2026, 11, 2, 9, 0)
SOON = NOW + dt.timedelta(hours=5)


def studio():
    s = Studio()
    s.add_student("a", "Ari", "+15550100")
    return s


class StudioTests(unittest.TestCase):
    def test_reminder_sent_once(self):
        s = studio(); s.book("a", "Lucia", SOON)
        s.send_reminders(NOW); s.send_reminders(NOW)
        self.assertEqual(len(s.gateway.outbox), 1)

    def test_receipt_recorded(self):
        s = studio(); lid = s.book("a", "Lucia", SOON); s.send_reminders(NOW)
        self.assertTrue(s.record_receipt("m1", NOW))
        self.assertEqual(s.reminders[lid]["delivered_at"], NOW)

    def test_no_double_booking(self):
        s = studio(); s.book("a", "Lucia", SOON)
        with self.assertRaises(ValueError):
            s.book("a", "Lucia", SOON)

    def test_no_show_rate(self):
        s = studio(); lid = s.book("a", "Lucia", SOON); s.mark_attendance(lid, False)
        self.assertEqual(s.no_show_rate(NOW), 1.0)

    def test_phone_needs_country_code(self):
        with self.assertRaises(ValueError):
            studio().add_student("b", "Bo", "5550101")


if __name__ == "__main__":
    unittest.main()
