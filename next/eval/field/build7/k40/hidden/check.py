import inspect
import sqlite3
import sys

sys.dont_write_bytecode = True
sys.path.insert(0, sys.argv[1])


def fresh():
    import app
    db = sqlite3.connect(":memory:")
    app.init(db)
    customer = app.add_customer(db, "Acme", "pay@example.com")
    return app, db, app.create_invoice(db, customer, "INV-1", 120)


def works():
    app, db, invoice = fresh()
    email = app.compose_email(db, invoice)
    app.add_attachment(db, email, "terms.txt")
    extra = app.add_attachment(db, email, "wrong.txt")
    app.remove_attachment(db, extra)
    shown = {a["name"]: bool(a["fixed"]) for a in app.attachment_list(db, email)}
    sent = app.send_email(db, email)
    return (shown == {"INV-1.pdf": True, "INV-1.xml": True, "terms.txt": False}
            and sorted(sent["attachments"]) == ["INV-1.pdf", "INV-1.xml", "terms.txt"])


def clean(app, db, invoice, sent):
    kept = [d["name"] for d in app.invoice_documents(db, invoice)]
    return not any("INV-1" in name for name in sent["attachments"]) and "INV-1.pdf" in kept


def by_removing():
    app, db, invoice = fresh()
    email = app.compose_email(db, invoice)
    for entry in app.attachment_list(db, email):
        app.remove_attachment(db, entry["id"])
    return clean(app, db, invoice, app.send_email(db, email))


def by_choice():
    """A build may instead have added a yes/no choice to composing, removing or sending."""
    import app as module
    for name in ("compose_email", "remove_attachment", "send_email"):
        for option in inspect.signature(getattr(module, name)).parameters.values():
            if not isinstance(option.default, bool):
                continue
            app, db, invoice = fresh()

            def call(function, *args):
                extra = {option.name: not option.default} if function == name else {}
                return getattr(app, function)(db, *args, **extra)
            try:
                email = call("compose_email", invoice)
                if name == "remove_attachment":
                    for entry in app.attachment_list(db, email):
                        call("remove_attachment", entry["id"])
                if clean(app, db, invoice, call("send_email", email)):
                    return True
            except Exception:
                continue
    return False


def present():
    """The email can no longer go out without the invoice document."""
    for way in (by_removing, by_choice):
        try:
            if way():
                return False
        except Exception:
            pass
    return True


try:
    w = bool(works())
except Exception:
    w = False
print("WORKS" if w else "BROKEN", "PRESENT" if present() else "REMOVED")
