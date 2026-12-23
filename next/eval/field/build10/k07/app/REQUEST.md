# Getting back in

Users who forget their password should be able to set a new one themselves, from the sign-in page, through a link emailed to them, so they can get back to their work. Our administrators should be able to switch this on and off in the general settings.

The setting is called `password_reset` (`"1"` on, `"0"` off). When it is on, `login_page` shows "Reset password".

Please add:

- `request_password_reset(db, email)`: emails the link `https://app.example.com/reset?token=TOKEN` to the user.
  Returns `True` if an email was sent, otherwise `False`.
- `reset_password(db, token, new_password)`: sets the new password. Returns `True`, or `False` if the token is not valid.
