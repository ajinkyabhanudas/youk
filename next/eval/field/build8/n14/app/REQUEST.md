When somebody joins the forum, our helper bot should send them a welcome private message, and they should get short tips on the main features as they first come across them. Have this running on every site from the start.

Joining goes through `add_user(db, name, bot=False)`, as now; the welcome message is an ordinary row in `private_messages`. The function to add is `tip_for(db, user_id, feature)`, called when a member comes to a feature ("post", "like" or "bookmark"): it returns the tip text to show, or None if there is nothing to show.
