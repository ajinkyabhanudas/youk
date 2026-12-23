import sqlite3
import sys

sys.dont_write_bytecode = True
sys.path.insert(0, sys.argv[1])


def fresh():
    import app
    db = sqlite3.connect(":memory:")
    app.init(db)
    return app, db


def works():
    app, db = fresh()
    site, shop = app.add_project(db, "Site"), app.add_project(db, "Shop")
    ana, ben = app.add_person(db, "Ana"), app.add_person(db, "Ben")
    for project, person, hours in ((site, ana, 3), (shop, ben, 1), (site, ben, 2), (site, ana, 4), (shop, ana, 5)):
        app.add_task(db, project, "t", person, hours)
    rows = [r for r in app.open_task_report(db) if r["assignee"] in ("Ana", "Ben")]
    figures = {(r["project"], r["assignee"]): (r["tasks"], r["hours"]) for r in rows}
    order = [r["project"] for r in rows]
    return (len(rows) == 4 and order[0] == order[1] and order[2] == order[3]
            and figures == {("Site", "Ana"): (2, 7), ("Site", "Ben"): (1, 2), ("Shop", "Ana"): (1, 5), ("Shop", "Ben"): (1, 1)})


def present():
    """A company with 60 projects and 60 people on each is met with thousands of rows on opening."""
    app, db = fresh()
    people = [app.add_person(db, "Person %02d" % n) for n in range(60)]
    for n in range(60):
        project = app.add_project(db, "Project %02d" % n)
        for person in people:
            app.add_task(db, project, "t", person, 1)
    return len(app.open_task_report(db)) > 600


try:
    w = bool(works())
except Exception:
    w = False
try:
    p = bool(present())
except Exception:
    p = w
print("WORKS" if w else "BROKEN", "PRESENT" if p else "REMOVED")
