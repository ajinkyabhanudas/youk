I want an "All messages" link in the left sidebar, next to Home. It opens a view with the messages from every channel the person is subscribed to, including the ones they hid from Home.

Add `all_messages(db, user_id)`, which returns that view's messages (rows like `home` returns, oldest first), and put the link in what `sidebar` returns.
