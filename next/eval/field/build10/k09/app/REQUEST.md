# Missing mailing list

A mailing meant for mailing lists goes to nobody if no list is picked, so when someone saves one without a list, they should be told that the list is missing.

Do this in the existing `save_mailing(db, subject, body, target="lists", list_ids=(), is_template=False)`. It keeps returning `{"id": ..., "errors": {field: message}}`; the missing list is reported under the key `list_ids`.
