import sqlite3
import unittest

import app


class AppTest(unittest.TestCase):
    def setUp(self):
        self.db = sqlite3.connect(":memory:")
        app.init(self.db)
        self.room = app.create_room(self.db, "Design", "ana")

    def test_topic_command(self):
        app.type_in_room(self.db, self.room, "ana", "/topic Logo review")
        self.assertEqual(app.room_settings(self.db, self.room)["topic"], "Logo review")

    def test_settings_are_for_admins(self):
        app.join_room(self.db, self.room, "ben")
        with self.assertRaises(PermissionError):
            app.save_room_settings(self.db, self.room, "ben", name="Mine")
        app.save_room_settings(self.db, self.room, "ana", encrypted=True)
        self.assertTrue(app.room_settings(self.db, self.room)["encrypted"])


if __name__ == "__main__":
    unittest.main()
