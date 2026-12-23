Keep a template user whose access rights are the defaults for employees. New users get those rights, and when the template changes, for example because an app is installed, apply the change to all existing internal users.

- Add `template_rights(db)`, which returns the sorted list of group names the template user has. It starts out with `employee`.
- Add `change_template(db, add=(), remove=())`, where `add` and `remove` are lists of group names. It returns the template's rights after the change.

`create_user` and `install_app` keep their arguments and return values.
