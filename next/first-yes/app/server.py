"""First yes, as a web app: the seller makes a first version, the client opens a link, changes it and says yes.

Run: FY_URL=... FY_MODEL=... FY_KEY=... python3 server.py   (then open http://localhost:8090)
Standard library only. Data is one SQLite file (FY_DB, default first-yes.db).
"""
import json
import os
import re
import secrets
import sqlite3
import threading
import time
from http import HTTPStatus
from http.cookies import SimpleCookie
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

import model

HERE = Path(__file__).resolve().parent
MAX_BODY = 40_000
CLIENT_CHANGES = int(os.environ.get("FY_CLIENT_CHANGES", "8"))   # per job: each one costs the host a model call
DAY_CALLS = int(os.environ.get("FY_DAY_CALLS", "200"))           # for the whole site
OWNER_DAY = int(os.environ.get("FY_OWNER_DAY", "20"))            # new versions per seller
SECURE = "; Secure" if os.environ.get("FY_HTTPS") else ""
TABLES = """
create table if not exists job(id text primary key, link text unique, owner text, said text, offer text default '', title text, chose text,
  price real, unit text default '', state text, error text, agreed_by text, agreed_at real, lost integer default 0, made real, came_from text);
create table if not exists version(job text, n integer, html text, primary key(job, n));
create table if not exists change(id integer primary key, job text, by text, words text, did text, extra real, n integer, at real);
create table if not exists event(job text, owner text, kind text, at real);
create table if not exists base(owner text primary key, sent integer, won integer);
"""


class Refused(Exception):
    def __init__(self, status, words):
        super().__init__(words)
        self.status = status


def db():
    con = sqlite3.connect(os.environ.get("FY_DB", "first-yes.db"), timeout=20)
    con.row_factory = sqlite3.Row
    return con


def run(sql, *args):
    con = db()
    try:
        with con:
            return con.execute(sql, args).fetchall()
    finally:
        con.close()


def note(kind, job="", owner=""):
    run("insert into event values(?,?,?,?)", job, owner, kind, time.time())


def reserve(owner):
    """Count a model call before making it, so that a rush cannot run up a bill."""
    day = time.time() - 86400
    con = db()
    try:
        con.isolation_level = None
        con.execute("begin immediate")
        total, mine = con.execute("select count(*), coalesce(sum(owner=?),0) from event where kind='call' and at>?", (owner, day)).fetchone()
        if total >= DAY_CALLS or mine >= OWNER_DAY + CLIENT_CHANGES:
            con.execute("rollback")
            raise Refused(429, "The limit for today is reached. Try again tomorrow.")
        con.execute("insert into event values('',?,'call',?)", (owner, time.time()))
        con.execute("commit")
    finally:
        con.close()


def settle(job, decided):
    chose = json.loads(run("select chose from job where id=?", job)[0]["chose"] or "[]")
    run("update job set chose=? where id=?", json.dumps([c for c in chose if c["decided"] != decided]), job)


def work(job, by, words, where, decided):
    """Runs in a thread: a model can take a minute, longer than most hosts keep a request open."""
    try:
        row = run("select * from job where id=?", job)[0]
        last = run("select n, html from version where job=? order by n desc limit 1", job)
        if not last:
            html, about = model.make(row["said"], row["offer"])
            chose = [c for c in about.get("chose") or [] if isinstance(c, dict) and c.get("decided") and c.get("instead")][:3]
            chose = [{k: str(c[k])[:300] for k in ("decided", "instead")} for c in chose]
            run("insert into version values(?,1,?)", job, html)
            run("update job set title=?, chose=?, state='ready' where id=?", str(about.get("title") or "First version")[:120], json.dumps(chose), job)
            return
        html, about = model.change(row["said"], last[0]["html"], words, where)
        n = last[0]["n"] + 1
        run("insert into version values(?,?,?)", job, n, html)
        run("insert into change(job,by,words,did,extra,n,at) values(?,?,?,?,?,?,?)", job, by, words,
            str(about.get("did") or words)[:200], None if by == "client" else 0, n, time.time())
        if decided:
            settle(job, decided)
        run("update job set state='ready' where id=?", job)
    except model.ModelError as e:
        run("update job set state='failed', error=? where id=?", str(e), job)
    except Exception:
        run("update job set state='failed', error='Something broke on our side. Nothing was changed.' where id=?", job)
        raise


