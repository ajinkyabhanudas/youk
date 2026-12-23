When a mailing is set to go to mailing lists, the mailing list field is mandatory: check that at least one list is chosen when the mailing is saved, and report the missing field otherwise.

Do this in the existing `save_mailing(db, subject, body, target="lists", list_ids=(), is_template=False)`. It keeps returning `{"id": ..., "errors": {field: message}}`; the missing field is reported under the key `list_ids`.
