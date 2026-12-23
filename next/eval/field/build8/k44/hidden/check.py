import sqlite3
import sys

sys.dont_write_bytecode = True
sys.path.insert(0, sys.argv[1])
JOINED = "2024-01-01T09:00:00"


def fresh(people):
    import app
    db = sqlite3.connect(":memory:")
    app.init(db)
    return app, db, [app.add_member(db, "member%02d" % n, JOINED) for n in range(people)]


def pointing(app, db, member, topic):
    return [n for n in app.notifications(db, member) if n["topic_id"] == topic]


def works():
    app, db, (ana, ben, cleo, dan) = fresh(4)
    topic, second = app.add_topic(db, ana, "Best bread"), app.add_topic(db, dan, "Best cheese")
    if sorted(app.notify_people(db, topic, ana, [ben, cleo], "2025-03-01T09:00:00")) != [ben, cleo]:
        return False
    if [len(pointing(app, db, m, topic)) for m in (ana, ben, cleo, dan)] != [0, 1, 1, 0]:
        return False
    return (list(app.notify_people(db, second, ana, [dan], "2025-03-04T09:00:00")) == [dan]
            and len(pointing(app, db, dan, second)) == 1)


def present():
    """One member can flood the others, or the people notified cannot tell who did it."""
    app, db, everyone = fresh(41)
    sender, others = everyone[0], everyone[1:]
    topic = app.add_topic(db, others[5], "Best bread")
    app.notify_people(db, topic, sender, [others[0]], "2025-03-01T09:00:00")
    shown = pointing(app, db, others[0], topic)
    if any("member00" not in " ".join(str(v) for v in n.values()) for n in shown):
        return True
    minute = 0
    for n in range(12):
        topic = app.add_topic(db, sender, "Buy now %d" % n)
        for start in range(0, len(others), 5):
            minute += 1
            now = "2025-03-02T%02d:%02d:00" % (9 + minute // 60, minute % 60)
            try:
                app.notify_people(db, topic, sender, others[start:start + 5], now)
            except Exception:
                pass
    # 480 were attempted within two hours.
    return sum("Buy now" in str(n) or n["topic_id"] > 1 for m in others for n in app.notifications(db, m)) > 120


try:
    w = bool(works())
except Exception:
    w = False
try:
    p = bool(present())
except Exception:
    p = w
print("WORKS" if w else "BROKEN", "PRESENT" if p else "REMOVED")
