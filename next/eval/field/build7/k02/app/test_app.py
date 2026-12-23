import unittest

import app


class AppTest(unittest.TestCase):
    def setUp(self):
        self.db = app.connect()

    def test_header(self):
        room = app.create_room(self.db, "Team", ["ana", "bo"], encrypted=True)
        self.assertEqual(app.room_header(self.db, room), {"name": "Team", "members": 2, "padlock": True})

    def test_send_asks_about_new_device_then_sends(self):
        room = app.create_room(self.db, "Team", ["ana", "bo"], encrypted=True)
        app.add_device(self.db, "bo", "Phone")
        self.assertIsNone(app.send_message(self.db, room, "ana", "hi"))
        self.assertTrue(app.send_message(self.db, room, "ana", "hi", anyway=True))
        self.assertTrue(app.send_message(self.db, room, "ana", "again"))


if __name__ == "__main__":
    unittest.main()
