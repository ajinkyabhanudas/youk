When a user connects their external calendar for the first time, copy all their existing events there too, with the attendees, so both calendars hold the same content from day one.

This belongs in the existing `connect_calendar(db, user_id, account, now)`. It should now return the number of events it copied (0 when the user connects again later). The copies end up in `external_events` like any other event we send.
