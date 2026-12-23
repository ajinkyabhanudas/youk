I run the site and I want one place to see what's running on it. The admin plugins page should list every plugin on the site, including the ones that ship with the product such as chat and checklists, with the version and settings for each.

Add `admin_plugins(db)`, which returns a list of dicts, sorted by name, with `name`, `version`, `enabled` and `settings` (a dict of setting name to value).
