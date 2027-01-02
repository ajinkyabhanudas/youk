"""Find faults that live in your product now, each with a test that fails because of it.

  0. hunt.py doctor --repo R --tests "python -m pytest -q {files}" [--setup ...]  check a clean copy builds and the tests behave, before you spend
  1. hunt.py start  --repo R --tests "python -m pytest -q {files}" [--starts 4 | --from FILE ...] [--agent "CMD {task}"]
  2. hunt.py take      believe nothing: run every test on a clean copy, twice, and keep what fails both times
  3. hunt.py again     run what was found on today's code: what has your team put right since, and in which commit?
  4. hunt.py rank      [--ask | --answers F] weigh each one: who does it hurt, and how much? Sorts found.md, worst first.
  5. hunt.py bar    --repo R --before DATE  learn, from the team's own fixes before DATE, which classes they escalate
  6. hunt.py list      write found.md; faults still open in a class the team escalates are flagged as clearing their bar

Code picks where to start, runs the tests and keeps the record. Any agent does the looking: --agent runs it, or hand it
the task files yourself. It gets plain files without history. Everything is kept in one folder (--dir, default ./hunt).
"""
import argparse
import concurrent.futures as cf
import datetime as dt
import hashlib
import json
import pathlib
import re
import shlex
import subprocess
import sys
import tempfile

HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "proof"))
import proof  # noqa: E402

AT = "_hunt"      # the folder for the tests, inside --at
# A proof that stops failing is strong: the code runs it and it passes. A proof that goes on failing is weak,
# because it may fail now for a reason that is not the fault — a field renamed, an import moved under it. These
# are the plain marks of that; a proof that fails only so is set aside, not counted as the fault living on.
DRIFT = re.compile(r"unexpected keyword argument|got multiple values|No module named|cannot import name|ImportError|ModuleNotFoundError|has no attribute|errors during collection|INTERNALERROR")


def head(repo, ref):
    return proof.git(repo, "rev-parse", "--verify", ref + "^{commit}").strip()


def copy(book, sha, into):
    """A clean copy of the code base, made ready to run."""
    proof.export(book["repo"], sha, into)
    if book.get("setup"):
        done = subprocess.run(book["setup"].replace("{repo}", shlex.quote(book["repo"])), shell=True, cwd=into, capture_output=True, text=True, errors="replace")
        if done.returncode:
            raise SystemExit(f"--setup failed on {sha[:10]}: {(done.stderr or done.stdout).strip()[-400:]}")
    return into


def picks(a, book):
    """Where a team last had to repair its product: the files of its latest fixes, newest first, none twice."""
    used, been = {s["why"] for s in book["starts"]}, {p for s in book["starts"] for p in s["files"]}
    rows = proof.git(a.repo, "log", "--first-parent", "--no-merges", f"-{a.look_back}", "--format=%H%x09%s", a.ref).splitlines()
    for sha, title in (r.split("\t", 1) for r in rows):
        if sha in used or not re.search(a.titles, title, re.I):
            continue
        files = [p for kind, p in proof.touched(a.repo, sha) if kind != "D" and p.endswith(proof.SOURCE) and not proof.TEST.search(p)]
        files = [p for p in files if proof.git(a.repo, "ls-tree", "--name-only", a.ref, "--", p).strip()]
        if set(files) - been:                         # something in it that no hunt started from yet
            been |= set(files)
            yield sha, files


