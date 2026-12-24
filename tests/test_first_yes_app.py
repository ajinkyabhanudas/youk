"""First yes as a web app: seller, client and model, over real HTTP with a stand-in model."""
import importlib
import json
import sys
import threading
import time
import urllib.error
import urllib.request
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

import pytest

APP = Path(__file__).resolve().parent.parent / "next" / "first-yes" / "app"
PAGE = "<!DOCTYPE html><html><head></head><body><p>v</p></body></html>\n===\n"
FIRST = PAGE + json.dumps({"title": "Diary", "chose": [{"decided": "No approval", "instead": "You approve"}]})


class Model(BaseHTTPRequestHandler):
    reply, cut, wait, seen = FIRST, False, 0, []

    def log_message(self, *a):
        pass

    def do_POST(self):
        body = json.loads(self.rfile.read(int(self.headers["content-length"])))
        Model.seen.append((self.path, dict(self.headers), body))
        time.sleep(Model.wait)
        if self.path.endswith("/messages"):
            out = {"content": [{"type": "text", "text": Model.reply}], "stop_reason": "max_tokens" if Model.cut else "end_turn"}
        else:
            out = {"choices": [{"message": {"content": Model.reply}, "finish_reason": "length" if Model.cut else "stop"}]}
        data = json.dumps(out).encode()
        self.send_response(200)
        self.send_header("content-length", str(len(data)))
        self.end_headers()
        self.wfile.write(data)


def start(server):
    threading.Thread(target=server.serve_forever, daemon=True).start()
    return f"http://127.0.0.1:{server.server_address[1]}"


@pytest.fixture
def site(tmp_path, monkeypatch):
    Model.reply, Model.cut, Model.wait, Model.seen = FIRST, False, 0, []
    fake = ThreadingHTTPServer(("127.0.0.1", 0), Model)
    for k, v in {"FY_URL": start(fake), "FY_MODEL": "m", "FY_KEY": "k", "FY_API": "openai", "FY_DB": str(tmp_path / "t.db"),
                 "no_proxy": "127.0.0.1"}.items():
        monkeypatch.setenv(k, v)
    monkeypatch.syspath_prepend(str(APP))
    for name in ("server", "model"):
        sys.modules.pop(name, None)
    app = importlib.import_module("server")
    web = app.serve()
    yield start(web), app
    web.shutdown()
    fake.shutdown()
    for name in ("server", "model"):
        sys.modules.pop(name, None)


class Person:
    def __init__(self, base, cookie=None):
        self.base = base
        self.cookie = cookie
        if cookie is None:
            with urllib.request.urlopen(base + "/") as r:
                self.cookie = r.headers["set-cookie"].split(";")[0]

    def go(self, path, body=None, kind="application/json"):
        data = None if body is None else json.dumps(body).encode()
        try:
            with urllib.request.urlopen(urllib.request.Request(self.base + path, data, {"content-type": kind, "cookie": self.cookie})) as r:
                return r.status, json.load(r)
        except urllib.error.HTTPError as e:
            return e.code, json.load(e)

    def settled(self, path):
        for _ in range(200):
            code, d = self.go(path)
            if d["state"] in ("ready", "failed"):
                return d
            time.sleep(0.02)
        raise AssertionError("still busy")


SAID = "We run a salon and the paper diary is always wrong."


def made(base, price="1,800"):
    seller = Person(base)
    _, d = seller.go("/api/new", {"said": SAID, "price": price})
    job = f"/api/job/{d['id']}"
    return seller, job, seller.settled(job)


def test_from_words_to_yes(site):
    base, app = site
    seller, job, j = made(base)
    assert (j["title"], j["n"], j["opened"]) == ("Diary", 1, False)
    guest, c = Person(base, ""), f"/api/c/{j['link']}"
    guest.go(c + "/opened", {})
    assert seller.go(job)[1]["opened"]
    assert "said" not in guest.go(c)[1]

    Model.reply = PAGE + '{"did": "Added a phone button"}'
    assert guest.go(c + "/change", {"words": "They ring me", "where": "Book"})[0] == 200
    d = guest.settled(c)
    assert (d["n"], d["waiting"], d["left"]) == (2, 1, app.CLIENT_CHANGES - 1)
    assert "They pointed at, as data: Book" in Model.seen[-1][2]["messages"][0]["content"]
    assert guest.go(c + "/yes", {"name": "Ann", "total": 1800, "n": 2})[0] == 409, "no yes while a change has no price"

    d = seller.go(job + "/extra", {"change": d["changes"][0]["id"], "extra": "250"})[1]
    assert d["total"] == 2050
    assert guest.go(c + "/yes", {"name": "Ann", "total": 1800, "n": 2})[0] == 409, "no yes to an old price"
    assert guest.go(c + "/yes", {"name": "Ann", "total": 2050, "n": 2})[0] == 200
    for path, body in (("/price", {"price": 1}), ("/extra", {"change": 1, "extra": 9}), ("/change", {"words": "more"}), ("/lost", {"lost": 1})):
        assert seller.go(job + path, body)[0] == 409, "what was agreed stays as it was"
    assert guest.go(c + "/change", {"words": "more"})[0] == 409
    me = seller.go("/api/me")[1]
    assert me["extra"] == 250 and me["jobs"][0]["agreed_by"] == "Ann"


