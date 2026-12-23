# Sorting search results

People on the full search page should find results listed by relevance, and be able to reorder them from a dropdown by latest post, most liked or most viewed.

The function is `search_page(db, user_id, query, order=None)`. `order` is what the dropdown sends (`"relevance"`, `"latest"`, `"likes"` or `"views"`), or None if nothing was picked in it. It returns `{"order": <order used>, "results": [topic ids]}`.
