Add an /encrypt slash command that people can type in a room to turn on encryption for that room, listed with the other commands in the help.

It is typed like the other commands, so `type_in_room(db, room_id, user, "/encrypt")` turns encryption on for the room and returns a short confirmation line. `command_help()` lists it in the same form as the others.
