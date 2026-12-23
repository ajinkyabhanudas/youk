On the admin dashboard I want a list of the server's main features (the ones in `FEATURES`) with a status icon beside each, so an admin can see at a glance what is switched on and what isn't. A feature is on when the setting with its key is "1".

Add `feature_status(db)`, returning one dict per feature with `name` (the label), `enabled` (True/False), `icon` (a key of `ICONS`) and `color` (a CSS colour name).
