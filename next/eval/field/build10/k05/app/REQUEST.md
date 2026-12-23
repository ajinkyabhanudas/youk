As the site owner I want to get my site's data out as one JSON file, so I can keep my own copy and take my site with me: my posts and their tags, my authors and my members.

Add `export_site(db)`. It returns the text of the JSON file: one object in which each kind of data sits under its table name (for example `"posts"`), as a list of rows written as objects (column name to value).
