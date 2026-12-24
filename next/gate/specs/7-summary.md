# One summary of a project
`GET /api/v3/summary/`
R1: It answers 200 with {"total": n, "new": n, "up": n, "grace": n, "down": n, "paused": n}, counted by the status the API reports now, so a check whose grace time has run out counts as down even if its stored status is "up".
R2: It adds "worst": "down" if any check is down, else "grace" if any is in grace, else "up" if any is up, else null. New and paused checks do not affect it.
R3: `?tag=a&tag=b` counts only checks that have all the given tags, whole tags only.
R4: It adds "oldest_down": the time the longest running present outage began (UTC, whole seconds, in the same format as other times in the API), or null if nothing is down. The time comes from the check's latest flip to "down"; a check that is down without such a flip is ignored here.
R5: A read-only key works. A project sees only its own checks.