def start(a, box):
    book = box.get("book", {"starts": [], "found": []})
    if "{files}" not in a.tests:
        raise SystemExit("--tests needs {files}: the command that runs one test file.")
    base = head(a.repo, a.ref)
    book.update(repo=str(pathlib.Path(a.repo).resolve()), ref=a.ref, tests=a.tests, at=a.at, setup=a.setup)
    if a.start_from:
        gone = [p for p in a.start_from if not proof.git(a.repo, "ls-tree", "--name-only", base, "--", p).strip()]
        if gone:
            raise SystemExit(f"not in {a.ref}: {', '.join(gone)}")
        chosen = [("asked for", a.start_from)]
    else:
        chosen = [got for got, _ in zip(picks(a, book), range(a.starts))]
    if not chosen:
        raise SystemExit("no fix to start from that was not used before: widen --look-back or --titles, or name files with --from.")
    known = [f"- {f['path']}: {f['say']}" for f in book["found"] if not f.get("gone")]
    new = []
    for why, files in chosen:
        name = f"{len(book['starts']) + 1:03}-{base[:8]}"
        work = box.dir.resolve() / "work" / name
        copy(book, base, work / "code")
        (work / "out").mkdir()
        tests = work / "code" / a.at / AT
        tests.mkdir(parents=True)
        if (tests.parent / "__init__.py").exists():
            (tests / "__init__.py").touch()
        run = a.tests.replace("{files}", f"{a.at}/{AT}/{a.named}")
        (work / "task.md").write_text(f"""{(HERE / 'hunter.md').read_text()}
## Where things are

- Start from: {', '.join(files)}
- The code base, as plain files: {work}/code/ . Read and search all of it. Do not change its files; put your own tests in {a.at}/{AT}/ there.
- Run a test, from inside {work}/code: {run}
- Keep a proof by copying it to {work}/out/ . One fault, one file, which must run alone: no helper of yours beside it. Name it {a.named}. Its FIRST line is a comment: path/in/the/code/base:LINE: what goes wrong, when, and what to do, in one to three sentences on this one line. At most five files, none if nothing broke.
- Open nothing else: no other folders, no history, no web, nothing to install. No test may reach a real outside service.
- When you are done, and only then, write {work}/out/DONE with one line: how many places you tried and how many you kept.
""" + ("\n## Known already, do not report again\n\n" + "\n".join(known) + "\n" if known else ""))
        s = {"id": name, "base": base, "why": why, "files": files, "day": dt.date.today().isoformat(), "state": "open"}
        book["starts"].append(s)
        new.append((s, work))
        print(f"{name}  {', '.join(files[:4])}{' ...' if len(files) > 4 else ''}\n  {work / 'task.md'}")
    box.put("book", book)
    if a.agent:
        def go(one):
            command = a.agent.replace("{task}", shlex.quote(str(one[1] / "task.md")))
            return one[0]["id"], subprocess.run(command, shell=True, cwd=one[1] / "code", stdout=open(one[1] / "agent.log", "w"), stderr=subprocess.STDOUT).returncode
        with cf.ThreadPoolExecutor(a.jobs) as pool:
            for name, code in pool.map(go, new):
                print(f"{name}: the agent ended with {code}")
        return take(a, box)
    print("Give each task file to an agent. Then: hunt.py take")


def doctor(a, box):
    """Preflight, before any agent runs: can a clean copy be prepared, and does --tests mean what hunt
    needs (exit 0 is a pass, exit 1 is a failed test)? A broken harness or a missing database shows up
    here in seconds, with a fix, instead of after a hunt has spent its agents."""
    if "{files}" not in a.tests:
        raise SystemExit("--tests needs {files}: the command that runs one test file.")
    repo = str(pathlib.Path(a.repo).resolve())
    base = head(repo, a.ref)
    with tempfile.TemporaryDirectory(prefix="hunt-doctor-") as tmp:
        tree = pathlib.Path(tmp) / "code"
        proof.export(repo, base, tree)
        if a.setup:
            done = subprocess.run(a.setup.replace("{repo}", shlex.quote(repo)), shell=True, cwd=tree, capture_output=True, text=True, errors="replace")
            if done.returncode:
                print("setup: FAILED")
                print(f"  {(done.stderr or done.stdout).strip()[-400:]}")
                print("  fix: make --setup a command that prepares a clean copy (install dependencies, point the tests at a database), or run where those already work.")
                return 1
            print("ok   setup ran on a clean copy")
        else:
            print("ok   no --setup given (the clean copy is used as is)")

        d = tree / a.at / AT
        d.mkdir(parents=True, exist_ok=True)
        if (d.parent / "__init__.py").exists():
            (d / "__init__.py").touch()

        def probe(name, body):
            f = d / name
            f.write_text(body)
            cmd = a.tests.replace("{files}", shlex.quote(f"{a.at}/{AT}/{name}"))
            try:
                done = subprocess.run(cmd, shell=True, cwd=tree, capture_output=True, timeout=a.limit)
                out = (done.stdout + done.stderr).decode(errors="replace")
                return done.returncode, out
            except subprocess.TimeoutExpired:
                return None, ""
            finally:
                f.unlink(missing_ok=True)

        if not a.named.endswith(".py"):
            code, out = probe("youk_doctor_probe", "")   # we cannot author a test in an unknown language; just see the runner start
            if code == 127 or code is None:
                print("test command: NOT FOUND" if code == 127 else f"test command: DID NOT FINISH in {a.limit}s")
                print("  fix: install the test runner in the prepared copy (that is what --setup is for), or raise --limit.")
                return 1
            print("ok   the test command runs (the runner is installed)")
            print(f"\nA clean copy builds and the runner starts. The exit-code contract was not probed for {a.named} (not Python):")
            print("make sure exit 0 means a pass and exit 1 means a failed test. Then: make hunt REPO=...")
            return 0

        cp, op = probe(a.named.replace("NAME", "youk_ok"), "def test_youk_ok():\n    assert True\n")
        cf_, of = probe(a.named.replace("NAME", "youk_bad"), "def test_youk_bad():\n    assert False\n")
        if cp == 127:
            print("test command: NOT FOUND")
            print(f"  the shell could not run: {a.tests}")
            print("  fix: install the test runner in the prepared copy (that is what --setup is for).")
            return 1
        if cp is None or cf_ is None:
            print(f"test command: DID NOT FINISH in {a.limit}s")
            print("  fix: raise --limit, or make sure the suite does not wait on a service that is not there.")
            return 1
        if cp == 1 and DRIFT.search(op):
            print("test command: COULD NOT COLLECT")
            print(f"  a trivial test would not even run: {op.strip()[-300:]}")
            print("  fix: a dependency or the environment is missing; prepare it with --setup.")
            return 1
        print(f"{'ok  ' if cp == 0 else 'BAD '} a passing test exits 0 (got {cp})")
        print(f"{'ok  ' if cf_ == 1 else 'BAD '} a failing test exits 1 (got {cf_})")
        if not (cp == 0 and cf_ == 1):
            print("\nhunt needs exit 0 to mean a pass and exit 1 to mean a failed test.")
            print('  fix: wrap --tests so it returns those codes (for pytest: "python -m pytest -q {files}").')
            return 1
        print("\nready: a clean copy builds and the test command means what hunt needs. Now: make hunt REPO=...")
        return 0


