# Filter the check list by status
`GET /api/v3/checks/` accepts `status`, which may be repeated.
R1: `?status=down` returns only checks whose status, as the API itself reports it in the "status" field, is "down". A check whose grace time has run out but whose stored status is still "up" counts as down.
R2: Repeating it returns checks in any of the given statuses, for example `?status=down&status=grace`.
R3: The values allowed are new, up, grace, down and paused. Anything else gets a 400 with the JSON body {"error": "invalid status"}.
R4: It combines with `tag` and `slug`: a check must match all the filters given.
R5: It works with a read-only key, and the answer still hides what read-only answers hide today.
