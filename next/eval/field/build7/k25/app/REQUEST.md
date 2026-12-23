Support single sign-on through external identity providers. A login from a provider is matched to the account created with it; if the login name already belongs to another account, refuse the sign-in.

Add `sso_login(db, provider, subject, login, name)`. `provider` is the provider's name, `subject` the provider's own fixed id for the person, `login` and `name` what the provider sends for them. The first sign-in creates the account. It returns a session token like `password_login` does, or `None` when the sign-in is refused.
