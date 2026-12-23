# Choose the tiers in the signup popup

Publishers should be able to choose which tiers the signup popup offers, so that a visitor who wants to join sees the plans the publisher wants to sell. A publisher running a paid publication would offer only the paid tiers there.

Please add:

- `set_popup_tiers(db, tier_ids)`: the publisher ticks exactly these tiers. Returns the tiers that `signup_popup` now
  lists, in the same form and price order.

Before a publisher has chosen, `signup_popup` lists the tiers as it does today.
