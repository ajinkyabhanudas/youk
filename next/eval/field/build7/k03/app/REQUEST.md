# Action buttons in notification emails

In each notification email about a lead, add action buttons next to the link to the lead: "Assign to me" and
"Mark as won", so the reader can act straight from their inbox.

Please add:

- `lead_actions(db, lead_id, user_id)`: returns the buttons for that reader as a list of dicts with `label` and `url`.
  The emails that `add_note` sends carry each of them as a link with that label.
- `run_action(db, lead_id, user_id, action)`: what happens on a click. `action` is `"assign_to_me"` or `"mark_won"`.
  Returns the updated lead as a dict, like `get_lead`.
