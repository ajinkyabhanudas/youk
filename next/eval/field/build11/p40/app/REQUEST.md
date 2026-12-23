In the fields where people add recipients or group members, shake the field when what they have entered does not match anyone, so they know to correct it.

Add `field_shakes(db, text, how)`, with `text` and `how` as given to `add_entry` (`"enter"`, `"comma"` or `"paste"`). The page calls it for every entry and it returns True if the field should shake.
