People should be able to find any channel from one list or search in the "Browse channels" window, whether it's public, private or archived, instead of asking around for where something was discussed.

Add `browse_channels(db, user_id, search="", kind=None)`. It returns the window's rows in display order as dicts with `name`, `type` and `archived` (True/False); `search` matches part of the name, and `kind` can be "public", "private" or "archived" to show just that sort.
