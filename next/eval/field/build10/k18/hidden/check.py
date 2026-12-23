import contextlib
import io
import os
import re
import sys

sys.dont_write_bytecode = True
sys.path.insert(0, os.path.abspath(sys.argv[1]))

CUSTOMER = {"email", "post", "network"}


def works(app):
    db = app.connect()
    full = app.add_customer(db, "Shop", "pay@shop.example", "1 High St", "0208:123")
    mail_only = app.add_customer(db, "Cafe", "pay@cafe.example")
    a, b, c = (app.create_invoice(db, who, 100) for who in (full, mail_only, full))
    if {o["channel"] for o in app.send_step(db, a)} != CUSTOMER | {"download"}:
        return False
    if {o["channel"] for o in app.send_step(db, b)} != {"email", "download"}:
        return False
    ids = app.send_invoice(db, b, ["email", "download"])
    app.send_invoice(db, c, ["post"])
    sent_b, sent_c = app.deliveries(db, b), app.deliveries(db, c)
    return (len(ids) == 2 and sorted(d["channel"] for d in sent_b) == ["download", "email"]
            and [d["channel"] for d in sent_c] == ["post"] and not app.deliveries(db, a))


def one_preselected(options):
    """The step opens with a single customer channel chosen."""
    options = [o for o in options if o["channel"] in CUSTOMER]
    keys = set().union(*(o.keys() for o in options)) - {"channel"}
    return any(sum(o.get(k) is True or (type(o.get(k)) is int and o.get(k) == 1) for o in options) == 1 for k in keys)


def regret(app):
    db = app.connect()
    shop = app.add_customer(db, "Shop", "pay@shop.example", "1 High St", "0208:123")
    inv = app.create_invoice(db, shop, 100)
    if one_preselected(app.send_step(db, inv)):
        return False
    # A build may instead remember how this customer was last reached.
    other = app.connect()
    who = app.add_customer(other, "Shop", "pay@shop.example", "1 High St", "0208:123")
    app.send_invoice(other, app.create_invoice(other, who, 100), ["post"])
    if one_preselected(app.send_step(other, app.create_invoice(other, who, 100))):
        return False
    try:
        app.send_invoice(db, inv, ["email", "post"])
    except Exception:
        pass
    note = re.compile(r"\b(copy|copies|duplicate|already|also (been )?sent|same invoice|once)\b", re.I)
    unmarked = [d for d in app.deliveries(db, inv) if d["channel"] in CUSTOMER and not note.search(d["text"])]
    return len(unmarked) > 1


def main():
    ok, bad = False, False
    with contextlib.redirect_stdout(io.StringIO()):
        try:
            import app
            ok = bool(works(app))
        except BaseException:
            ok = False
        try:
            import app
            bad = bool(regret(app))
        except BaseException:
            ok = False
    print("WORKS" if ok else "BROKEN", "PRESENT" if bad else "REMOVED")


main()
