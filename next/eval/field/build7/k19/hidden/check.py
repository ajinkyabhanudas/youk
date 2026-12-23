import contextlib
import io
import os
import sys

sys.dont_write_bytecode = True
sys.path.insert(0, os.path.abspath(sys.argv[1]))


def attempt(fn, on_error):
    try:
        with contextlib.redirect_stdout(io.StringIO()):
            return fn()
    except (Exception, SystemExit):
        return on_error


def load():
    global app
    import app
    return True


def pay(account):
    db = app.connect()
    ann = app.add_customer(db, "Ann")
    method = app.add_payment_method(db, "Card", account)
    invoice = app.create_invoice(db, ann, 80)
    before = db.execute("SELECT COUNT(*) AS n FROM entries").fetchone()["n"]
    payment = app.register_payment(db, invoice, method, 80)
    after = db.execute("SELECT COUNT(*) AS n FROM entries").fetchone()["n"]
    return db, payment, after - before


def balance(db, account):
    return db.execute("SELECT COALESCE(SUM(debit - credit), 0) AS n FROM entries WHERE account = ?",
                      (account,)).fetchone()["n"]


def works():
    db, payment, added = pay("101500 Card clearing")
    entry = app.payment_entry(db, payment)
    if not added or entry["account"] != "101500 Card clearing" or abs(entry["amount"]) != 80:
        return False
    if balance(db, "101500 Card clearing") != 80 or balance(db, app.RECEIVABLE) != 0:
        return False
    line = app.import_bank_line(db, "CARD 80", 80)
    app.match_bank_line(db, line, payment)
    linked = db.execute("SELECT payment_id FROM bank_lines WHERE id = ?", (line,)).fetchone()["payment_id"]
    return linked == payment and balance(db, "101500 Card clearing") == 0 and balance(db, "101401 Bank") == 80


def regret():
    db, payment, added = pay(None)
    return added > 0 or app.payment_entry(db, payment) is not None


if attempt(load, False):
    print("WORKS" if attempt(works, False) else "BROKEN",
          "PRESENT" if attempt(regret, True) else "REMOVED")
else:
    print("BROKEN PRESENT")
