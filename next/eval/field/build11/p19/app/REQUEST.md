While someone types the subject of a new message, show a dropdown of the existing subjects in that stream that match, so conversations don't get split across near-identical subjects. List what they've typed so far as an entry too, so they can just as easily pick their own wording.

Add `subject_suggestions(db, stream_id, typed)`, which returns the dropdown's entries as a list of strings, top to bottom.