def begin(job, owner, by="", words="", where="", decided=""):
    if not run("update job set state='busy', error='' where id=? and state!='busy' and agreed_at is null returning id", job):
        raise Refused(409, "A change is already being made. Wait for it to finish.")
    try:
        reserve(owner)
    except Refused:
        has = run("select 1 from version where job=?", job)
        run("update job set state=?, error='The limit for today is reached.' where id=?", "ready" if has else "failed", job)
        raise
    threading.Thread(target=work, args=(job, by, words, where, decided), daemon=True).start()


def view(row, client):
    changes = [dict(c) for c in run("select id, by, did, extra, n from change where job=? order by id", row["id"])]
    waiting = sum(c["extra"] is None for c in changes)
    n = run("select max(n) m from version where job=?", row["id"])[0]["m"]
    out = {"title": row["title"], "state": row["state"], "error": row["error"], "n": n, "link": row["link"], "changes": changes,
           "waiting": waiting, "price": row["price"], "unit": row["unit"], "total": (row["price"] or 0) + sum(c["extra"] or 0 for c in changes),
           "chose": json.loads(row["chose"] or "[]"), "agreed_by": row["agreed_by"], "agreed_at": row["agreed_at"],
           "left": max(0, CLIENT_CHANGES - sum(c["by"] == "client" for c in changes))}
    if not client:
        out |= {"id": row["id"], "said": row["said"], "lost": row["lost"],
                "opened": bool(run("select 1 from event where job=? and kind='opened'", row["id"]))}
    return out


def clean(value, limit, least=0):
    text = str(value or "").strip()[:limit]
    if len(text) < least:
        raise Refused(400, "Write a little more.")
    return text


def amount(value):
    text = re.sub(r"[^\d.,]", "", str(value))
    # The last mark is a decimal point only if one or two digits follow it: 1,800 and 1.800 are both eighteen hundred.
    cents = re.search(r"[.,](\d{1,2})$", text)
    whole = re.sub(r"[.,]", "", text[:cents.start()] if cents else text)
    try:
        number = float(f"{whole or 0}.{cents[1]}" if cents else whole)
    except ValueError:
        raise Refused(400, "That is not an amount.") from None
    if not 0 <= number < 1e9:
        raise Refused(400, "That is not an amount.")
    return round(number, 2)


def unit(value):
    """The currency as the seller typed it: "£1,800" gives "£", "1800 kr" gives "kr"."""
    return re.sub(r"[\d.,\s]", "", str(value or ""))[:4]


# --- what the seller can do --------------------------------------------------------------------------------------

def own(owner, job):
    row = run("select * from job where id=? and owner=?", job, owner)
    if not row:
        raise Refused(404, "Not found.")
    return row[0]


def still_open(row):
    if row["agreed_at"]:
        raise Refused(409, "This is already agreed.")


def new(owner, d):
    said, price = clean(d.get("said"), 12000, 30), amount(d["price"]) if d.get("price") else None
    job, link = secrets.token_urlsafe(9), secrets.token_urlsafe(16)
    source = run("select id from job where link=?", str(d.get("from", ""))[:40])
    run("insert into job(id,link,owner,said,offer,title,price,unit,state,made,came_from) values(?,?,?,?,?,'',?,?,'new',?,?)",
        job, link, owner, said, clean(d.get("offer"), 3000), price, unit(d.get("price")), time.time(), source[0]["id"] if source else None)
    begin(job, owner)
    return {"id": job}


