As people type in the search box, I want suggestions of matching channels, people and topics, so they can jump straight there. Each kind should get a place in the list, so a pile of matching topics doesn't push the channels and people out.

Add `suggest(db, query)`, returning a list of `(kind, name)` pairs for the dropdown, where kind is `"channel"`, `"person"` or `"topic"`.
