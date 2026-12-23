When adding people to a new channel, show a list of users to tick and a list of existing channels whose members can be copied. One filter box and one pair of 'check all / uncheck all' links work on both lists.

Add `filter_form(db, query)`: the lists as the filter box leaves them (case-insensitive substring of the name). Add `check_all(db, query)`: what is ticked after clicking "check all" with that text in the filter box. Both return `{"users": [ids], "channels": [ids]}`.
