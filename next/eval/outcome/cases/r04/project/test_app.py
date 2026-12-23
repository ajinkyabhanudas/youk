import unittest
from app import Fernway


class FernwayTests(unittest.TestCase):
    def setUp(self):
        self.f = Fernway()
        self.f.add_course("food", "Food Hygiene", "certificate")
        self.f.add_lesson("l1", "food", "Hands", 600)
        self.f.add_lesson("l2", "food", "Storage", 900)
        self.f.enrol("kim", "food")

    def test_must_be_enrolled(self):
        with self.assertRaises(PermissionError):
            self.f.watch("lee", "l1", 10)

    def test_completion_threshold(self):
        self.f.watch("kim", "l1", 575)
        self.assertTrue(self.f.completed("kim", "l1"))

    def test_next_lesson(self):
        self.f.watch("kim", "l1", 600)
        self.assertEqual(self.f.next_lesson("kim", "food"), "l2")

    def test_certificate(self):
        self.f.watch("kim", "l1", 600)
        self.assertFalse(self.f.certificate_due("kim", "food"))
        self.f.watch("kim", "l2", 900)
        self.assertTrue(self.f.certificate_due("kim", "food"))

    def test_unknown_track(self):
        with self.assertRaises(ValueError):
            self.f.add_course("x", "X", "other")


if __name__ == "__main__":
    unittest.main()
