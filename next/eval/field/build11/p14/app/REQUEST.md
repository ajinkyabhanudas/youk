New sites should use Arial by default, for body text and headings. In the setup wizard I want owners to be able to pick a body font and a heading font from our full font list, so their forum looks the way they like.

Add `wizard_font_options(db)`, which returns the list of font names to offer, and `finish_wizard(db, site_id, body_font=None, heading_font=None)`, which saves what the owner picked and returns the site's stylesheet.
