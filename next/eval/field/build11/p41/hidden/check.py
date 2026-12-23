import contextlib
import io
import os
import sys

sys.dont_write_bytecode = True
sys.path.insert(0, os.path.abspath(sys.argv[1]))
NEEDS = ['topic_headers', 'press_mute_button']

def setup(app, joined):
    db = app.connect()
    ann, bo = app.add_user(db, "Ann"), app.add_user(db, "Bo")
    general = app.add_channel(db, "general")
    app.subscribe(db, bo, general)
    if joined:
        app.subscribe(db, ann, general)
    app.send_message(db, bo, general, "lunch", "noon?")
    app.send_message(db, bo, general, "build", "red")
    return db, ann, bo, general


def labels(headers, topic):
    for header in headers:
        if header["topic"] == topic:
            out = []
            for button in header.get("buttons") or []:
                if isinstance(button, dict):
                    if button.get("disabled") or button.get("enabled") is False:
                        continue
                    button = button.get("label", "")
                out.append(str(button).strip().lower())
            return out
    raise KeyError(topic)


def muting(found):
    return [b for b in found if b.startswith(("mute", "unmute"))]


def works(app):
    db, ann, bo, general = setup(app, True)
    if muting(labels(app.topic_headers(db, ann, general), "lunch")) != ["mute"]:
        return False
    app.press_mute_button(db, ann, general, "lunch")
    headers = app.topic_headers(db, ann, general)
    if muting(labels(headers, "lunch")) != ["unmute"] or muting(labels(headers, "build")) != ["mute"]:
        return False
    if not app.is_muted(db, ann, general, "lunch"):
        return False
    app.press_mute_button(db, ann, general, "lunch")
    return not app.is_muted(db, ann, general, "lunch")


def regret(app):
    """A mute button is offered on a channel the reader has not joined."""
    db, ann, bo, general = setup(app, False)
    headers = app.topic_headers(db, ann, general)
    return any(muting(labels(headers, h["topic"])) for h in headers)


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
