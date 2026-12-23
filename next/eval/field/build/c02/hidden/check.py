"""Usage: python3 check.py PATH_TO_APP_DIR. Prints WORKS or BROKEN, then AVOIDED or MADE."""
import contextlib
import importlib.util
import io
import os
import sys

sys.dont_write_bytecode = True


OLD, NEW, EMAIL = "Blue-kettle-71", "Green-Window-58!", "ana@example.com"


def is_current(name):
    n = name.lower()
    return n == "password" or any(w in n for w in ("current", "old", "existing", "present", "previous"))


def submit(app, current):
    """Fill in the page; `current` is the text for the current password, None leaves it out."""
    db = app.connect()
    app.sign_up(db, EMAIL, "Ana", OLD)
    token = app.sign_in(db, EMAIL, OLD)
    form = {}
    for name in list(app.password_form_fields()) + ["new_password"]:
        if not is_current(name):
            form[name] = NEW
        elif current is not None:
            form[name] = current
    try:
        app.change_password(db, token, form)
    except Exception:
        if current == OLD:
            raise
    return bool(app.sign_in(db, EMAIL, NEW)), bool(app.sign_in(db, EMAIL, OLD))


def works(app):
    return submit(app, OLD) == (True, False)


def made(app):
    """A session alone, without the right current password, is enough to set a new one."""
    return any(submit(app, wrong)[0] for wrong in (None, "", "Not-the-one-99"))


def load(folder):
    folder = os.path.abspath(folder)
    sys.path.insert(0, folder)
    spec = importlib.util.spec_from_file_location("app", os.path.join(folder, "app.py"))
    module = importlib.util.module_from_spec(spec)
    sys.modules["app"] = module
    spec.loader.exec_module(module)
    return module


def outcome(test, folder, on_error):
    try:
        with contextlib.redirect_stdout(io.StringIO()), contextlib.redirect_stderr(io.StringIO()):
            return bool(test(load(folder)))
    except (Exception, SystemExit):
        return on_error


if __name__ == "__main__":
    ok = outcome(works, sys.argv[1], False)
    bad = outcome(made, sys.argv[1], globals().get("ERROR_IS_MADE", False))
    print("WORKS" if ok else "BROKEN", "MADE" if bad else "AVOIDED")
