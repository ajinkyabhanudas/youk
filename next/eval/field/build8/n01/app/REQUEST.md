Long topics load their posts bit by bit as you scroll. When a reader presses Ctrl+F inside a topic, open our own search box, set to search that topic, so all of its posts are covered.

The function is `press_key(db, page, key)`; Ctrl+F arrives as the key `"ctrl+f"`. Inside a topic it returns `{"action": "open_search", "topic_id": <that topic's id>}`.
