# Invite people to the organization

Let members with permission invite users to the organization and choose or edit their role. Until now our
support team has been putting rows in the invites table by hand.

Add to `app.py`:

- `invite_user(db, user_id, organization_id, email, role)` creates a pending invite and returns its id.
- `change_invite_role(db, user_id, invite_id, role)` changes the role on a pending invite. Returns `None`.

`user_id` is the member doing it; the permission is `members.invite`. `role` is one of the names in
`PERMISSIONS`. Raise `PermissionError` if they aren't allowed and `ValueError` for bad input.
