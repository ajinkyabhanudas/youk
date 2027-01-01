"""Turn a team's own past mistakes into checks that code runs. A model may write a guard; only code may admit it.

  python3 guards.py mine   --repo R --since 2026-06-01 --until 2026-09-30 --n 40 --out cases/     past fixes small enough to learn from
  python3 guards.py admit  --repo R --case cases/ab12cd34ef.json guards/name.py                    does it earn its place?
  python3 guards.py check  --repo R BASE [HEAD]                                                    run every admitted guard on a change; fails if one speaks
  python3 guards.py replay --repo R --since 2026-10-01 --until 2026-12-09 --out alarms.jsonl       what they would have said

A guard is one Python file:

  WHY = "what went wrong and what to do instead, one or two sentences"
  PATHS = ["*.py"]                      which files it reads
  NEEDS = ["timezone.now"]              it only runs on a file holding one of these; keeps it fast
  def check(path, text, tree):          tree is the parsed syntax tree of a Python file, otherwise None
      yield line_number

Standard library only. Any language can be guarded; only the guard itself is Python.
"""
import argparse
import ast
import collections
import fnmatch
import hashlib
import json
import multiprocessing
import random
import re
import signal
import subprocess
import sys
import warnings
from pathlib import Path

HERE = Path(__file__).resolve().parent
ALLOWED = {"re", "ast", "json", "collections", "itertools", "textwrap"}
BANNED = {"open", "exec", "eval", "compile", "__import__", "globals", "locals", "vars", "getattr", "setattr", "delattr", "input", "breakpoint", "memoryview"}
TEST = re.compile(r"(^|/)(tests?|__tests__|e2e|fixtures|cypress|playwright|snapshots?|__snapshots__|generated)(/|$)|(^|/)(test_|conftest)|[._](test|spec|stories|gen)\.|_test\.|\.min\.", re.I)
SOURCE = (".py", ".ts", ".tsx", ".js", ".jsx", ".rs", ".go", ".rb", ".java", ".kt", ".php")
MAX = 400_000


def git(repo, *args, data=None):
    done = subprocess.run(["git", "-C", str(repo), *args], capture_output=True, input=data)
    if done.returncode:
        sys.exit(f"git failed: {done.stderr.decode(errors='replace').strip()}")
    return done.stdout


# ---- a guard is somebody else's code, so read it before running it

def unsafe(source):
    """Why this guard may not run, or an empty string. It stops mistakes and shortcuts; review a guard like any other code."""
    try:
        tree = ast.parse(source)
    except SyntaxError as e:
        return f"does not parse: {e}"
    for n in ast.walk(tree):
        names = [a.name for a in n.names] if isinstance(n, ast.Import) else [n.module or ""] if isinstance(n, ast.ImportFrom) else []
        bad = [m for m in names if m.split(".")[0] not in ALLOWED]
        if bad:
            return f"line {n.lineno}: may not import {bad[0]}"
        if isinstance(n, ast.Name) and n.id in BANNED:
            return f"line {n.lineno}: may not use {n.id}"
        if isinstance(n, ast.Attribute) and n.attr.startswith("__"):
            return f"line {n.lineno}: may not use {n.attr}"
    return ""


class Guard:
    def __init__(self, path):
        self.name, source = Path(path).stem, Path(path).read_text()
        reason = unsafe(source)
        if reason:
            raise ValueError(f"{self.name}: {reason}")
        self.sha = hashlib.sha256(source.encode()).hexdigest()[:12]
        space = {"__name__": "guard"}
        exec(compile(source, str(path), "exec"), space)
        try:
            self.why, self.paths, self.needs, self.check = space["WHY"], list(space["PATHS"]), list(space["NEEDS"]), space["check"]
        except KeyError as e:
            raise ValueError(f"{self.name}: {e.args[0]} is missing") from None

    def reads(self, path, text):
        return any(fnmatch.fnmatch(path, p) for p in self.paths) and (not self.needs or any(n in text for n in self.needs))

    def finds(self, path, text, tree):
        """The flagged lines as text, so that code moving up or down does not look new."""
        lines = text.split("\n")
        return [(n, lines[n - 1].strip()) for n in sorted({int(n) for n in self.check(path, text, tree) or []}) if 0 < n <= len(lines)]


