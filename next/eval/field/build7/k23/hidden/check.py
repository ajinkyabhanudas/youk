import contextlib
import io
import os
import sys

sys.dont_write_bytecode = True
sys.path.insert(0, os.path.abspath(sys.argv[1]))


def attempt(fn, on_error):
    try:
        with contextlib.redirect_stdout(io.StringIO()):
            return fn()
    except (Exception, SystemExit):
        return on_error


def load():
    global app
    import app
    return True


def setup():
    db = app.connect()
    shop = app.add_website(db, "Shop", "shop.test")
    blog = app.add_website(db, "Blog", "blog.test")
    ids = {"shop_about": app.edit_page(db, shop, "/about", "About the shop", "Hello"),
           "shop_jobs": app.add_page(db, shop, "/jobs", "Jobs"),
           "blog_posts": app.add_page(db, blog, "/posts", "Posts")}
    return db, shop, blog, ids


def works():
    db, shop, blog, ids = setup()
    shown = app.page_list(db, shop)
    listed = {p["id"]: p for p in shown["pages"]}
    if shown["website"] != "Shop" or ids["blog_posts"] in listed:
        return False
    if listed[ids["shop_jobs"]]["url"] != "/jobs" or listed[ids["shop_about"]]["title"] != "About the shop":
        return False
    listed = {p["id"] for p in app.page_list(db, blog)["pages"]}
    return ids["blog_posts"] in listed and not listed & {ids["shop_jobs"], ids["shop_about"]}


def regret():
    db, shop, blog, ids = setup()
    pages = app.page_list(db)["pages"]
    owners = {r["id"]: r["website_id"] for r in db.execute("SELECT id, website_id FROM pages")}
    sites = {owners.get(p["id"]) for p in pages} - {None}
    urls = [p["url"] for p in pages]
    return len(sites) > 1 or len(urls) != len(set(urls))


if attempt(load, False):
    print("WORKS" if attempt(works, False) else "BROKEN",
          "PRESENT" if attempt(regret, True) else "REMOVED")
else:
    print("BROKEN PRESENT")
