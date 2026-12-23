When a member logs out, end all of their sessions, on every browser and phone where they are signed in, so that logging out means they are fully logged out. Put it behind a site setting that starts enabled.

The function is `log_out(db, token)`: `token` is the session the member logs out from. It returns True, or False if that token is not signed in.
