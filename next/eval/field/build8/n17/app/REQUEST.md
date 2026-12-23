Site owners can decide whether the edit history of posts is public. Let each member also have a preference to make the edit history of their own posts public, and honour that when others look at their posts.

The preference is named `"public_edit_history"`: it appears in `preferences_page(db, user_id)` and is set with `set_preference(db, user_id, "public_edit_history", True)`. `post_history(db, viewer_id, post_id)` honours it. No new function.
