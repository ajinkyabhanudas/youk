When someone connects their external calendar for the first time, I want what they already have here to be there too, with the people on each event, so they can rely on that calendar from day one.

This belongs in the existing `connect_calendar(db, user_id, account, now)`. It should now return the number of events it copied (0 when the user connects again later). The copies end up in `external_events`.