def parsed(path, text):
    if not path.endswith(".py"):
        return None
    try:
        with warnings.catch_warnings():
            warnings.simplefilter("ignore")
            return ast.parse(text)
    except (SyntaxError, ValueError, RecursionError):
        return None


class Slow(Exception):
    pass


def _late(*_):
    raise Slow("took over two seconds on one file")


def added(guard, path, old, new, trees=None):
    """What the change added that the guard looks for."""
    if not new or not guard.reads(path, new):
        return []
    trees = trees if trees is not None else {}
    for key, text in (("new", new), ("old", old)):
        if key not in trees:
            trees[key] = parsed(path, text or "")
    if path.endswith(".py") and trees["new"] is None:
        return []   # the file does not parse in this Python; saying nothing is recorded in `check`
    signal.signal(signal.SIGALRM, _late)
    signal.setitimer(signal.ITIMER_REAL, 2)
    try:
        now = guard.finds(path, new, trees["new"])
        if not now:
            return []
        before = collections.Counter(t for _, t in guard.finds(path, old, trees["old"])) if old and (trees["old"] or not path.endswith(".py")) else collections.Counter()
    finally:
        signal.setitimer(signal.ITIMER_REAL, 0)
    out = []
    for n, t in now:
        if before[t] > 0:
            before[t] -= 1
        else:
            out.append((n, t))
    return out


def not_moved(hits, files, blob):
    """Drop what only moved here from another file of the same change. files: [(path, old blob, new blob)]; a hit has path and text."""
    if not hits:
        return hits
    want, left = {h["text"] for h in hits}, collections.Counter()
    for path, old, new in files:
        if old:
            was = collections.Counter(line.strip() for line in blob(old).split("\n") if line.strip() in want)
            if was:
                now = collections.Counter(line.strip() for line in blob(new).split("\n") if line.strip() in was)
                left += was - now   # lines this change took out of that file
    out = []
    for h in hits:
        if left[h["text"]] > 0:
            left[h["text"]] -= 1
        else:
            out.append(h)
    return out


# ---- history

def changes(repo, since, until, last=None):
    """Commits in order, each with the source files it changed: (sha, day, title, [(path, old blob, new blob)])."""
    pick = [f"-{last}"] if last else []
    raw = git(repo, "log", "--first-parent", "--no-merges", "--no-renames", "--raw", "--no-abbrev", *pick, f"--since={since}T00:00:00Z", f"--until={until}T23:59:59Z", "--format=%x00%H%x09%cs%x09%s").decode(errors="replace")
    out = []
    for block in raw.split("\0")[1:]:
        head, *rows = block.strip("\n").split("\n")
        sha, day, title = head.split("\t", 2)
        files = []
        for row in rows:
            if row.startswith(":"):
                meta, path = row.split("\t", 1)
                _, _, old, new, kind = meta.split(" ")
                if kind[0] in "AMD" and path.endswith(SOURCE) and not TEST.search(path):
                    files.append((path, None if kind[0] == "A" else old, None if kind[0] == "D" else new))
        out.append((sha, day, title, files))
    return out[::-1]


class Blobs:
    """One git process that hands out file contents."""
    def __init__(self, repo):
        self.p = subprocess.Popen(["git", "-C", str(repo), "cat-file", "--batch"], stdin=subprocess.PIPE, stdout=subprocess.PIPE)

    def __call__(self, sha):
        if not sha:
            return ""
        self.p.stdin.write(sha.encode() + b"\n")
        self.p.stdin.flush()
        head = self.p.stdout.readline().split()
        if head[-1] == b"missing":
            sys.exit(f"{sha} is not in this clone. Fetch the full history first.")
        data = self.p.stdout.read(int(head[2]) + 1)[:-1]
        return "" if len(data) > MAX else data.decode(errors="replace")


