# Notifications for state changes

Followers of a manufacturing order can subscribe to its state changes. Offer a separate notification type for each
state: confirmed, planned, in progress, to close, done and cancelled.

The new types use the state keys the app already has (`confirmed`, `planned`, `progress`, `to_close`, `done`, `cancel`)
and work with `subscribe` and `unsubscribe`. `set_state` notifies the people subscribed to the state the order enters.

Please add:

- `notification_types(db)`: returns everything offered in the "Follow" menu, in order, as a list of dicts with `key` and
  `label`.