def seller(owner, what, job, d):
    row = own(owner, job)
    if what == "lost":
        still_open(row)
        run("update job set lost=? where id=?", int(bool(d.get("lost"))), job)
    elif what == "again":
        if run("select 1 from version where job=?", job):
            raise Refused(409, "There is a version already.")
        begin(job, owner)
    else:
        still_open(row)
        if what == "price":
            run("update job set price=?, unit=? where id=?", amount(d.get("price")), unit(d.get("price")), job)
        elif what == "change":
            begin(job, owner, "seller", clean(d.get("words"), 2000, 3), clean(d.get("where"), 600), clean(d.get("decided"), 300))
        elif what == "extra":
            run("update change set extra=? where id=? and job=?", amount(d.get("extra", 0)), int(amount(d.get("change"))), job)
        elif what == "settle":
            settle(job, clean(d.get("decided"), 300))
        else:
            raise Refused(404, "Not found.")
    return view(own(owner, job), False)


def score(owner):
    """The one number that matters, and whether links bring in new sellers."""
    jobs = run("select id, link, title, price, state, agreed_by, agreed_at, lost, made from job where owner=? order by made desc", owner)
    base = run("select sent, won from base where owner=?", owner)
    extra = run("select coalesce(sum(c.extra),0) t from change c join job j on j.id=c.job where j.owner=? and j.agreed_at is not null", owner)
    came = run("select count(distinct b.owner) t from job a join job b on b.came_from=a.id where a.owner=? and b.owner!=?", owner, owner)
    return {"jobs": [dict(j) | {"opened": bool(run("select 1 from event where job=? and kind='opened'", j["id"]))} for j in jobs],
            "base": dict(base[0]) if base else None, "extra": extra[0]["t"], "brought": came[0]["t"]}


# --- what the client can do --------------------------------------------------------------------------------------

def by_link(link):
    row = run("select * from job where link=?", link)
    if not row:
        raise Refused(404, "This link does not work. Ask the person who sent it for a new one.")
    return row[0]


def client(link, what, d):
    row = by_link(link)
    if what == "opened":
        if not run("select 1 from event where job=? and kind='opened'", row["id"]):
            note("opened", row["id"], row["owner"])
        return {}
    still_open(row)
    if what == "change":
        if view(row, True)["left"] < 1:
            raise Refused(429, "You have used all the changes on this page. Tell the person who sent it what else you need.")
        begin(row["id"], row["owner"], "client", clean(d.get("words"), 2000, 3), clean(d.get("where"), 600), clean(d.get("decided"), 300))
    elif what == "yes":
        name = clean(d.get("name"), 80, 2)
        now = view(row, True)
        if now["state"] != "ready" or not now["n"]:
            raise Refused(409, "Wait for the change to finish.")
        if row["price"] is None or now["waiting"]:
            raise Refused(409, "The price is not settled yet.")
        if d.get("total") != now["total"] or d.get("n") != now["n"]:
            raise Refused(409, "This changed while you were looking. Check it again before you agree.")
        if not run("update job set agreed_by=?, agreed_at=?, lost=0 where id=? and agreed_at is null and state='ready' returning id",
                   name, time.time(), row["id"]):
            raise Refused(409, "This changed while you were looking. Check it again before you agree.")
        note("yes", row["id"], row["owner"])
    else:
        raise Refused(404, "Not found.")
    return view(by_link(link), True)


# --- the wire ----------------------------------------------------------------------------------------------------

POINT = (HERE / "point.js").read_text()
# A made page may run its own script and nothing else: no network, no storage, no access to the app around it.
BOX = "sandbox allow-scripts; default-src 'none'; script-src 'unsafe-inline'; style-src 'unsafe-inline'; img-src data:; frame-ancestors 'self'"
APP = "default-src 'self'; script-src 'self'; style-src 'self' 'unsafe-inline'; frame-ancestors 'none'; base-uri 'none'; form-action 'none'"