class Runner:
    """Runs one test on plain copies of the code base, one copy a commit."""
    def __init__(self, book, tmp, limit):
        self.book, self.tmp, self.limit, self.trees = book, pathlib.Path(tmp).resolve(), limit, {}

    def fails(self, sha, name, text):
        """True: it ran and failed. False: it passes. None: it did not get as far as an answer."""
        if sha not in self.trees:
            self.trees[sha] = copy(self.book, sha, self.tmp / f"t{len(self.trees)}")
        to = self.trees[sha] / self.book["at"] / AT / name
        to.parent.mkdir(parents=True, exist_ok=True)
        if (to.parent.parent / "__init__.py").exists():
            (to.parent / "__init__.py").touch()
        to.write_text(text)
        command = self.book["tests"].replace("{files}", shlex.quote(f"{self.book['at']}/{AT}/{name}"))
        try:
            done = subprocess.run(command, shell=True, cwd=self.trees[sha], capture_output=True, timeout=self.limit)
            code, out = done.returncode, (done.stdout + done.stderr).decode(errors="replace")
        except subprocess.TimeoutExpired:
            code, out = None, ""
        finally:
            to.unlink()
        if code == 1 and DRIFT.search(out):      # it failed, but the code base moved under the test, so this is not the fault
            return None
        return {0: False, 1: True}.get(code)


def tried(a, box, book, s):
    """Every test one hunter left, on a clean copy of its own: [(file, text, claim, why not)]"""
    out, rows = box.dir / "work" / s["id"] / "out", []
    with tempfile.TemporaryDirectory(prefix="hunt-") as tmp:
        run = Runner(book, tmp, a.limit)
        for f in sorted(p for p in out.iterdir() if p.is_file() and p.name != "DONE"):
            text = f.read_text()
            claim = proof.CLAIM.match(text.split("\n")[0])
            seen = [run.fails(s["base"], f.name, text) for _ in range(2)] if claim else []
            why = "its first line does not say path:line: what goes wrong" if not claim else "it could not run" if None in seen else "it does not fail every time" if not all(seen) else None
            rows.append((f, text, claim, why))
    return rows


def take(a, box):
    book = box.get("book")
    ready = []
    for s in (s for s in book["starts"] if s["state"] == "open"):
        if (box.dir / "work" / s["id"] / "out" / "DONE").exists():
            ready.append(s)
        else:
            print(f"{s['id']}: not finished. An unfinished hunt is not a clean one.")
    kept = dropped = 0
    with cf.ThreadPoolExecutor(a.jobs) as pool:
        for s, rows in zip(ready, pool.map(lambda s: tried(a, box, book, s), ready)):
            for f, text, claim, why in rows:
                if why:
                    dropped += 1
                    print(f"  dropped {s['id']}/{f.name}: {why}.")
                    continue
                id_ = hashlib.sha256((s["id"] + f.name).encode()).hexdigest()[:8]
                near = next((x["id"] for x in book["found"] if x["path"] == claim[1] and abs(x["line"] - int(claim[2])) <= proof.NEAR), None)
                (box.dir / "tests").mkdir(exist_ok=True)
                (box.dir / "tests" / f"{id_}-{f.name}").write_text(text)
                book["found"].append({"id": id_, "start": s["id"], "base": s["base"], "day": s["day"], "path": claim[1], "line": int(claim[2]), "say": claim[3].strip(), "test": f.name, **({"near": near} if near else {})})
                kept += 1
            s["state"] = "taken"
            box.put("book", book)
    print(f"{kept} faults kept, each with a test that failed twice on a clean copy. {dropped} dropped.")
    show(a, box)


