# Page list in the back office

The page list in the back office covers several websites. Open it on "All websites", showing the shared default pages
together with the website-specific ones, and offer a filter to pick a single website.

Please add:

- `page_list(db, website_id=None)`: returns a dict with `website`, the name shown in the filter (`"All websites"` when
  the list is opened without picking one), and `pages`, a list of dicts with at least `id`, `url` and `title`. With a
  `website_id` it lists the pages visitors of that website get.
