Editing what's inside a container on the canvas is fiddly. For container blocks that support it (`"list_view"`), give the settings sidebar a list tab with an outline of the blocks inside, so people can select, reorder and add inner blocks there.

Have `settings_tabs(db, block_id)` include `"list"`, and add `list_outline(db, block_id)`, which returns the direct inner blocks in order as dicts with `id`, `type` and `label`.