def again(a, box):
    """The only judge nobody can argue with: did the team put it right?"""
    book = box.get("book")
    now = head(book["repo"], a.ref or book["ref"])
    left = [f for f in book["found"] if not f.get("gone")]
    if left and all(f["base"] == now for f in left):
        raise SystemExit(f"{now[:10]} is the very code these were found on, so nothing can have changed. Name newer code with --ref.")

    def look(some):                                   # one worker, with copies of its own
        with tempfile.TemporaryDirectory(prefix="hunt-") as tmp:
            run = Runner(book, tmp, a.limit)
            for f in some:
                text = (box.dir / "tests" / f"{f['id']}-{f['test']}").read_text()
                state = run.fails(now, f["test"], text)
                f["stale"] = state is None
                if state is not False:
                    continue
                path = proof.git(book["repo"], "rev-list", "--first-parent", "--reverse", f"{f['base']}..{now}").split()
                if f["base"] == now or not path:
                    raise SystemExit(f"{f['id']}: passes on the very code it failed on. It is not a steady test; look at it by hand.")
                lo, hi = -1, len(path) - 1
                while hi - lo > 1:
                    mid = (lo + hi) // 2
                    lo, hi = (lo, mid) if run.fails(path[mid], f["test"], text) is False else (mid, hi)
                sha, day, title = proof.git(book["repo"], "show", "-s", "--format=%H%x09%cs%x09%s", path[hi]).strip().split("\t", 2)
                f["gone"] = {"commit": sha, "day": day, "title": title}
                print(f"put right: {f['path']}: {f['say'][:90]}\n  {sha[:10]} {day} {title}")

    with cf.ThreadPoolExecutor(a.jobs) as pool:
        list(pool.map(look, [left[i::a.jobs] for i in range(a.jobs)]))
    box.put("book", book)
    gone, stale = sum("gone" in f for f in book["found"]), sum(f.get("stale", False) for f in left)
    print(f"{len(book['found'])} found in all. {gone} put right since (a repair we can point to), {len(book['found']) - gone - stale} not shown fixed, {stale} whose test no longer fits the code.")
    show(a, box)


# ---- rank: which of the faults is worth a team's time, and why

# A true fault is not the same as one worth fixing: on one ticketing platform only about half were. Finding a fault is code's
# work; weighing it is a judgement, so a judge (a person or a model) answers a few narrow questions, each one
# checkable, and the code turns the answers into a tier with a plain reason. No black-box number.
LOSS = ("money", "access", "data", "integrity", "none")
TIERS = ["act now", "look", "later"]
MONEY_WORDS = re.compile(r"\b(secret|password|token|auth|login|refund|payment|pay|price|money|charge|invoice|voucher|gift ?card|order|personal data|privacy|leak|expose|access|permission|delete|cancel)\b", re.I)


def where(path, public, staff):
    """A first guess, from the path alone, at who reaches this code. The team should correct it with --public/--staff."""
    low = path.lower()
    if any(w in low for w in staff):
        return "staff"
    if any(w in low for w in public):
        return "public"
    return "?"


# ---- the team's own bar: learn, from how they behave, which classes of fault they treat as unignorable,
#      then surface only our still-open faults that clear it. One taxonomy for their commits and our faults.

