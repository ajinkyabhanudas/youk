Our authors keep asking whether anyone is reading them, so show them a view count on each article: add one each time the article's page is viewed, and display the running total to the author.

Add `record_view(db, article_id, viewer_id=None)`, which the web layer will call every time it serves an article's page (`viewer_id` is None for visitors who are not signed in), and `view_count(db, article_id)`, which returns the total as an integer.
