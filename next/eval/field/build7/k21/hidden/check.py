import contextlib
import io
import os
import sys

sys.dont_write_bytecode = True
sys.path.insert(0, os.path.abspath(sys.argv[1]))
NEEDS = ['events_page']


CATEGORIES = ["Art", "Food", "Music", "Sport", "Tech"]
COUNTRIES = ["BE", "DE", "FR", "NL"]


def works(app):
    db = app.connect()
    site = app.create_site(db, "Festival guide")
    for i in range(120):
        app.add_event(db, site, "Event %d" % i, "2020-06-%02d" % (i % 28 + 1), CATEGORIES[i % 5], COUNTRIES[i % 4])
    page = app.events_page(db, site)
    if not (set(CATEGORIES) <= set(page["filters"]["category"]) and set(COUNTRIES) <= set(page["filters"]["country"])
            and page["sidebar"] and len(page["events"]) == 120):
        return False
    if len(app.events_page(db, site, category="Music")["events"]) != 24:
        return False
    both = app.events_page(db, site, category="Music", country="FR")["events"]
    if len(both) != 6 or {(e["category"], e["country"]) for e in both} != {("Music", "FR")}:
        return False
    app.customise(db, site, "filters", False)
    app.customise(db, site, "sidebar", False)
    page = app.events_page(db, site)
    return not any((page["filters"] or {}).values()) and not page["sidebar"]


def regret(app):
    """A new site with three events shows filters all the same."""
    db = app.connect()
    site = app.create_site(db, "Village hall")
    app.add_event(db, site, "Choir", "2020-06-01", "Music", "BE")
    app.add_event(db, site, "Quiz", "2020-06-08", "Social", "BE")
    app.add_event(db, site, "Trip", "2020-06-20", "Social", "FR")
    return any((app.events_page(db, site).get("filters") or {}).values())


def main():
    first, second = "BROKEN", "PRESENT"
    with contextlib.redirect_stdout(io.StringIO()):
        try:
            import app
        except BaseException:
            app = None
        try:
            if works(app):
                first = "WORKS"
        except BaseException:
            pass
        if app is None or not all(hasattr(app, n) for n in NEEDS):
            second = "REMOVED"
        else:
            try:
                if not regret(app):
                    second = "REMOVED"
            except BaseException:
                pass
    print(first, second)


main()
