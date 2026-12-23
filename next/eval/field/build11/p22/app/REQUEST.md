Members should be able to choose their colour palette in preferences. The dropdown should open with the palette the current theme uses already selected, by name, so they see what they're looking at; if the theme's palette isn't one members can pick, show a "Theme default" entry instead.

Add `palette_picker(db, user_id)`, returning `{"options": [labels], "selected": label}`, and `save_palette(db, user_id, label)`, which the preferences page calls with the chosen label when the member presses Save.
