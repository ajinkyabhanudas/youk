# Views with the default columns

When someone saves a table view whose chosen columns are the same as the system's default columns, store no column list and have that view follow the default columns.

`save_view` and `view_columns` keep their names, arguments and return values. Leave the view's `columns` empty (NULL) in that case. Add `follows_defaults(db, view_id)`, which returns `True` if the saved view follows the default columns and `False` if it has its own list.
