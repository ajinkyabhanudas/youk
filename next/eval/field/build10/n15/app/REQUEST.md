When a new organization is created, its first users should find it ready to talk in, with somewhere to start the different kinds of conversation a team has, such as design, engineering and social plans, so nobody faces an empty workspace.

No new function: `create_organization(db, name, owner_name)` does the set-up and still returns the organization id. There is a channel called `general`, and every channel that is set up has a welcome topic in it. `list_channels(db, org_id)` and `topics(db, channel_id)` show the result.
