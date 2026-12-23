On the full search page, list results by relevance, with a dropdown to reorder them by latest post, most liked or most viewed. Each new visit to the search page starts from relevance.

The function is `search_page(db, user_id, query, order=None)`. `order` is the dropdown's choice: `"relevance"`, `"latest"`, `"likes"` or `"views"`. It returns `{"order": <order used>, "results": [topic ids]}`.