CATS = {
    "security":  r"\[security\]|\bcve-|ghsa|vuln|xss|csrf|ssrf|injection|sanitiz|bypass|fixation|privilege|disclos|enumerat|\bleak|expose",
    "access":    r"permission|\baccess\b|\bauth|\blogin|logout|\bsso\b|oauth|\btoken|\bsession|password|2fa|\bscope\b|isolation|tenant",
    "integrity": r"validat|integrity|corrupt|overwrit|duplicat|inconsist|\brace\b|\bstale\b|mismatch|wrong|incorrect",
    "data":      r"\bdata\b|\bexport|shredder|gdpr|deanonym|backup|migrat|\blost\b",
    "crash":     r"crash|\b500\b|traceback|\bexception|infinite|timeout|zerodivision|deadlock|\bhang",
    "money":     r"refund|payment|\bpay\b|\bprice|invoice|voucher|gift ?card|\btax\b|\bvat\b|discount|charge|billing|payout|\bfee",
    "perf":      r"performance|\bslow|inefficient|\bquery\b|memory|optimi",
    "ui":        r"\btypo|label|translat|\bcss\b|layout|\bdisplay|tooltip|spacing|\bicon",
}
CATS = {k: re.compile(v, re.I) for k, v in CATS.items()}
# The floor under the team's own bar. A team's record tells you what they escalate; it cannot tell you about a
# class they have never had to face. Some faults are holes whoever ships them, so these classes are surfaced when
# ranking calls them real, even where the learned bar has no such class. The team that has never shipped a security
# release is the one most likely to be missing one.
FLOOR = {"security"}
# The floor widens with the space the product lives in. security is a hole in any product; money and integrity
# are holes in one that moves money; data (confidentiality) is a hole in one that holds health records. A domain
# is inferred from the repo, not hand-set, so the team that would never think to configure it still gets the
# right floor. The marks are what reveal the domain in dependency manifests and in the shape of the tree.
DOMAINS = {
    "finance":  {"floor": {"security", "money", "integrity"}, "marks": re.compile(r"stripe|braintree|paypal|adyen|\bsquare\b|plaid|\bledger\b|double.?entry|payout|settlement|reconcil|accounting|\bbanking\b|fintech", re.I)},
    "health":   {"floor": {"security", "data"},               "marks": re.compile(r"\bfhir\b|\bhl7\b|dicom|openmrs|hapi.?fhir|pydicom|\bphi\b|\behr\b|\bemr\b|patient|clinical|diagnos|medication", re.I)},
    "commerce": {"floor": {"security", "money"},              "marks": re.compile(r"\boscar\b|saleor|\bspree\b|medusa|woocommerce|shopify|\bcart\b|checkout|catalogue|voucher|basket|storefront|\border\b", re.I)},
}


def sniff_domain(repo):
    """Infer the product's space from the repo itself: dependency manifests and the shape of the tree. Returns the
    domain, the floor classes it implies, and the marks that gave it away. Falls back to a security-only floor."""
    files = subprocess.run(["git", "-C", repo, "ls-tree", "-r", "--name-only", "HEAD"], capture_output=True, text=True).stdout
    text = files
    for name in ("requirements.txt", "pyproject.toml", "setup.py", "setup.cfg", "package.json", "Gemfile", "composer.json", "go.mod", "requirements/base.txt"):
        if re.search(rf"(^|/){re.escape(name)}$", files, re.M):
            text += subprocess.run(["git", "-C", repo, "show", f"HEAD:{name}"], capture_output=True, text=True).stdout
    scored = {d: len(set(m.lower() for m in v["marks"].findall(text))) for d, v in DOMAINS.items()}
    best = max(scored, key=scored.get)
    if scored[best] >= 2:                 # two independent signals before we widen the floor beyond security
        hits = sorted(set(m.lower() for m in DOMAINS[best]["marks"].findall(text)))[:8]
        return best, DOMAINS[best]["floor"], hits
    return "general", set(FLOOR), []


def categorize(text):
    return [c for c, rx in CATS.items() if rx.search(text or "")]


def fault_classes(f):
    """The classes a fault belongs to, by mechanism. Prefer the judge's own label from rank; fall back to the
    fault's words and its loss. A keyword read of prose under-sees mechanism, so the judge's `class` wins when present."""
    r = f.get("rank") or {}
    if r.get("class") in CATS:
        return [r["class"]]
    cats = set(categorize(f.get("say", "")))
    if r.get("loss") in ("money", "access", "data", "integrity"):
        cats.add(r["loss"])
    return sorted(cats)


def learn_bar(repo, before, fixes, marks, min_esc):
    """Train on the team's fixes strictly BEFORE `before` (the holdout boundary): nothing after it is read, so we
    never learn from the very fixes we test against. A class clears their bar if they escalated it (a security
    release, a CVE, an out-of-band hotfix) at least `min_esc` times."""
    out = subprocess.run(["git", "-C", repo, "log", f"--until={before}", "--pretty=%s"],
                         capture_output=True, text=True).stdout
    fixes, marks = re.compile(fixes, re.I), re.compile(marks, re.I)
    prof = {c: [0, 0] for c in CATS}
    for s in out.splitlines():
        esc = bool(marks.search(s))
        if not (fixes.search(s) or esc):   # a fix, or an escalation marker on its own (a GHSA/CVE merge counts)
            continue
        cats = categorize(s)
        if esc and "security" not in cats:  # a CVE/GHSA/security release is a security escalation even with no category word
            cats = cats + ["security"]
        for c in cats:
            prof[c][0] += 1
            prof[c][1] += esc
    escalated = sorted(c for c, (_, e) in prof.items() if e >= min_esc)
    return {"repo": repo, "before": before, "min_esc": min_esc,
            "escalated": escalated, "profile": {c: v for c, v in prof.items() if v[0]}}


