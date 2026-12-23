Add an export button that gives the site owner one JSON file with the contents of the site's database tables: posts, tags, users, members, labels, migrations and the rest.

Add `export_site(db)`. It returns the text of the JSON file: one object with a key per table name, each holding the list of that table's rows as objects (column name to value).
