Readers on our sites keep missing the links in page text. I want links underlined out of the box on every site, so put it in the base styles that every theme starts from and links look like links.

Add `link_style(db, site_id)`. It returns the CSS declarations (a dict, property to value) that apply to links (`a`) in page content on that site.