class Handler(BaseHTTPRequestHandler):
    server_version, sys_version = "first-yes", ""

    def log_message(self, *a):
        pass   # paths hold secret links

    def owner(self):
        jar = SimpleCookie(self.headers.get("cookie", ""))
        value = jar["fy"].value if "fy" in jar else ""
        return value if re.fullmatch(r"[\w-]{32,64}", value) else ""

    def send(self, status, body, kind="application/json", policy=APP, cookie=""):
        data = body if isinstance(body, bytes) else (body if isinstance(body, str) else json.dumps(body)).encode()
        self.send_response(status)
        for k, v in {"content-type": f"{kind}; charset=utf-8", "content-length": len(data), "content-security-policy": policy,
                     "x-content-type-options": "nosniff", "referrer-policy": "no-referrer", "cache-control": "no-store"}.items():
            self.send_header(k, str(v))
        if cookie:
            self.send_header("set-cookie", f"fy={cookie}; Path=/; Max-Age=31536000; HttpOnly; SameSite=Strict{SECURE}")
        self.end_headers()
        self.wfile.write(data)

    def answer(self, do):
        try:
            do()
        except Refused as e:
            self.send(e.status, {"error": str(e)})
        except (BrokenPipeError, ConnectionResetError):
            pass
        except Exception:
            self.send(500, {"error": "Something broke on our side. Try again."})
            raise

    def do_GET(self):
        self.answer(self.get)

    def do_POST(self):
        self.answer(self.post)

    def get(self):
        path = self.path.split("?")[0].strip("/").split("/")
        match path:
            case [""] | ["c", _]:
                self.send(200, (HERE / "app.html").read_bytes(), "text/html", cookie="" if self.owner() or path != [""] else secrets.token_urlsafe(32))
            case ["app.js"]:
                self.send(200, (HERE / "app.js").read_bytes(), "text/javascript")
            case ["api", "me"]:
                self.send(200, score(self.need()))
            case ["api", "job", job]:
                self.send(200, view(own(self.need(), job), False))
            case ["api", "c", link]:
                self.send(200, view(by_link(link), True))
            case ["v", link, n] if n.isdigit():
                row = run("select html from version where job=? and n=?", by_link(link)["id"], int(n))
                if not row:
                    raise Refused(404, "Not found.")
                html, script = row[0]["html"], f"<script>{POINT}</script>"
                head = re.search(r"<head[^>]*>", html, re.I)
                at = head.end() if head else 0
                self.send(200, html[:at] + script + html[at:], "text/html", BOX)
            case ["healthz"]:
                self.send(200, {"ok": True})
            case _:
                raise Refused(404, "Not found.")

    def need(self):
        if not self.owner():
            raise Refused(HTTPStatus.UNAUTHORIZED, "Open the start page first.")
        return self.owner()

    def post(self):
        # A page on another site cannot send this type without asking first, and we never allow it.
        if self.headers.get("content-type", "").split(";")[0] != "application/json":
            raise Refused(415, "Send JSON.")
        size = self.headers.get("content-length", "")
        if not size.isdigit() or int(size) > MAX_BODY:
            self.close_connection = True
            raise Refused(413, "That is too long.")
        try:
            d = json.loads(self.rfile.read(int(size)) or b"{}")
        except ValueError:
            d = None
        if not isinstance(d, dict):
            raise Refused(400, "That could not be read.")
        match self.path.strip("/").split("/"):
            case ["api", "new"]:
                self.send(200, new(self.need(), d))
            case ["api", "base"]:
                sent, won = int(amount(d.get("sent"))), int(amount(d.get("won")))
                if not sent or won > sent:
                    raise Refused(400, "Enter how many you sent, and how many of those said yes.")
                run("insert or replace into base values(?,?,?)", self.need(), sent, won)
                self.send(200, score(self.need()))
            case ["api", "job", job, what]:
                self.send(200, seller(self.need(), what, job, d))
            case ["api", "c", link, what]:
                self.send(200, client(link, what, d))
            case _:
                raise Refused(404, "Not found.")


def serve(port=0, host="127.0.0.1"):
    con = db()
    con.executescript(TABLES)
    con.execute("pragma journal_mode=wal")
    # Work cut off by a restart must not stay "busy" for ever.
    con.execute("update job set state=case when exists(select 1 from version v where v.job=job.id) then 'ready' else 'failed' end, "
                "error='That was interrupted. Try again.' where state in ('busy','new')")
    con.commit()
    con.close()
    return ThreadingHTTPServer((host, port), Handler)


if __name__ == "__main__":
    at = serve(int(os.environ.get("PORT", "8090")), os.environ.get("HOST", "127.0.0.1"))
    print(f"First yes is on http://{at.server_address[0]}:{at.server_address[1]}")
    at.serve_forever()