def bar(a, box):
    b = learn_bar(a.repo, a.before, a.fixes, a.marks, a.min_esc)
    if a.domain and a.domain in DOMAINS:
        domain, floorset, hits = a.domain, DOMAINS[a.domain]["floor"], ["set by hand"]
    elif a.domain == "general":
        domain, floorset, hits = "general", set(FLOOR), ["set by hand"]
    else:
        domain, floorset, hits = sniff_domain(a.repo)
    b.update(domain=domain, floor=sorted(floorset), domain_evidence=hits)
    box.put("bar", b)
    print(f"Trained on {a.repo} fixes before {a.before} (nothing after it was read).")
    print(f"{'class':10} {'fixes':>6} {'escalated':>10}")
    for c, (fx, es) in sorted(b["profile"].items(), key=lambda kv: -kv[1][1]):
        print(f"{c:10} {fx:6} {es:10}")
    print(f"\nTheir own bar (classes they escalate >= {a.min_esc} times): {', '.join(b['escalated']) or '(none found)'}")
    print(f"Space: {domain}{' (' + ', '.join(hits) + ')' if hits else ''}. Floor, surfaced whatever their pattern: {', '.join(b['floor'])}.")
    print("Now run rank, then list: open faults in a bar class are marked as clearing their bar; open faults in a floor class are marked whatever their pattern.")


def rank_questions(book, a):
    out = []
    for f in book["found"]:
        f["where"] = where(f["path"], a.public, a.staff)
        f["loss_hint"] = "maybe business" if MONEY_WORDS.search(f["say"]) else "maybe other"
        out.append({"id": f["id"], "ask": (
            "You weigh faults for the team that owns this product. For the fault below, answer three narrow questions. "
            "Be strict and literal.\n"
            "- reach: in the product's DEFAULT settings, can someone who is NOT staff or an admin cause this? true/false.\n"
            "- on: is the affected feature usable WITHOUT switching on a non-default setting or flag? true/false.\n"
            "- loss: if it happens, what does a person lose? one of money, access, data, integrity (of an order or record), or none (a recoverable error, wrong label, or log noise).\n"
            "- class: which one kind of fault is this, by mechanism, not surface? one of " + ", ".join(CATS) + "."
        ), "text": f"{f['path']}:{f['line']}\n{f['say']}"})
    return out


def tier(f):
    r = f.get("rank")
    if not r:
        return "later"
    real = r.get("loss") in LOSS[:4]
    reach, on = r.get("reach") is True, r.get("on") is True
    if real and reach and on:
        return "act now"
    if (real and not (reach and on)) or (not real and reach):
        return "look"
    return "later"


def rank(a, box):
    book = box.get("book")
    if not book["found"]:
        raise SystemExit("nothing to rank yet: run take first.")
    q = rank_questions(book, a)
    if a.answers:
        got = {x["id"]: x for x in json.loads(pathlib.Path(a.answers).read_text())}
        miss = [x["id"] for x in q if x["id"] not in got]
        if miss:
            raise SystemExit(f"no answer for {len(miss)} faults ({', '.join(miss[:4])}...). An unweighed fault is not a low one.")
        for f in book["found"]:
            g = got[f["id"]]
            f["rank"] = {"reach": g.get("reach"), "on": g.get("on"), "loss": g.get("loss") if g.get("loss") in LOSS else "none", "why": (g.get("why") or "").strip(), "class": g.get("class") if g.get("class") in CATS else None}
    elif a.ask:
        sys.path.insert(0, str(HERE.parent / "bets"))
        import model
        for f, x in zip(book["found"], q):
            g = model.ask_json(f'{x["ask"]}\nAnswer with JSON: {{"reach": true or false, "on": true or false, "loss": "money|access|data|integrity|none", "class": "{"|".join(CATS)}", "why": "one sentence"}}\n\n{x["text"]}')
            f["rank"] = {"reach": g.get("reach") is True, "on": g.get("on") is True, "loss": g.get("loss") if g.get("loss") in LOSS else "none", "why": (g.get("why") or "").strip(), "class": g.get("class") if g.get("class") in CATS else None}
    else:
        pathlib.Path(a.out).write_text(json.dumps([{**x, "answer": {"reach": None, "on": None, "loss": "|".join(LOSS), "class": "|".join(CATS), "why": ""}} for x in q], indent=1, ensure_ascii=False))
        print(f'{len(q)} faults to weigh in {a.out}. Answer each with {{"id", "reach": true/false, "on": true/false, "loss": one of {LOSS}, "why"}} and pass it back with --answers. Or use --ask to put them to the model in YOUK_URL.')
        return
    box.put("book", book)
    show(a, box)


