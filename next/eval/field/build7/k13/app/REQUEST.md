In the "add followers" automation rule, let the administrator pick which notification types the new followers are subscribed to. If the field is left empty, subscribe them to all types.

Extend `create_follow_rule(db, name, model, partner_ids, type_ids)`: `type_ids` is the list of notification type ids picked in the field, `[]` when it is left empty. It returns the rule id, as now. `create_record(db, model, name)` runs the rule and returns the record id, as now.
