# Change password from account settings

Let signed-in users change their password from their account settings page. It should work the same way as
the profile page does today.

Add to `app.py`:

- `password_form_fields()` returns the list of input names shown on the change password page. The input
  for the new password is called `new_password`; name any others as you see fit.
- `change_password(db, token, form)` saves the submitted page. `token` is the user's session token and
  `form` maps input names to text. Returns `None`; raise `ValueError` if the form can't be accepted.

After it succeeds the user signs in with the new password.
