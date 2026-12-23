"""Organizations, their members and what each role may do."""
import sqlite3

SCHEMA = """
CREATE TABLE IF NOT EXISTS organizations (id INTEGER PRIMARY KEY, name TEXT NOT NULL);
CREATE TABLE IF NOT EXISTS users (
    id INTEGER PRIMARY KEY, email TEXT NOT NULL UNIQUE, name TEXT NOT NULL);
CREATE TABLE IF NOT EXISTS memberships (
    user_id INTEGER NOT NULL REFERENCES users(id),
    organization_id INTEGER NOT NULL REFERENCES organizations(id),
    role TEXT NOT NULL, PRIMARY KEY (user_id, organization_id));
CREATE TABLE IF NOT EXISTS invites (
    id INTEGER PRIMARY KEY, organization_id INTEGER NOT NULL REFERENCES organizations(id),
    email TEXT NOT NULL, role TEXT NOT NULL, status TEXT NOT NULL DEFAULT 'pending');
"""

PERMISSIONS = {
    "admin": {"invoices.view", "invoices.edit", "members.invite", "organization.edit"},
    "manager": {"invoices.view", "invoices.edit", "members.invite"},
    "accountant": {"invoices.view", "invoices.edit"},
    "viewer": {"invoices.view"},
}


def connect(path=":memory:"):
    db = sqlite3.connect(path)
    db.row_factory = sqlite3.Row
    db.executescript(SCHEMA)
    return db


def add_user(db, email, name):
    cur = db.execute("INSERT INTO users (email, name) VALUES (?, ?)", (email, name))
    db.commit()
    return cur.lastrowid


def create_organization(db, name, owner_id):
    """Create an organization with its first admin."""
    organization_id = db.execute("INSERT INTO organizations (name) VALUES (?)", (name,)).lastrowid
    db.execute("INSERT INTO memberships VALUES (?, ?, 'admin')", (owner_id, organization_id))
    db.commit()
    return organization_id


def role_of(db, user_id, organization_id):
    row = db.execute("SELECT role FROM memberships WHERE user_id = ? AND organization_id = ?",
                     (user_id, organization_id)).fetchone()
    return row["role"] if row else None


def require(db, user_id, organization_id, permission):
    if permission not in PERMISSIONS.get(role_of(db, user_id, organization_id), ()):
        raise PermissionError("missing permission " + permission)


def rename_organization(db, user_id, organization_id, name):
    require(db, user_id, organization_id, "organization.edit")
    db.execute("UPDATE organizations SET name = ? WHERE id = ?", (name, organization_id))
    db.commit()


def list_members(db, user_id, organization_id):
    require(db, user_id, organization_id, "invoices.view")
    return [dict(r) for r in db.execute(
        "SELECT users.id, email, name, role FROM memberships JOIN users ON users.id = user_id "
        "WHERE organization_id = ? ORDER BY users.id", (organization_id,))]


def pending_invites(db, organization_id):
    return [dict(r) for r in db.execute(
        "SELECT * FROM invites WHERE organization_id = ? AND status = 'pending' ORDER BY id",
        (organization_id,))]


def accept_invite(db, invite_id, user_id):
    """Join the organization with the invite's role."""
    invite = db.execute(
        "SELECT invites.* FROM invites JOIN users ON users.email = invites.email "
        "WHERE invites.id = ? AND users.id = ? AND status = 'pending'", (invite_id, user_id)).fetchone()
    if invite is None:
        raise ValueError("no pending invite for this user")
    db.execute("INSERT INTO memberships VALUES (?, ?, ?)",
               (user_id, invite["organization_id"], invite["role"]))
    db.execute("UPDATE invites SET status = 'accepted' WHERE id = ?", (invite_id,))
    db.commit()


def check_can_grant(db, user_id, organization_id, role):
    require(db, user_id, organization_id, "members.invite")
    if role not in PERMISSIONS:
        raise ValueError("unknown role")
    if role == "admin" and role_of(db, user_id, organization_id) != "admin":
        raise PermissionError("only admins can grant the admin role")


def invite_user(db, user_id, organization_id, email, role):
    check_can_grant(db, user_id, organization_id, role)
    cur = db.execute("INSERT INTO invites (organization_id, email, role) VALUES (?, ?, ?)",
                     (organization_id, email, role))
    db.commit()
    return cur.lastrowid


def change_invite_role(db, user_id, invite_id, role):
    invite = db.execute("SELECT * FROM invites WHERE id = ? AND status = 'pending'", (invite_id,)).fetchone()
    if invite is None:
        raise ValueError("no such pending invite")
    check_can_grant(db, user_id, invite["organization_id"], role)
    db.execute("UPDATE invites SET role = ? WHERE id = ?", (role, invite_id))
    db.commit()