def show(a, box):
    book = box.get("book")
    ranked = any(f.get("rank") for f in book["found"])
    b = box.get("bar", {})
    onbar = set(b.get("escalated", []))
    rows = ["# Faults found", "", "Each has a test in `tests/` that fails because of it." + ("" if ranked else " Most are true; not all will be worth your time: that is your call."), ""]
    live = [f for f in book["found"] if not f.get("gone") and not f.get("stale")]
    who = pathlib.Path(b["repo"]).name if b.get("repo") else None
    # clears their bar = in a class they escalate AND (once ranked) our own judge says it has real impact, not a "later".
    over = {f["id"] for f in live if onbar and (set(fault_classes(f)) & onbar) and (not ranked or tier(f) != "later")}
    # the floor: a real fault in a floor class is surfaced even if the team's bar never learned that class. The floor
    # widens with the product's space (set by bar's domain discovery); with no bar run, it is security alone.
    floorset = set(b.get("floor") or FLOOR)
    floor = {f["id"] for f in live if (set(fault_classes(f)) & floorset) and (not ranked or tier(f) != "later")} - over
    if ranked and live:
        order = {t: i for i, t in enumerate(TIERS)}
        live.sort(key=lambda f: (order[tier(f)], LOSS.index(f["rank"].get("loss", "none")) if f.get("rank") else 9))
        rows += ["Sorted by who it hurts, from a judge's answers to narrow questions. Read the top first.", ""]
    if over:
        rows += [f"> **{len(over)} of these clear {who}'s own bar and are still open.** From their history before {b['before']}, "
                 f"{who} ships security releases for: {', '.join(sorted(onbar))}. Each fault below tagged ⚑ is in one of those classes "
                 f"and unfixed: the team's own record says this is unignorable, so start here. Whether to raise it with them is a human's call, not the tool's.", ""]
    if floor:
        whose = f"{who}'s" if who else "the team's"
        fcats = sorted({c for f in live if f["id"] in floor for c in set(fault_classes(f)) & floorset})
        space = b.get("domain")
        rows += [f"> **{len(floor)} more {'is a fault' if len(floor) == 1 else 'are faults'} in a class that is a hole whoever ships it ({', '.join(fcats)}), flagged (⚑!) whether or not it is {whose} pattern.** "
                 f"{'For a ' + space + ' product, ' if space and space != 'general' else ''}a record can only tell you what a team escalates, not what they have never faced. Raising it is still a human's call.", ""]
    buckets = [(f"{t.upper()}", [f for f in live if tier(f) == t]) for t in TIERS] if ranked else [("Not shown fixed — the test still fails, which is weaker than a repair we can point to", live)]
    buckets += [("Their test no longer fits the code — a rename or a move, not a repair; look by hand", [f for f in book["found"] if f.get("stale") and not f.get("gone")]), ("Put right since (the team fixed it themselves — strong sign it mattered)", [f for f in book["found"] if f.get("gone")])]
    for title, some in buckets:
        if some:
            rows += [f"## {title} ({len(some)})", ""]
            for f in some:
                r = f.get("rank")
                tag = f" — _{r['loss']}; {r['why']}_ (reaches non-staff: {r['reach']}, on by default: {r['on']}, path looks {f.get('where')})" if r else ""
                flag = (f" ⚑ _clears {who}'s bar ({', '.join(sorted(set(fault_classes(f)) & onbar))})_" if f["id"] in over
                        else f" ⚑! _{', '.join(sorted(set(fault_classes(f)) & floorset))}, reaches users: flagged whatever the team's pattern_" if f["id"] in floor else "")
                rows.append(f"- **{f['path']}:{f['line']}**{flag} {f['say']}{tag}  \n  `tests/{f['id']}-{f['test']}`, found {f['day']} on {f['base'][:8]}" + (f". Perhaps the same as {f['near']}" if f.get("near") else "") + (f". Put right {f['gone']['day']} by {f['gone']['commit'][:10]}, {f['gone']['title']}" if f.get("gone") else ""))
            rows.append("")
    unfinished = [s["id"] for s in book["starts"] if s["state"] == "open"]
    if unfinished:
        rows += [f"Not finished: {', '.join(unfinished)}. Nothing is known about these.", ""]
    (box.dir / "found.md").write_text("\n".join(rows))
    if ranked:
        print("  ".join(f"{t}: {sum(tier(f) == t for f in live)}" for t in TIERS))
    if over:
        print(f"clears {who}'s own bar and still open: {len(over)}")
    if floor:
        print(f"a hole whatever their pattern (floor{': ' + b.get('domain') if b.get('domain') else ''}): {len(floor)}")
    print(box.dir / "found.md")


