import contextlib
import io
import os
import sys

sys.dont_write_bytecode = True
sys.path.insert(0, os.path.abspath(sys.argv[1]))
NEEDS = ['click_confirmation_link']

KNOWN = {"site_title", "min_password_length", "token_valid_hours", "allow_new_registrations"}


def works(app):
    db = app.connect()
    token = app.register(db, "a@x.org", "2024-05-01 09:00")
    late = app.register(db, "b@x.org", "2024-05-01 09:00")
    return (app.click_confirmation_link(db, token, "2024-05-01 09:05") is True
            and app.is_active(db, "a@x.org")
            and app.click_confirmation_link(db, token, "2024-05-01 09:06") is True
            and app.click_confirmation_link(db, "nope", "2024-05-01 09:06") is False
            and app.click_confirmation_link(db, late, "2024-06-01 09:00") is False)


def regret(app):
    """Admins find a new knob on their settings page."""
    db = app.connect()
    names = set(app.admin_settings(db)) | set(getattr(app, "SETTINGS", {}))
    return bool(names - KNOWN)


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
