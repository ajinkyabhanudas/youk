# Sidebar links that follow the reader

Category and tag links in the sidebar should follow what the reader is currently viewing: if they are on the 'new' list, a category link opens that category's new topics, and if they are on 'top', it opens its top topics.

Give `sidebar_links` a third argument: `sidebar_links(db, user, viewing="latest")`, where `viewing` is the list the reader is on, `latest`, `new` or `top`. It still returns a list of dicts with `label` and `url`, and the urls must work with `open_url`.
