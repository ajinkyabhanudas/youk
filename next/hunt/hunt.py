"""Find faults that live in your product now, each with a test that fails because of it.

  1. hunt.py start  --repo R --tests "python -m pytest -q {files}" [--starts 4 | --from FILE ...] [--agent "CMD {task}"]
  2. hunt.py take      believe nothing: run every test on a clean copy, twice, and keep what fails both times
  3. hunt.py again     run what was found on today's code: what has your team put right since, and in which commit?
  4. hunt.py list      write found.md

Code picks where to start, runs the tests and keeps the record. Any agent does the looking: --agent runs it, or hand it
the task files yourself. It gets plain files without history. Everything is kept in one folder (--dir, default ./hunt).
"""
import argparse
import concurrent.futures as cf
import datetime as dt
import hashlib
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


def show(a, box):
    book = box.get("book")
    rows = ["# Faults found", "", "Each has a test in `tests/` that fails because of it. Most are true; not all will be worth your time: that is your call.", ""]
    for title, some in (("Not shown fixed — the test still fails, which is weaker than a repair we can point to", [f for f in book["found"] if not f.get("gone") and not f.get("stale")]), ("Their test no longer fits the code — a rename or a move, not a repair; look by hand", [f for f in book["found"] if f.get("stale") and not f.get("gone")]), ("Put right since", [f for f in book["found"] if f.get("gone")])):
        if some:
            rows += [f"## {title} ({len(some)})", ""]
            for f in some:
                rows.append(f"- **{f['path']}:{f['line']}** {f['say']}  \n  `tests/{f['id']}-{f['test']}`, found {f['day']} on {f['base'][:8]}" + (f". Perhaps the same as {f['near']}" if f.get("near") else "") + (f". Put right {f['gone']['day']} by {f['gone']['commit'][:10]}, {f['gone']['title']}" if f.get("gone") else ""))
            rows.append("")
    unfinished = [s["id"] for s in book["starts"] if s["state"] == "open"]
    if unfinished:
        rows += [f"Not finished: {', '.join(unfinished)}. Nothing is known about these.", ""]
    (box.dir / "found.md").write_text("\n".join(rows))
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
    for name, func in (("take", take), ("again", again), ("list", show)):
        s.add_parser(name).set_defaults(func=func)
    s.choices["again"].add_argument("--ref", help="default: the one given to start")
    for name in ("start", "take", "again"):
        s.choices[name].add_argument("--limit", type=int, default=300, help="seconds for one test")
        s.choices[name].add_argument("--jobs", type=int, default=2, help="how many at the same time")
    a = p.parse_args(argv)
    return a.func(a, proof.Box(a.dir)) or 0


if __name__ == "__main__":
    sys.exit(main())
