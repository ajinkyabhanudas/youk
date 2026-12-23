Our payment provider integration posts a chat message for some payout events. Cover the remaining ones too, so that each stage of a payout, from created and updated to paid, failed or cancelled, gets its message in the channel.

The function is `handle_event(db, event)`, as now: it returns the id of the message posted in `messages`, or None. The provider's event types are `payout.created`, `payout.updated`, `payout.paid`, `payout.failed` and `payout.canceled`.
