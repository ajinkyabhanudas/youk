Muting a topic is buried today, so put a button in the header above each topic's messages that lets people mute or unmute that topic right there.

Add `topic_headers(db, user_id, channel_id)`, which returns one dict per topic in the channel the person is looking at, `{"topic": name, "buttons": [labels]}` (the label is "Mute" or "Unmute"), and `press_mute_button(db, user_id, channel_id, topic)`, which flips the mute.
