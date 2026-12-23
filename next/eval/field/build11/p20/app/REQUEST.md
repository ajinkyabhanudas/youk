When someone zooms in on a channel in the sidebar to see its full list of topics, show a "TOPICS" heading at the top of the list so the section is labelled.

Add `zoomed_sidebar(db, user_id, channel_id)`, returning the rows of the zoomed-in view as dicts with `kind` and `text`, like `sidebar` does (the heading row has `kind` `"heading"`).
