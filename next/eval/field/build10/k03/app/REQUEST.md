My salespeople hear about leads through the notification emails, and I want them to be able to take a lead over or mark it as won as soon as they've read one, without hunting around, so deals don't sit.

Please add:

- `lead_actions(db, lead_id, user_id)`: the actions that reader can take on the lead, "Assign to me" and "Mark as won", as a list of dicts with `label` and `url`.
- `run_action(db, lead_id, user_id, action)`: what happens on a click. `action` is `"assign_to_me"` or `"mark_won"`. Returns the updated lead as a dict, like `get_lead`.
