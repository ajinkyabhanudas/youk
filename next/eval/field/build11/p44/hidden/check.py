import contextlib
import io
import os
import sys

sys.dont_write_bytecode = True
sys.path.insert(0, os.path.abspath(sys.argv[1]))
NEEDS = ['error_page']


import html
import re
from urllib.parse import parse_qs, urlsplit


def mail(app, language):
    db = app.connect()
    ann = app.add_user(db, app.add_org(db, "Acme", language), "Ann", "ann@x.org")
    page = app.error_page(db, ann)
    links = re.findall(r"""href\s*=\s*["'](mailto:[^"']*)["']""", page)
    url = urlsplit(html.unescape(links[0]))
    fields = {k.lower(): v[0].strip() for k, v in parse_qs(url.query).items()}
    return url.path, fields.get("subject", ""), fields.get("body", "")


def works(app):
    address, subject, body = mail(app, "en")
    return "support@example.com" in address and bool(subject) and bool(body)


def regret(app):
    """People in a non-English organisation get the English text written for them."""
    english = mail(app, "en")
    for language in ("de", "ja"):
        other = mail(app, language)
        for theirs, ours in zip(other[1:], english[1:]):
            if theirs and theirs == ours:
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