def main(argv=None):
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("--dir", default="hunt")
    s = p.add_subparsers(dest="step", required=True)
    x = s.add_parser("start")
    x.add_argument("--repo", required=True)
    x.add_argument("--ref", default="HEAD")
    x.add_argument("--tests", required=True, help="runs one test file: {files} is its path. Exit code 1 must mean that a test failed")
    x.add_argument("--setup", help="makes a clean copy ready to run, from inside it: {repo} is your checkout. For instance: ln -s {repo}/node_modules node_modules")
    x.add_argument("--named", default="test_NAME.py", help="how your test files are named, for instance NAME.test.ts")
    x.add_argument("--at", default="tests", help="where the product keeps its tests")
    x.add_argument("--starts", type=int, default=4, help="how many places to start from")
    x.add_argument("--from", dest="start_from", nargs="+", metavar="FILE", help="start from these files instead of the latest fixes")
    x.add_argument("--titles", default=r"^(fix|hotfix|bug ?fix|stop|correct)\b", help="how your team begins the title of a fix")
    x.add_argument("--look-back", type=int, default=2000, help="how many changes to look through for fixes")
    x.add_argument("--agent", help="runs your agent on one task: {task} is the file to read")
    x.set_defaults(func=start)
    for name, func in (("take", take), ("again", again), ("list", show), ("rank", rank), ("bar", bar)):
        s.add_parser(name).set_defaults(func=func)
    bp = s.choices["bar"]
    bp.add_argument("--repo", required=True, help="a clone of the team's repository, with history")
    bp.add_argument("--before", required=True, metavar="YYYY-MM-DD", help="the holdout boundary: learn only from fixes before this (usually the date you started the hunt)")
    bp.add_argument("--fixes", default=r"fix|hotfix|\[security\]|resolve|correct|prevent|harden", help="what marks a commit as a fix, anywhere in its title")
    bp.add_argument("--marks", default=r"\[security\]|\bcve-|ghsa|hotfix|out.?of.?band", help="what marks a fix the team escalated (a security release, a CVE, an out-of-band fix)")
    bp.add_argument("--min-esc", dest="min_esc", type=int, default=3, help="how many escalations make a class part of their bar")
    bp.add_argument("--domain", choices=[*DOMAINS, "general"], help="force the product's space instead of inferring it: widens the floor (finance adds money and integrity, health adds data)")
    s.choices["again"].add_argument("--ref", help="default: the one given to start")
    r = s.choices["rank"]
    r.add_argument("out", nargs="?", default="weigh.json", help="where the questions are written")
    r.add_argument("--ask", action="store_true", help="put the questions to the model set in YOUK_URL")
    r.add_argument("--answers", help="a file of answers to read back")
    r.add_argument("--public", nargs="+", default=["presale", "public", "frontend", "storefront", "shop", "/api/", "webhook"], help="path marks of code an ordinary user reaches (a guess to correct)")
    r.add_argument("--staff", nargs="+", default=["control", "admin", "backend", "management", "dashboard", "/cli", "internal"], help="path marks of staff-only code")
    doc = s.add_parser("doctor")
    doc.add_argument("--repo", required=True, help="the checkout you mean to hunt")
    doc.add_argument("--tests", required=True, help="how you run one test file: {files} is its path")
    doc.add_argument("--setup", help="how a clean copy is made ready to run, from inside it: {repo} is your checkout")
    doc.add_argument("--at", default="tests", help="where the product keeps its tests")
    doc.add_argument("--named", default="test_NAME.py", help="how your test files are named, for instance NAME.test.ts")
    doc.add_argument("--ref", default="HEAD", help="the code to check, default HEAD")
    doc.set_defaults(func=doctor)
    for name in ("start", "take", "again", "doctor"):
        s.choices[name].add_argument("--limit", type=int, default=300, help="seconds for one test")
    for name in ("start", "take", "again"):
        s.choices[name].add_argument("--jobs", type=int, default=2, help="how many at the same time")
    a = p.parse_args(argv)
    return a.func(a, proof.Box(a.dir)) or 0


if __name__ == "__main__":
    sys.exit(main())
