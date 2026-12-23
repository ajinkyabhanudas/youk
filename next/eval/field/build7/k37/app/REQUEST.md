Add chat effects: when a message with a celebration emoji such as confetti arrives in a room, play the matching full-screen animation for the people viewing that room.

Effects: 🎉 plays `confetti`, 🎆 plays `fireworks`, ❄️ plays `snowfall`.

Add `play_effects(db, message_id)`, called when the message arrives. It returns the animations to play, as a list of `{"client_id": ..., "effect": ...}`; an empty list when there is nothing to play.