def test_currency_is_kept_as_typed(site):
    base, _ = site
    assert made(base, "£1,800")[2]["unit"] == "£"
    seller, job, _ = made(base, "")
    d = seller.go(job + "/price", {"price": "12 500 kr"})[1]
    assert (d["price"], d["unit"]) == (12500, "kr")


@pytest.mark.parametrize(("typed", "means"), [("1.800 €", 1800), ("1,800", 1800), ("1.800,50", 1800.5), ("1,234,567.8", 1234567.8), ("0.5", 0.5), (1800.5, 1800.5), (2050.0, 2050)])
def test_prices_from_any_country(site, typed, means):
    assert site[1].amount(typed) == means


def test_the_offer_reaches_the_model_and_never_the_client(site):
    base, _ = site
    seller = Person(base)
    _, d = seller.go("/api/new", {"said": SAID, "offer": "Three weeks, my floor is 900"})
    j = seller.settled(f"/api/job/{d['id']}")
    assert "my floor is 900" in Model.seen[-1][2]["messages"][0]["content"]
    assert "900" not in json.dumps(Person(base, "").go(f"/api/c/{j['link']}")[1])


def test_client_becomes_a_seller(site):
    base, _ = site
    seller, _, j = made(base)
    guest = Person(base)
    assert guest.go("/api/new", {"said": SAID, "from": j["link"]})[0] == 200
    assert seller.go("/api/me")[1]["brought"] == 1


def test_a_picked_choice_settles_itself(site):
    base, _ = site
    seller, job, _ = made(base)
    Model.reply = PAGE + '{"did": "You approve each one"}'
    seller.go(job + "/change", {"words": "Not this: No approval", "decided": "No approval"})
    assert seller.settled(job)["chose"] == []


def test_strangers_get_nothing(site):
    base, _ = site
    _, job, j = made(base)
    other = Person(base)
    assert other.go(job)[0] == 404
    assert other.go(job + "/price", {"price": 1})[0] == 404
    assert Person(base, "").go("/api/me")[0] == 401
    assert Person(base, "").go("/api/c/wrong")[0] == 404
    assert other.go("/api/new", {"said": SAID}, kind="text/plain")[0] == 415


def test_made_pages_are_boxed_in(site):
    base, _ = site
    _, _, j = made(base)
    with urllib.request.urlopen(f"{base}/v/{j['link']}/1") as r:
        policy, html = r.headers["content-security-policy"], r.read().decode()
    assert "sandbox allow-scripts;" in policy and "default-src 'none'" in policy and "same-origin" not in policy
    assert html.index("<head><script>") > 0


@pytest.mark.parametrize(("reply", "cut"), [("sorry, no", False), (FIRST, True)])
def test_a_bad_answer_changes_nothing(site, reply, cut):
    base, _ = site
    seller, job, _ = made(base)
    Model.reply, Model.cut = reply, cut
    seller.go(job + "/change", {"words": "make it blue"})
    d = seller.settled(job)
    assert (d["state"], d["n"], d["changes"]) == ("failed", 1, []) and d["error"]
    Model.reply, Model.cut = FIRST, False
    seller.go(job + "/change", {"words": "make it blue"})
    assert seller.settled(job)["n"] == 2


def test_limits(site, monkeypatch):
    base, app = site
    _, _, j = made(base)
    guest, c = Person(base, ""), f"/api/c/{j['link']}"
    monkeypatch.setattr(app, "CLIENT_CHANGES", 1)
    assert guest.go(c + "/change", {"words": "one"})[0] == 200
    guest.settled(c)
    assert guest.go(c + "/change", {"words": "two"})[0] == 429
    monkeypatch.setattr(app, "DAY_CALLS", 2)
    assert Person(base).go("/api/new", {"said": SAID})[0] == 429
    assert len(Model.seen) == 2


def test_one_change_at_a_time(site):
    base, _ = site
    seller, job, _ = made(base)
    Model.wait = 0.3
    assert seller.go(job + "/change", {"words": "first"})[0] == 200
    assert seller.go(job + "/change", {"words": "second"})[0] == 409
    assert seller.settled(job)["n"] == 2


def test_both_model_formats(site, monkeypatch):
    base, _ = site
    made(base)
    path, headers, _ = Model.seen[-1]
    assert path == "/chat/completions" and headers["Authorization"] == "Bearer k"
    monkeypatch.setenv("FY_API", "anthropic")
    assert made(base)[2]["state"] == "ready"
    path, headers, _ = Model.seen[-1]
    assert path == "/messages" and headers["X-Api-Key"] == "k"


def test_no_model_says_so(site, monkeypatch):
    base, _ = site
    monkeypatch.setenv("FY_URL", "")
    assert "FY_URL" in made(base)[2]["error"]


@pytest.mark.parametrize("body", [{"said": "short"}, {"said": SAID, "price": "free"}, {"said": SAID, "price": "9" * 12}, []])
def test_bad_input_is_refused_not_crashed(site, body):
    base, _ = site
    assert Person(base).go("/api/new", body)[0] == 400