def _some(job):
    repo, paths, commits = job
    guards, blob, out, failed = [Guard(p) for p in paths], Blobs(repo), [], collections.Counter()
    for sha, day, title, files in commits:
        here = collections.defaultdict(list)
        for path, old, new in files:
            near = [g for g in guards if any(fnmatch.fnmatch(path, p) for p in g.paths)]
            if not near or not new:
                continue
            b, trees, a = blob(new), {}, None
            for g in near:
                if not g.reads(path, b):
                    continue
                a = blob(old) if a is None else a
                try:
                    hits = added(g, path, a, b, trees)
                except Exception as e:   # a guard that breaks is reported, never skipped in silence
                    failed[f"{g.name}: {type(e).__name__}: {e}"[:160]] += 1
                    continue
                here[g.name] += [{"guard": g.name, "commit": sha, "day": day, "title": title, "path": path, "line": n, "text": t} for n, t in hits]
        for hits in here.values():   # each guard apart: two guards may speak about one line
            out += not_moved(hits, files, blob)
    blob.p.stdin.close()
    return out, failed


def run(repo, paths, commits, workers=4):
    size = max(1, len(commits) // (workers * 8) + 1)
    jobs = [(str(repo), [str(p) for p in paths], commits[i:i + size]) for i in range(0, len(commits), size)]
    out, failed = [], collections.Counter()
    with multiprocessing.Pool(workers) as pool:
        for some, bad in pool.imap(_some, jobs):
            out += some
            failed += bad
    return out, failed


# ---- commands

def mine(a):
    found = []
    blob = Blobs(a.repo)
    for sha, day, title, files in changes(a.repo, a.since, a.until):
        if re.match(r"(fix|hotfix|bugfix|revert)\b", title, re.I) and 1 <= len(files) <= 2 and all(o and n for _, o, n in files):
            found.append((sha, day, title, files))
    random.Random(a.seed).shuffle(found)
    a.out.mkdir(parents=True, exist_ok=True)
    kept = 0
    for sha, day, title, files in found:
        patch = git(a.repo, "show", "--no-renames", "--format=%b", "-U6", sha, "--", *[f[0] for f in files]).decode(errors="replace")
        size = sum(1 for line in patch.split("\n") if re.match(r"[+-](?![+-]{2} )\s*\S", line))
        if not 1 <= size <= a.lines:
            continue
        case = {"commit": sha, "day": day, "title": title, "patch": patch[:9000], "files": [{"path": p, "before": blob(o), "after": blob(n)} for p, o, n in files]}
        (a.out / f"{sha[:10]}.json").write_text(json.dumps(case))
        kept += 1
        if kept == a.n:
            break
    print(f"{kept} fixes written to {a.out}, out of {len(found)} that touch one or two source files.")


def admit(a):
    """Rules of admission. Prints why not, and exits 1."""
    case = json.loads(a.case.read_text())
    try:
        g = Guard(a.guard)
        before = after = still = 0
        for f in case["files"]:
            before += len(added(g, f["path"], f["after"], f["before"]))   # what the fix took away
            after += len(added(g, f["path"], f["before"], f["after"]))
            still += len(added(g, f["path"], "", f["after"]))
    except Exception as e:
        print(f"NO: {type(e).__name__}: {e}")
        return 1
    if not before:
        print("NO: it does not find the mistake in the file as it stood before the fix." if not still else f"NO: it finds as much after the fix ({still} lines) as before.")
        return 1
    if after:
        print("NO: it complains about the fix itself.")
        return 1
    past = [c for c in changes(a.repo, a.since, a.until) if c[0] != case["commit"]][-a.last:]
    hits, failed = run(a.repo, [a.guard], past)
    for why, n in failed.items():
        print(f"NO: it broke {n} times: {why}")
    for h in hits[:12]:
        text = git(a.repo, "show", f"{h['commit']}:{h['path']}").decode(errors="replace").split("\n")
        print(f"  {h['commit'][:10]} {h['path']}:{h['line']}")
        for n in range(max(1, h["line"] - 3), min(len(text), h["line"] + 6) + 1):
            print(f"  {'>>' if n == h['line'] else '  '} {text[n - 1][:160]}")
    if failed:
        return 1
    if len(hits) > a.most:
        print(f"NO: it speaks up {len(hits)} times in {len(past)} changes, and {a.most} is the most allowed.")
        return 1
    read, blob = 0, Blobs(a.repo)
    for _, _, _, files in past:
        read += any(new and any(fnmatch.fnmatch(path, p) for p in g.paths) and g.reads(path, blob(new)) for path, _, new in files)
    print(f"ADMITTED: finds the old mistake, accepts the fix, {len(hits)} alarms in {len(past)} past changes. {read} of them held code it looks at{'; so few that its silence says little' if read < 20 else ''}.")
    a.book.parent.mkdir(parents=True, exist_ok=True)
    book = json.loads(a.book.read_text()) if a.book.exists() else {}
    book[g.name] = {"sha": g.sha, "from": case["commit"], "title": case["title"], "why": g.why, "replayed": len(past), "read": read, "alarms": len(hits)}
    a.book.write_text(json.dumps(book, indent=1, ensure_ascii=False) + "\n")
    return 0


def admitted(book):
    """Only guards whose file is the one that was admitted. A changed file has to earn its place again."""
    entries = json.loads(book.read_text()) if book.exists() else {}
    good = []
    for name, e in entries.items():
        path = book.parent / f"{name}.py"
        if not path.exists() or hashlib.sha256(path.read_bytes()).hexdigest()[:12] != e["sha"]:
            sys.exit(f"{name} is not the guard that was admitted. Run admit again.")
        good.append(path)
    if not good:
        sys.exit(f"No admitted guards in {book}.")
    return good


def replay(a):
    commits = changes(a.repo, a.since, a.until)
    hits, failed = run(a.repo, admitted(a.book), commits)
    a.out.write_text("".join(json.dumps(h, ensure_ascii=False) + "\n" for h in hits))
    print(f"{len(hits)} alarms in {len(commits)} changes.")
    for why, n in failed.items():
        print(f"broke {n} times: {why}")
    return int(bool(failed))


def check(a):
    """The guards and the book come from this folder, so run it from the version before the change: nobody should be able to approve themselves."""
    guards, blob, skipped = [Guard(p) for p in admitted(a.book)], Blobs(a.repo), []
    files, here = [], collections.defaultdict(list)
    raw = git(a.repo, "diff", "--no-renames", "--raw", "--no-abbrev", "--diff-filter=AMD", a.base, a.head).decode(errors="replace")
    for row in raw.splitlines():
        meta, path = row.split("\t", 1)
        _, _, old, new, kind = meta.split(" ")
        if not path.endswith(SOURCE) or TEST.search(path):
            continue
        files.append((path, None if kind[0] == "A" else old, None if kind[0] == "D" else new))
    for path, old, new in files:
        b, a_, trees = blob(new), blob(old), {}
        if new and path.endswith(".py") and parsed(path, b) is None:
            skipped.append(path)
        for g in guards:
            here[g.name] += [{"path": path, "line": n, "text": t, "guard": g} for n, t in added(g, path, a_, b, trees)]
    hits = [h for some in here.values() for h in not_moved(some, files, blob)]
    for h in sorted(hits, key=lambda h: (h["path"], h["line"])):
        print(f"{h['path']}:{h['line']}: {h['text'][:160]}\n    {h['guard'].why}\n    ({h['guard'].name})")
    said = len(hits)
    for path in skipped:
        print(f"{path}: not checked by syntax, it does not parse in this Python")
    print(f"{said} to look at." if said else f"{len(guards)} guards have nothing to say.")
    return int(bool(said))


def main(argv=None):
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = p.add_subparsers(dest="do", required=True)
    for name in ("mine", "admit", "replay", "check"):
        s = sub.add_parser(name)
        s.add_argument("--repo", type=Path, required=True)
        if name != "mine":
            s.add_argument("--book", type=Path, default=Path("guards/book.json"))
        if name != "check":
            s.add_argument("--since", required=True)
            s.add_argument("--until", required=True)
        if name in ("mine", "replay"):
            s.add_argument("--out", type=Path, required=True)
        if name == "mine":
            s.add_argument("--n", type=int, default=40)
            s.add_argument("--lines", type=int, default=15)
            s.add_argument("--seed", type=int, default=1)
        if name == "admit":
            s.add_argument("--case", type=Path, required=True)
            s.add_argument("--last", type=int, default=2500)
            s.add_argument("--most", type=int, default=5)
            s.add_argument("guard", type=Path)
        if name == "check":
            s.add_argument("base")
            s.add_argument("head", nargs="?", default="HEAD")
    a = p.parse_args(argv)
    return {"mine": mine, "admit": admit, "replay": replay, "check": check}[a.do](a) or 0


if __name__ == "__main__":
    sys.exit(main())
