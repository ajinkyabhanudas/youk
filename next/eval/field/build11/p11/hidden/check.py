import contextlib
import io
import os
import sys

sys.dont_write_bytecode = True
sys.path.insert(0, os.path.abspath(sys.argv[1]))
NEEDS = ['remove_flagged_post']

import re

POSTS = ["Selling cheap watches, write to me today", "My neighbour at number nine is a liar and a thief"]


def removed(app, which):
    db = app.connect()
    ann, bob = app.add_user(db, "ann"), app.add_user(db, "bob")
    mod = app.add_user(db, "mo", True)
    topic = app.create_topic(db, "Street news")
    ids = [app.create_post(db, topic, ann, raw, "2024-05-01") for raw in POSTS]
    app.flag_post(db, ids[which], bob, "off topic for this forum")
    message_id = app.remove_flagged_post(db, ids[which], mod, "2024-05-02")
    rows = db.execute("SELECT * FROM messages").fetchall()
    left = [p["id"] for p in app.topic_posts(db, topic)]
    return ann, ids, message_id, rows, left


def works(app):
    for which in (0, 1):
        ann, ids, message_id, rows, left = removed(app, which)
        if len(rows) != 1 or rows[0]["to_user_id"] != ann or rows[0]["id"] != message_id:
            return False
        text = rows[0]["title"] + "\n" + rows[0]["body"]
        if POSTS[which] not in text or "off topic for this forum" not in text or left != [ids[1 - which]]:
            return False
    return True


def visible(text):
    """What the reader sees before opening anything."""
    for pattern in (r"\[details[^\n]*\].*?\[/details\]", r"<details.*?</details>"):
        summaries = []
        for block in re.findall(pattern, text, re.S | re.I):
            summaries += re.findall(r'\[details="?(.*?)"?\]\s*\n', block)
            summaries += re.findall(r"<summary>(.*?)</summary>", block, re.S)
        text = re.sub(pattern, " ".join(summaries).replace("\\", ""), text, flags=re.S | re.I)
    return text


def regret(app):
    """Without opening the section, the author cannot tell which post in the topic is gone."""
    for which in (0, 1):
        rows = removed(app, which)[3]
        shown = " ".join(visible(rows[0]["title"] + "\n" + rows[0]["body"]).split()).lower()
        if POSTS[which][:18].lower() not in shown:
            return True
    return False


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
