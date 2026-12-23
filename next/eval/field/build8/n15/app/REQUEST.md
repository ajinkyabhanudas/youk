When a new organization is created, set it up with five starter channels, such as general, design, engineering and social, each with a welcome topic in it, so the first users find a place for different kinds of conversation.

No new function: `create_organization(db, name, owner_name)` does the set-up and still returns the organization id. `list_channels(db, org_id)` and `topics(db, channel_id)` show the result.
