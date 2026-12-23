Our finance people should be able to see in the payments channel where each payout stands, from the moment it is created until it is paid, fails or is cancelled, so they don't have to look it up at the payment provider.

The function is `handle_event(db, event)`, as now: it returns the id of the message in `messages`, or None. The provider's event types are `payout.created`, `payout.updated`, `payout.paid`, `payout.failed` and `payout.canceled`. The message about a payout names its id, and says when it has been paid, has failed or was cancelled.
