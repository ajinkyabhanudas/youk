# Show how much of an advance has been used

We pay employees advances before trips and they later file expense claims linked to the advance. I want to
track how much of each employee advance has been used up by the expense claims linked to it.

Add to `app.py`:

`advance_usage(db, advance_id)` returns a dict with
- `amount`: the advance, in cents
- `claimed`: how much of it has been used up by claims, in cents
- `remaining`: `amount` minus `claimed`
