Members can invite people by email. Add an "allow email invites" switch to the site settings page, on by default, so admins can decide whether their community uses it.

Add `set_email_invites(db, allowed)`; while it is off, `invite_by_email` sends nothing and returns False, and `settings_page` shows the switch.
