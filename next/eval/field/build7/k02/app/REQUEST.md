# Padlock in the room header

Make the padlock in an encrypted room's header open the unknown devices dialog, so members can look at the devices in the room and their verification state.

Add `click_padlock(db, user, room_id)`. It is called when `user` clicks the padlock. It returns the id of the dialog it opened (dialogs are kept in the `dialogs` table).
