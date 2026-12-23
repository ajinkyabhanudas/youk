Help new users get going with a checklist in the sidebar: send a first message, join a channel, install the apps and so on. Tick off items as they are done, and keep the list there until all are complete.

Please add `checklist(db, user_id, now)`. It returns the list as dicts with `item` (the wording) and `done` (`True` or `False`), in this order: "Send a first message", "Join a channel", "Install the desktop app", "Install the mobile app", "Add a profile picture". Once all are complete it returns an empty list. `sidebar(db, user_id, now)` shows the same list under the key `checklist`.
