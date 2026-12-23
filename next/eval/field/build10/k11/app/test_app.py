import unittest

import app


class AppTest(unittest.TestCase):
    def setUp(self):
        self.db = app.connect()

    def test_others_receive_the_picture(self):
        ann, bob = app.create_account(self.db, "Ann"), app.create_account(self.db, "Bob")
        call = app.start_call(self.db, "Design", ann)
        app.join_call(self.db, call, bob)
        self.assertEqual(app.outgoing_video(self.db, call, ann, ["ab", "cd"]), {bob: ["ab", "cd"]})

    def test_no_preview_when_camera_is_off(self):
        ann = app.create_account(self.db, "Ann")
        app.set_camera_on(self.db, ann, False)
        self.assertIsNone(app.local_preview(self.db, ann, ["ab"]))


if __name__ == "__main__":
    unittest.main()
