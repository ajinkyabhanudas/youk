# Reset password

Add a "Reset password" option to the login, which emails the user a reset link. Make it a setting that the
administrator enables in the general settings; it starts disabled on a new installation.

The setting is called `password_reset` (`"1"` on, `"0"` off). `login_page` shows "Reset password" when it is on.

Please add:

- `request_password_reset(db, email)`: emails the link `https://app.example.com/reset?token=TOKEN` to the user.
  Returns `True` if an email was sent, otherwise `False`.
- `reset_password(db, token, new_password)`: sets the new password. Returns `True`, or `False` if the token is not valid.
