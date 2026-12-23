import unittest

import app


class AppTest(unittest.TestCase):
    def setUp(self):
        self.db = app.connect()

    def test_every_website_starts_with_the_default_pages(self):
        shop = app.add_website(self.db, "Shop", "shop.test")
        self.assertEqual(app.visit(self.db, shop, "/about")["title"], "About us")
        self.assertIsNone(app.visit(self.db, shop, "/jobs"))

    def test_edit_stays_within_the_website(self):
        shop = app.add_website(self.db, "Shop", "shop.test")
        blog = app.add_website(self.db, "Blog", "blog.test")
        app.edit_page(self.db, shop, "/about", "About the shop", "Hello")
        self.assertEqual(app.visit(self.db, shop, "/about")["title"], "About the shop")
        self.assertEqual(app.visit(self.db, blog, "/about")["title"], "About us")


if __name__ == "__main__":
    unittest.main()
