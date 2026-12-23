On the public events page, give visitors filters by category and by country, plus a sidebar. Turn these on for every new site; the organiser can switch them off in the customise menu.

Extend `events_page(db, site_id, category=None, country=None)`. When a category or country is given, only matching events are listed. The returned page gets two more keys:

- `filters`: `{"category": [choices], "country": [choices]}`, or `{}` when no filters are shown
- `sidebar`: `True` when the sidebar is shown, otherwise `False`

In the customise menu the options are called `filters` and `sidebar`, switched with `customise(db, site_id, option, enabled)` like the others.
