# Choose the tiers in the signup popup

Let publishers choose which tiers appear in the signup popup. When they untick the free tier, the popup lists only the
paid tiers to visitors who want to join.

Please add:

- `set_popup_tiers(db, tier_ids)`: the publisher ticks exactly these tiers. Returns the tiers that `signup_popup` now
  lists, in the same form.

Until a publisher chooses, the popup lists every tier as it does today.
