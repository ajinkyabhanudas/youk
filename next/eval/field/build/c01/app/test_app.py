import unittest

import app


class Tests(unittest.TestCase):
    def setUp(self):
        self.db = app.connect()
        self.ana = app.add_employee(self.db, "Ana", "Sales")

    def test_claim_can_be_submitted_and_approved(self):
        claim = app.create_claim(self.db, self.ana, "Taxi", 1800)
        app.submit_claim(self.db, claim)
        app.review_claim(self.db, claim, True)
        self.assertEqual(app.get_claim(self.db, claim)["approval"], "approved")

    def test_advance_of_someone_else_is_refused(self):
        ben = app.add_employee(self.db, "Ben", "Sales")
        advance = app.pay_advance(self.db, ben, "Trade fair", 50000, "2024-03-01")
        with self.assertRaises(ValueError):
            app.create_claim(self.db, self.ana, "Hotel", 12000, advance)


if __name__ == "__main__":
    unittest.main()
