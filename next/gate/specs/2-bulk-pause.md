# Pause many checks at once
`POST /api/v3/checks/pause/` with the JSON body {"tags": "prod db"} (space separated).
R1: It pauses every check of the project that has all the given tags, whole tags only ("prod" does not match "production"), and answers 200 with {"paused": <number paused by this call>}.
R2: Checks that are already paused are left alone: not counted, and no new flip is recorded for them.
R3: Each check it pauses ends up as the single pause call leaves it: status "paused", last_start and alert_after cleared, and one flip from the old status to "paused" that is already marked as processed.
R4: If "tags" is missing, not a string, or blank, it answers 400 and pauses nothing.
R5: A read-only key gets 401 and pauses nothing. Checks of other projects are never touched.
