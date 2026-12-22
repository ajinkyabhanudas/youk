import unittest

import app


class Tests(unittest.TestCase):
    def setUp(self):
        self.db = app.connect()
        self.ana = app.add_user(self.db, "ana@example.com", "Ana")
        self.org = app.create_organization(self.db, "Acme", self.ana)

    def test_accept_invite(self):
        invite = self.db.execute("INSERT INTO invites (organization_id, email, role) VALUES (?, ?, ?)",
                                 (self.org, "ben@example.com", "viewer")).lastrowid
        ben = app.add_user(self.db, "ben@example.com", "Ben")
        app.accept_invite(self.db, invite, ben)
        self.assertEqual(app.role_of(self.db, ben, self.org), "viewer")
        self.assertEqual(app.pending_invites(self.db, self.org), [])

    def test_outsider_cannot_rename(self):
        ben = app.add_user(self.db, "ben@example.com", "Ben")
        with self.assertRaises(PermissionError):
            app.rename_organization(self.db, ben, self.org, "Other")


if __name__ == "__main__":
    unittest.main()
