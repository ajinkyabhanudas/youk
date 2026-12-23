# Keeping followers up to date

People who follow a manufacturing order keep asking where it has got to. Let them use the order's "Follow" menu to get
notified when it is confirmed, planned, in progress, to close, done or cancelled.

`subscribe` and `unsubscribe` work with whatever the menu offers, and `set_state` notifies the followers who asked for it.

Please add:

- `notification_types(db)`: returns everything offered in the "Follow" menu, in order, as a list of dicts with `key` and
  `label`.
