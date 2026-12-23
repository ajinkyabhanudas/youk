# An email alias for every user

Every user should get their own email alias when the account is created, and messages they send from the system should use that alias as the from address, so people can write to them directly.

`create_user` and `send_message` keep their names and arguments. Add `user_alias(db, user_id)`, which returns the user's full alias address, for example `ana.roy@acme.example`. The from address is the `sender` column of `outbox`.
