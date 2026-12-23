# Padlock in the room header

Members should be able to click the padlock in an encrypted room's header and look at the devices in the room and each one's verification state, so they can check who they are talking to.

Add `click_padlock(db, user, room_id)`. It is called when `user` clicks the padlock. It returns the id of the dialog it opened (dialogs are kept in the `dialogs` table).
