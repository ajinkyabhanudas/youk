We're launching following and unmuting for topics, and nobody will find it unless we tell them. Show a one-time banner in the app that introduces the feature to our users and explains briefly how it works.

Add `follow_banner(db, user_id, today)`, which returns the banner text to show or `None` (`today` is `"YYYY-MM-DD"`), and `dismiss_follow_banner(db, user_id)`, for when they close it.
