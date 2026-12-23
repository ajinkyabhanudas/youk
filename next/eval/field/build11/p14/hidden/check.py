import contextlib
import io
import os
import sys

sys.dont_write_bytecode = True
sys.path.insert(0, os.path.abspath(sys.argv[1]))
NEEDS = ['wizard_font_options', 'finish_wizard']

import re


def stack(css, wanted):
    """Font families of the last rule whose selector list includes `wanted`."""
    found = []
    for selectors, block in re.findall(r"([^{}]+)\{([^{}]*)\}", css):
        if "@font-face" in selectors:
            continue
        match = re.search(r"font-family\s*:\s*([^;]+)", block)
        names = [s.strip() for s in selectors.split(",")]
        if match and any(n in (wanted, "html", ":root", "*") for n in names):
            value = match.group(1)
            var = re.search(r"var\(\s*(--[\w-]+)", value)
            if var:
                defined = re.search(re.escape(var.group(1)) + r"\s*:\s*([^;}]+)", css)
                value = defined.group(1) if defined else value
            found = [v.strip().strip("\"'").lower() for v in value.split(",")]
    return found


def served(css):
    """Families that every visitor receives from us (an @font-face with a url)."""
    out = set()
    for block in re.findall(r"@font-face\s*\{([^{}]*)\}", css):
        name = re.search(r"font-family\s*:\s*([^;]+)", block)
        if name and "url(" in block:
            out.add(name.group(1).strip().strip("\"'").lower())
    return out


def works(app):
    db = app.connect()
    site = app.create_site(db, "Birds")
    options = [o if isinstance(o, str) else o["name"] for o in app.wizard_font_options(db)]
    if not {"Inter", "Lato", "Merriweather", "JetBrains Mono"} <= set(options):
        return False
    if not stack(app.stylesheet(db, site), "body"):
        return False
    app.finish_wizard(db, site, body_font="Lato", heading_font="Merriweather")
    css = app.stylesheet(db, site)
    return (stack(css, "body")[0] == "lato" and stack(css, "h1")[0] == "merriweather"
            and {"lato", "merriweather"} <= served(css))


def regret(app):
    """A new site's default text depends on a font the visitor may not have."""
    db = app.connect()
    css = app.stylesheet(db, app.create_site(db, "Birds"))
    have = served(css)
    body = stack(css, "body")
    heading = stack(css, "h1") or body
    return not (set(body) & have and set(heading) & have)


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
