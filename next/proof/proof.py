"""Do your checks catch the bugs that hurt you? Measured on your own past, not on a vendor's benchmark.

  1. proof.py find     --repo R --since D --until D     bugs that got into your main code and the changes that let them in
  2. proof.py confirm  questions.json | --answers F     is each one a real case? (or --tests CMD: proven by running, no judge)
  3. proof.py check    --name ruff --run "ruff check {new}"     replay those changes through a check, any check
  4. proof.py match    questions.json | --answers F     did a remark name the bug? The judge never sees whose remark it is
  5. proof.py report   [--at-least 50] [--page out.html]        what each check catches, what it costs in noise, what gets past all

Everything is kept in one folder (--dir, default ./proof). Code finds, replays and counts. A judge, a person or any
model, only answers yes or no to one narrow question at a time, and every answer is kept with its reason.
"""
import argparse
import collections
import concurrent.futures as cf
import datetime as dt
import hashlib
import html
import itertools
import json
import math
import os
import pathlib
import re
import shlex
import subprocess
import sys
import tempfile

HERE = pathlib.Path(__file__).resolve().parent
TEST = re.compile(r"(^|/)(tests?|__tests__|e2e|fixtures|cypress|playwright|snapshots?|__snapshots__|generated)(/|$)|(^|/)(test_|conftest)|[._](test|spec|stories|gen)\.|_test\.|\.min\.", re.I)
SOURCE = (".py", ".ts", ".tsx", ".js", ".jsx", ".rs", ".go", ".rb", ".java", ".kt", ".php")
FIX = re.compile(r"^(fix|hotfix|bug ?fix|revert)\b", re.I)
NOT_A_BUG = re.compile(r"\b(typo|lint|flak[ey]|tests?|ci|copy|docs?|comment|types?|mypy|snapshots?|deps?|bump)\b", re.I)
NEAR = 5      # a remark this many lines from the fault is about the same place
MOST = 0.6    # one change must have written this share of the lines a fix had to alter
REMARK = re.compile(r"^(?P<path>[^\s:][^:\n]*):(?P<line>\d+)(?::\d+)?:?\s+(?P<say>.+)$")


def git(repo, *args, ok=(0,)):
    done = subprocess.run(["git", "-C", str(repo), *args], capture_output=True)
    if done.returncode not in ok:
        raise SystemExit(f"git {' '.join(args[:6])}: {done.stderr.decode(errors='replace').strip()}")
    return done.stdout.decode(errors="replace")


class Box:
    """The folder that holds the cases, the runs and the answers."""
    def __init__(self, where):
        self.dir = pathlib.Path(where)

    def get(self, name, default=None):
        f = self.dir / f"{name}.json"
        if f.exists():
            return json.loads(f.read_text())
        if default is None:
            raise SystemExit(f"{f} is missing: run the step before this one first.")
        return default

    def put(self, name, value):
        f = self.dir / f"{name}.json"
        f.parent.mkdir(parents=True, exist_ok=True)
        f.write_text(json.dumps(value, indent=1, ensure_ascii=False) + "\n")


# ---- 1. find

def log(repo, since, until):
    raw = git(repo, "log", "--first-parent", "--no-merges", f"--since={since}T00:00:00Z", f"--until={until}T23:59:59Z", "--format=%H%x09%cs%x09%s")
    return [row.split("\t", 2) for row in raw.splitlines()][::-1]


def hunks(repo, sha):
    """[(old path, first old line, how many, how many new)] for the source files of one commit."""
    out, path = [], None
    for row in git(repo, "show", "--format=", "-U0", "--find-renames", sha).split("\n"):
        if row.startswith("--- "):
            path = row[6:] if row.startswith("--- a/") else None
        elif (m := re.match(r"@@ -(\d+)(?:,(\d+))? \+\d+(?:,(\d+))? @@", row)) and path and path.endswith(SOURCE) and not TEST.search(path):
            out.append((path, int(m[1]), int(m[2] or 1), int(m[3] or 1)))
    return out


def wrote(repo, sha, path, first, last):
    """Who wrote these lines, as of just before the fix: [(commit, path then, line then, text)]. Moves and white space are seen through."""
    raw = git(repo, "blame", "-w", "-M", "-C", "--line-porcelain", f"-L{first},{last}", f"{sha}^", "--", path)
    out, who = [], None
    for row in raw.split("\n"):
        if m := re.match(r"([0-9a-f]{40}) (\d+) \d+", row):
            who = [m[1], None, int(m[2])]
        elif row.startswith("filename ") and who:
            who[1] = row[9:]
        elif row.startswith("\t") and who:
            out.append((*who, row[1:]))
    return out


def size(repo, sha):
    """(lines added in source files, all files touched)"""
    added = files = 0
    for row in git(repo, "show", "--format=", "--numstat", "--no-renames", sha).splitlines():
        a, _, path = row.split("\t", 2)
        files += 1
        if path.endswith(SOURCE) and not TEST.search(path) and a != "-":
            added += int(a)
    return added, files


def trace(repo, fix, known):
    """The one change that wrote what this fix had to alter, or why there is none."""
    rows = []
    for path, first, count, _ in hunks(repo, fix):
        if count:                                     # lines the fix changed or took out
            rows += [r for r in wrote(repo, fix, path, first, first + count - 1) if r[3].strip() and not r[3].strip().startswith(("#", "//", "*", "import ", "from "))]
    by = "changed"
    if not rows:                                      # the fix only adds: look at the lines it was put between
        by = "beside"
        for path, first, count, _ in hunks(repo, fix):
            if first:
                rows += [r for r in wrote(repo, fix, path, first, first) if r[3].strip()]
    if not rows:
        return None, "nothing to trace"
    (sha, n), = collections.Counter(r[0] for r in rows).most_common(1)
    if n < MOST * len(rows):
        return None, "more than one change wrote it"
    if sha not in known or not git(repo, "rev-list", "--parents", "-1", sha).split()[1:]:   # the first commit of a shallow clone gets the blame for all before it
        return None, "older than the period"
    mine = [r for r in rows if r[0] == sha]
    # Blame loses code that moves between files with small edits. Lines the same change took out elsewhere are not its own.
    before = {line.strip() for kind, p in touched(repo, sha) if kind != "A" and p.endswith(SOURCE) for line in git(repo, "show", f"{sha}^:{p}").split("\n")}
    if all(r[3].strip() in before for r in mine):
        return None, "the fault was there before, the code only moved"
    return {"change": sha, "by": by, "faults": sorted({(r[1], r[2]) for r in mine})}, None


def later_fixes(a, fixes):
    """{source file: the last day a fix touched it}. Every fix, sampled or not, so that quiet means quiet."""
    days, out = {s: d for s, d, _ in fixes}, {}
    raw = git(a.repo, "log", "--first-parent", "--no-merges", "--no-renames", "--name-only", f"--since={a.since}T00:00:00Z", f"--until={a.until}T23:59:59Z", "--format=%x00%H")
    for block in raw.split("\0")[1:]:
        sha, *paths = block.split()
        for p in paths if sha in days else ():
            if p.endswith(SOURCE) and not TEST.search(p):
                out[p] = max(out.get(p, ""), days[sha])
    return out


def find(a, box):
    commits = log(a.repo, a.since, a.until)
    known = {sha: (day, title) for sha, day, title in commits}
    fixes = [(s, d, t) for s, d, t in commits if FIX.match(t) and not NOT_A_BUG.search(t.split(":", 1)[-1] if ":" in t else t) and not re.match(r"fix\((ci|deps?|tests?|dev\w*)\)", t, re.I)]
    mended = later_fixes(a, fixes)
    if a.sample and len(fixes) > a.sample:      # tracing is slow in a large history; a sample by hash is not a choice
        fixes = sorted(fixes, key=lambda f: hashlib.sha256(f[0].encode()).hexdigest())[:a.sample]
    why, cases, blamed = collections.Counter(), {}, set()

    def one(fix):
        if not 0 < size(a.repo, fix[0])[0] <= a.max_fix:
            return fix, None, "the fix is too large to point at one fault"
        return fix, *trace(a.repo, fix[0], known)

    with cf.ThreadPoolExecutor(a.jobs) as pool:
        for (fix, day, title), got, no in pool.map(one, fixes):
            if not got:
                why[no] += 1
                continue
            sha = got["change"]
            blamed.add(sha)
            added, files = size(a.repo, sha)
            if FIX.match(known[sha][1]) and re.match("revert", title, re.I):
                why["a revert of a fix"] += 1
            elif not a.min_lines <= added <= a.max_lines or files > a.max_files:
                why["the change that let it in is too small or too large to review"] += 1
            elif sha in cases:
                why["second bug from the same change"] += 1
            else:
                cases[sha] = {"id": sha[:10], "kind": "bug", "day": known[sha][0], "title": known[sha][1], "added": added, "fix": fix, "fix_title": title,
                              "days": (dt.date.fromisoformat(day) - dt.date.fromisoformat(known[sha][0])).days, **got}
    # Changes in files no later fix touched: what a check says about these is mostly noise. Same sizes, picked by hash.
    still = (dt.date.fromisoformat(a.until) - dt.timedelta(days=a.quiet_days)).isoformat()
    pool_ = sorted((s for s, d, t in commits if s not in blamed and d <= still), key=lambda s: hashlib.sha256(s.encode()).hexdigest())
    quiet = []
    for sha in pool_:
        if len(quiet) >= a.quiet:
            break
        added, files = size(a.repo, sha)
        if a.min_lines <= added <= a.max_lines and files <= a.max_files and not any(mended.get(p, "") >= known[sha][0] for _, p in touched(a.repo, sha)):
            quiet.append({"id": sha[:10], "kind": "quiet", "change": sha, "day": known[sha][0], "title": known[sha][1], "added": added})
    ordered = sorted(cases.values(), key=lambda c: hashlib.sha256(c["change"].encode()).hexdigest())
    box.put("cases", {"repo": str(pathlib.Path(a.repo).resolve()), "since": a.since, "until": a.until, "commits": len(commits), "fixes": len(fixes), "left_out": why, "cases": ordered + quiet})
    print(f"{len(commits)} changes, {len(fixes)} fixes looked at. {len(ordered)} bugs traced to the one change that let them in, {len(quiet)} quiet changes to measure noise on.")
    for reason, n in why.most_common():
        print(f"  left out {n}: {reason}")


# ---- 2. confirm

def patch(repo, sha, limit, only=()):
    """What a judge gets to see of a change: the files that matter, tests last, cut where it gets long."""
    paths = sorted(only or [p for _, p in touched(repo, sha)], key=lambda p: bool(TEST.search(p)) or not p.endswith(SOURCE))
    text = "".join(git(repo, "show", "--format=", "--no-renames", sha, "--", p) for p in paths[:12])
    return text if len(text) <= limit else text[:limit] + "\n[cut]"


CONFIRM = """A later fix altered lines that an earlier change wrote. Did the earlier change let in the bug that the fix repairs?
yes: the earlier change contains the fault, and a careful reader of that change, with the code base at hand, could have seen it.
no: the "fix" is a new wish, a clean-up, a change of taste or of wording; or the fault came from elsewhere or arose later."""


def confirm(a, box):
    data = box.get("cases")
    bugs = [c for c in data["cases"] if c["kind"] == "bug"][:a.first]
    if a.tests:
        return proven(a, box, data, bugs)
    told = box.get("confirmed", {})
    if a.answers:
        for x in json.loads(pathlib.Path(a.answers).read_text()):
            told[x["id"]] = {"yes": yes(x), "why": x.get("why", ""), "bug": x.get("bug", "")}
        box.put("confirmed", told)
        print(f"{sum(told[c['id']]['yes'] for c in bugs if c['id'] in told)} of {len([c for c in bugs if c['id'] in told])} judged cases are real.")
    else:
        q = [{"id": c["id"], "ask": CONFIRM + '\nIf yes, also give "bug": in one sentence, what goes wrong and when.',
              "text": f"THE EARLIER CHANGE: {c['title']}\n{patch(data['repo'], c['change'], 12_000, {p for p, _ in c['faults']})}\n\nTHE LATER FIX ({c['days']} days on): {c['fix_title']}\n{patch(data['repo'], c['fix'], 7_000)}"} for c in bugs if c["id"] not in told]
        questions(a, q)


def proven(a, box, data, bugs):
    """No judge: the test that came with the fix must fail on the change that let the bug in, and pass on the fix."""
    told = box.get("confirmed", {})

    def one(c):
        names = [p for p in git(data["repo"], "show", "--format=", "--name-only", "--diff-filter=AM", c["fix"]).split() if TEST.search(p)]
        if not names:
            return c, None, "the fix came without a test"
        with tempfile.TemporaryDirectory(prefix="proof-") as tmp:
            ends = {}
            for label, sha in (("then", c["change"]), ("fixed", c["fix"])):
                at = export(data["repo"], sha, pathlib.Path(tmp) / label)
                for n in names:
                    (at / n).parent.mkdir(parents=True, exist_ok=True)
                    (at / n).write_text(git(data["repo"], "show", f"{c['fix']}:{n}"))
                run = a.tests.replace("{modules}", " ".join(sorted({n.removesuffix(".py").replace("/", ".") for n in names if n.endswith(".py")}))).replace("{files}", " ".join(map(shlex.quote, names)))
                ends[label] = subprocess.run(run, shell=True, cwd=at, capture_output=True, timeout=a.limit).returncode
        if ends["fixed"]:
            return c, None, "the fix's own test does not pass here"
        return c, bool(ends["then"]), "its test fails on the change that let it in" if ends["then"] else "its test passes on the earlier change too"

    with cf.ThreadPoolExecutor(a.jobs) as pool:
        for c, real, why in pool.map(one, bugs):
            if real is not None:
                told[c["id"]] = {"yes": real, "why": why, "bug": c["fix_title"]}
            print(f"{c['id']} {'real' if real else 'not shown'}: {why} | {c['fix_title'][:80]}")
    box.put("confirmed", told)


def export(repo, sha, into, only=None):
    """Plain files, no history: a check must not be able to look up what happened next."""
    into.mkdir(parents=True)
    if only is not None and not only:
        return into
    pack = subprocess.run(["git", "-C", str(repo), "archive", sha, *(["--", *only] if only else [])], capture_output=True)
    if pack.returncode:
        raise SystemExit(pack.stderr.decode(errors="replace"))
    subprocess.run(["tar", "-x", "-C", str(into)], input=pack.stdout, check=True)
    return into


def yes(x):
    v = x.get("yes", x.get("answer"))
    if v in (True, False):
        return v
    if str(v).lower() in ("yes", "no"):
        return str(v).lower() == "yes"
    raise SystemExit(f"answer {x.get('id')} is neither yes nor no: {v!r}")


def questions(a, q):
    """Write them for a person or an agent to answer, or put them to the model set in YOUK_URL."""
    if not a.ask:
        pathlib.Path(a.out).write_text(json.dumps(q, indent=1, ensure_ascii=False))
        print(f'{len(q)} questions in {a.out}. Answer with a list of {{"id", "yes": true|false, "why"}} and pass it back with --answers.')
        return
    sys.path.insert(0, str(HERE.parent / "bets"))
    import model
    got = [{"id": x["id"], **model.ask_json(f'{x["ask"]}\nAnswer with JSON: {{"yes": true or false, "why": "...", "bug": "..."}}\n\n{x["text"]}')} for x in q]
    a.answers = a.out
    pathlib.Path(a.out).write_text(json.dumps(got, indent=1, ensure_ascii=False))
    a.func(a, Box(a.dir))


# ---- 3. check

def real_cases(box, first=None):
    data, told = box.get("cases"), box.get("confirmed")
    bugs = [c for c in data["cases"] if c["kind"] == "bug" and told.get(c["id"], {}).get("yes")][:first]
    return data["repo"], bugs + [c for c in data["cases"] if c["kind"] == "quiet"]


def touched(repo, sha):
    return [r.split("\t") for r in git(repo, "show", "--format=", "--name-status", "--no-renames", sha).splitlines() if r]


def heard(text, roots=()):
    """Remarks out of a check's output: JSON (a list, or one object a line) with path, line, say; or the usual path:line: text."""
    out = []
    try:
        loose = json.loads(text)
        loose = loose if isinstance(loose, list) else [loose]
    except ValueError:
        loose = []
        for row in text.splitlines():
            try:
                loose.append(json.loads(row)) if row.startswith("{") else None
            except ValueError:
                pass
            if m := REMARK.match(row):
                loose.append(m.groupdict())
    for x in loose:
        if not isinstance(x, dict) or not x.get("path") or not x.get("say"):
            raise SystemExit(f"a remark needs path, line and say: {str(x)[:200]}")
        path = str(x["path"])
        for r in roots:
            path = path.removeprefix(f"{r}/")
        out.append({"path": path.removeprefix("./"), "line": int(x.get("line") or 0), "say": str(x["say"])[:1500]})
    return out


def check(a, box):
    repo, cases = real_cases(box, a.first)
    f = f"runs/{a.name}"
    run = {"name": a.name, "command": a.run, "day": dt.date.today().isoformat(), "said": {}}
    if a.said:                 # a check that ran elsewhere: {case id: [remarks]}
        given = json.loads(pathlib.Path(a.said).read_text())
        lost = {c["id"] for c in cases} - set(given)
        if lost:
            raise SystemExit(f"no answer for {len(lost)} cases ({', '.join(sorted(lost)[:5])}...). An unread change is not a clean one.")
        run["said"] = {c["id"]: heard(json.dumps(given[c["id"]])) for c in cases}
    elif a.proofs:
        with cf.ThreadPoolExecutor(a.jobs) as pool:
            run["said"] = dict(pool.map(lambda c: (c["id"], tried(a, repo, c)), cases))
    elif a.run:
        def one(c):
            files = touched(repo, c["change"])
            with tempfile.TemporaryDirectory(prefix="proof-") as tmp:
                tmp = pathlib.Path(tmp).resolve()
                new = export(repo, c["change"], tmp / "new", None if a.whole else [p for k, p in files if k != "D"])
                (tmp / "change.diff").write_text(git(repo, "show", "--format=", "--no-renames", c["change"]))
                (tmp / "title.txt").write_text(c["title"])
                now = listen(a, new, tmp)
                if "{diff}" in a.run:           # it judges the change itself
                    return c["id"], now
                old = export(repo, c["change"] + "^", tmp / "old", None if a.whole else [p for k, p in files if k != "A"])
                was = collections.Counter((r["path"], text_at(old, r), r["say"]) for r in listen(a, old, tmp))
                fresh = []
                for r in now:                   # only what this change brought in
                    key = (r["path"], text_at(new, r), r["say"])
                    if was[key]:
                        was[key] -= 1
                    else:
                        fresh.append(r)
                changed = {p for _, p in files}
                return c["id"], [r for r in fresh if r["path"] in changed]
        with cf.ThreadPoolExecutor(a.jobs) as pool:
            run["said"] = dict(pool.map(one, cases))
    else:
        raise SystemExit("give --run, --said or --proofs")
    old = box.get(f, {})
    if old:
        box.put(f"runs/past/{a.name}-{old['day']}-{hashlib.sha256(json.dumps(old).encode()).hexdigest()[:6]}", old)
    box.put(f, run)
    n = sum(map(len, run["said"].values()))
    print(f"{a.name}: {n} remarks on {len(cases)} changes.")


CLAIM = re.compile(r"\W*([\w./@+-]+):(\d+):\s*(.+)")


def tried(a, repo, c):
    """Claims that come with a test. Nobody is asked to believe one: what does not fail, twice, on the change is dropped.
    Where the bug is known, the same test tells whether it is this bug: broken until the fix, whole with it."""
    folder = pathlib.Path(a.proofs) / c["id"]
    if not folder.is_dir():
        raise SystemExit(f"no folder for {c['id']}: an unread change is not a clean one (an empty folder says nothing was found).")
    kept = []
    with tempfile.TemporaryDirectory(prefix="proof-") as tmp:
        trees = {}

        def fails(sha, f):
            if sha not in trees:
                trees[sha] = export(repo, sha, pathlib.Path(tmp).resolve() / f"t{len(trees)}")
            to = trees[sha] / a.at / f.name
            to.parent.mkdir(parents=True, exist_ok=True)
            if (to.parent.parent / "__init__.py").exists():
                (to.parent / "__init__.py").touch()     # a proof may import its neighbours, as the team's own tests do
            to.write_text(f.read_text())
            try:
                code = subprocess.run(a.tests.replace("{files}", shlex.quote(f"{a.at}/{f.name}")), shell=True, cwd=trees[sha], capture_output=True, timeout=a.limit).returncode
            except subprocess.TimeoutExpired:
                code = None
            return False if code == 0 else True if code in a.fails else None      # None: it did not get as far as an answer

        for f in sorted(x for x in folder.iterdir() if x.is_file()):
            head = CLAIM.match(f.read_text().split("\n")[0])
            if not head:
                raise SystemExit(f"{f}: the first line must be a comment with path:line: what goes wrong")
            seen = [fails(c["change"], f), fails(c["change"], f)]
            if seen != [True, True]:
                print(f"  dropped {c['id']}/{f.name}: {'it could not run' if None in seen else 'it passes'}.", file=sys.stderr)
                continue
            r = {"path": head[1], "line": int(head[2]), "say": head[3].strip(), "test": f.name, "old": bool(fails(c["change"] + "^", f))}
            if c["kind"] == "bug":
                r["repaired"] = bool(fails(c["fix"] + "^", f) and fails(c["fix"], f) is False)
            kept.append(r)
    return kept


def text_at(root, r):
    try:
        return (root / r["path"]).read_text(errors="replace").split("\n")[r["line"] - 1].strip()
    except (OSError, IndexError):
        return ""


def listen(a, root, tmp):
    command = a.run.replace("{new}", shlex.quote(str(root))).replace("{diff}", shlex.quote(str(tmp / "change.diff"))).replace("{title}", shlex.quote(str(tmp / "title.txt")))
    done = subprocess.run(command, shell=True, cwd=root, capture_output=True, text=True, errors="replace", timeout=a.limit, env={**os.environ, "PROOF_ROOT": str(root)})
    if done.returncode not in a.codes:
        raise SystemExit(f"{a.name} broke (exit {done.returncode}), so nothing was recorded: {(done.stderr or done.stdout)[-600:]}")
    return heard(done.stdout, (str(root),))


# ---- 4. match

MATCH = """A bug was found later in this change. Below is one remark that was made about the change before that.
yes: the remark points at the same fault: somebody acting on it would have prevented this bug.
no: it is about something else, or so vague that acting on it would not have prevented this bug."""


def near(case, r):
    return any(r["path"] == p and abs(r["line"] - n) <= NEAR for p, n in case["faults"])


def remarks(box):
    """Each remark on a buggy change once, whoever made it: {id: (case, remark)}. Only a remark on a file at fault can name the bug."""
    repo, cases = real_cases(box)
    bugs, out = {c["id"]: c for c in cases if c["kind"] == "bug"}, {}
    for name, run in runs(box).items():
        for id_, said in run["said"].items():
            for r in said if id_ in bugs else ():
                out[tag(id_, r)] = (bugs[id_], r)
    return repo, out


def tag(id_, r):
    return hashlib.sha256(json.dumps([id_, r["path"], r["line"], r["say"]]).encode()).hexdigest()[:12]


def runs(box):
    return {f.stem: json.loads(f.read_text()) for f in sorted((box.dir / "runs").glob("*.json"))}


def match(a, box):
    repo, all_ = remarks(box)
    told, matched = box.get("confirmed"), box.get("matched", {})
    if a.answers:
        for x in json.loads(pathlib.Path(a.answers).read_text()):
            if x["id"] not in all_:
                raise SystemExit(f"{x['id']} is not one of the remarks")
            matched[x["id"]] = {"yes": yes(x), "why": x.get("why", "")}
        box.put("matched", matched)
        print(f"{sum(m['yes'] for m in matched.values())} of {len(matched)} remarks name the bug.")
        return
    q = [{"id": i, "ask": MATCH, "text": f"THE BUG: {told[c['id']].get('bug') or c['fix_title']}\n\nTHE FIX: {c['fix_title']}\n{patch(repo, c['fix'], 8_000)}\n\nTHE REMARK, on {r['path']} line {r['line']}: {r['say']}"}
         for i, (c, r) in all_.items() if i not in matched]
    questions(a, sorted(q, key=lambda x: x["id"]))     # ids are hashes, so checks are mixed


# ---- 5. report

def between(k, n, z=1.96):
    """Where the true share may lie (Wilson, 95%)."""
    if not n:
        return 0.0, 1.0
    p, d = k / n, 1 + z * z / n
    mid, half = (p + z * z / (2 * n)) / d, z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / d
    return max(0.0, mid - half), min(1.0, mid + half)


def tally(box):
    _, cases = real_cases(box)
    matched, told = box.get("matched", {}), box.get("confirmed")
    bugs, quiet = [c for c in cases if c["kind"] == "bug"], [c for c in cases if c["kind"] == "quiet"]
    out = {"bugs": len(bugs), "quiet": len(quiet), "checks": {}, "missed": []}
    for name, run in runs(box).items():
        open_ = [i for c in bugs for i in [tag(c["id"], r) for r in run["said"].get(c["id"], ())] if i not in matched]
        if open_:
            raise SystemExit(f"{len(open_)} remarks by {name} are not judged yet: run match first.")
        seen = [c for c in bugs if c["id"] in run["said"]]
        got = sorted(c["id"] for c in seen if any(matched[tag(c["id"], r)]["yes"] for r in run["said"][c["id"]]))
        noise = [len(run["said"][c["id"]]) for c in quiet if c["id"] in run["said"]]
        wrong = sum(not matched[tag(c["id"], r)]["yes"] for c in seen for r in run["said"][c["id"]])
        out["checks"][name] = {"day": run["day"], "caught": got, "of": len(seen), "range": between(len(got), len(seen)), "quiet": sum(noise), "quiet_of": len(noise), "flagged": sum(n > 0 for n in noise), "other": wrong}
        if any("repaired" in r for c in seen for r in run["said"][c["id"]]):
            out["checks"][name]["repaired"] = sorted(c["id"] for c in seen if any(r.get("repaired") for r in run["said"][c["id"]]))
    caught = set().union(*(set(c["caught"]) for c in out["checks"].values())) if out["checks"] else set()
    out["missed"] = [{"id": c["id"], "title": c["title"], "bug": told[c["id"]].get("bug") or c["fix_title"], "days": c["days"]} for c in bugs if c["id"] not in caught]
    names = list(out["checks"])
    out["sets"] = []
    for k in range(1, min(len(names), 4) + 1):         # the best set of each size: what is the next check worth?
        best = max(itertools.combinations(names, k), key=lambda s: (len(set().union(*(set(out["checks"][n]["caught"]) for n in s))), -sum(out["checks"][n]["quiet"] for n in s)))
        out["sets"].append({"checks": best, "caught": len(set().union(*(set(out["checks"][n]["caught"]) for n in best))), "quiet": sum(out["checks"][n]["quiet"] for n in best)})
    return out


def drift(box):
    """Each check against its own run before this one: which bugs it lost, which it gained, and could that be chance?"""
    _, cases = real_cases(box)
    matched, out = box.get("matched", {}), {}
    for name, new in runs(box).items():
        past = [f for f in (box.dir / "runs/past").glob("*.json") if re.fullmatch(re.escape(name) + r"-\d{4}-\d\d-\d\d-[0-9a-f]{6}", f.stem)]
        if not past:
            continue
        old = json.loads(max(past, key=lambda f: f.stat().st_mtime_ns).read_text())
        both = [c["id"] for c in cases if c["kind"] == "bug" and c["id"] in old["said"] and c["id"] in new["said"]]
        if any(tag(i, r) not in matched for i in both for r in old["said"][i]):
            out[name] = {"day": old["day"], "unjudged": True}
            continue
        had, has = ({i for i in both if any(matched[tag(i, r)]["yes"] for r in run["said"][i])} for run in (old, new))
        lost, won = sorted(had - has), sorted(has - had)
        n, k = len(lost) + len(won), min(len(lost), len(won))
        out[name] = {"day": old["day"], "of": len(both), "had": len(had), "has": len(has), "lost": lost, "won": won, "chance": min(1, 2 * sum(math.comb(n, i) for i in range(k + 1)) / 2 ** n)}
    return out


def report(a, box):
    t = tally(box)
    t["drift"] = drift(box)
    print(f"{t['bugs']} bugs that got into the main code, {t['quiet']} changes nobody had to repair.\n")
    print(f"{'check':24} {'caught':>9} {'share':>6} {'may be':>10}   remarks per quiet change")
    for name, c in sorted(t["checks"].items(), key=lambda x: -len(x[1]["caught"])):
        lo, hi = c["range"]
        print(f"{name:24} {len(c['caught']):>3} of {c['of']:<3} {len(c['caught']) / max(1, c['of']):>5.0%} {lo:>5.0%}-{hi:<4.0%}   {c['quiet'] / max(1, c['quiet_of']):.1f}")
    for name, c in t["checks"].items():
        if "repaired" in c:
            print(f"\n{name}: for {len(c['repaired'])} of {c['of']} its own test was broken until the fix and whole with it. No judge needed.")
    print("\nBest set of each size:")
    for s in t["sets"]:
        print(f"  {s['caught']} of {t['bugs']}: {' + '.join(s['checks'])}")
    for name, d in t["drift"].items():
        if d.get("unjudged"):
            print(f"\n{name}: its run of {d['day']} was never judged, so there is nothing to compare with.")
            continue
        print(f"\n{name} since {d['day']}: {d['had']} caught then, {d['has']} now, of {d['of']}. Lost {', '.join(d['lost']) or 'none'}; gained {', '.join(d['won']) or 'none'}.")
        if d["lost"] or d["won"]:
            print("  More than chance." if d["chance"] < 0.05 else "  This could be chance: the same model asked twice also differs.")
    print(f"\nPast every check: {len(t['missed'])}")
    for m in t["missed"]:
        print(f"  {m['id']} {m['bug'][:150]}")
    if a.page:
        pathlib.Path(a.page).write_text(page(t))
    box.put("report", t)
    together = 1 - len(t["missed"]) / max(1, t["bugs"])
    if a.at_least is not None and together * 100 < a.at_least:
        print(f"\nTogether they catch {together:.0%}; {a.at_least}% was asked.")
        return 1
    return 0


def page(t):
    rows = "".join(f"<tr><th>{html.escape(n)}</th><td class=n>{len(c['caught'])} of {c['of']}</td><td class=bar><i style='left:{c['range'][0]:.1%};width:{c['range'][1] - c['range'][0]:.1%}'></i><b style='left:{len(c['caught']) / max(1, c['of']):.1%}'></b></td><td class=n>{c['quiet'] / max(1, c['quiet_of']):.1f}</td></tr>"
                   for n, c in sorted(t["checks"].items(), key=lambda x: -len(x[1]["caught"])))
    miss = "".join(f"<li>{html.escape(m['bug'])} <small>{html.escape(m['title'])}, found {'the same day' if m['days'] == 0 else 'after 1 day' if m['days'] == 1 else f"after {m['days']} days"}</small></li>" for m in t["missed"])
    got = t["bugs"] - len(t["missed"])
    return (HERE / "page.html").read_text().replace("{{GOT}}", str(got)).replace("{{BUGS}}", str(t["bugs"])).replace("{{QUIET}}", str(t["quiet"])).replace("{{ROWS}}", rows).replace("{{MISSED}}", miss or "<li>None.</li>").replace("{{N}}", str(len(t["missed"])))


def main(argv=None):
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("--dir", default="proof")
    s = p.add_subparsers(dest="step", required=True)
    x = s.add_parser("find")
    x.add_argument("--repo", required=True)
    x.add_argument("--since", required=True)
    x.add_argument("--until", required=True)
    x.add_argument("--quiet", type=int, default=15, help="how many quiet changes")
    x.add_argument("--quiet-days", type=int, default=14, help="quiet means: not repaired for at least this long")
    for name, n in (("--min-lines", 15), ("--max-lines", 400), ("--max-files", 25), ("--max-fix", 60), ("--sample", 0), ("--jobs", 4)):
        x.add_argument(name, type=int, default=n)
    x.set_defaults(func=find)
    for name, func in (("confirm", confirm), ("match", match)):
        x = s.add_parser(name)
        x.add_argument("out", nargs="?", default="questions.json")
        x.add_argument("--answers")
        x.add_argument("--ask", action="store_true", help="put the questions to the model set in YOUK_URL")
        if name == "confirm":
            x.add_argument("--first", type=int)
            x.add_argument("--tests", help="run the fix's own tests: {modules} dotted names, {files} paths")
            x.add_argument("--jobs", type=int, default=2)
            x.add_argument("--limit", type=int, default=300)
        x.set_defaults(func=func)
    x = s.add_parser("check")
    x.add_argument("--name", required=True)
    x.add_argument("--run", help="{new} the files, {diff} the change, {title} its title. Prints path:line: text, or JSON with path, line, say")
    x.add_argument("--said", help="remarks made elsewhere: JSON {case id: [{path, line, say}]}")
    x.add_argument("--proofs", help="claims with a test: folder/{case id}/one file a claim, first line a comment with path:line: what goes wrong")
    x.add_argument("--tests", help="with --proofs: runs one test, {files} is its path")
    x.add_argument("--at", default="tests", help="with --proofs: where in the code base the tests are put")
    x.add_argument("--fails", type=int, nargs="*", default=[1], help="with --proofs: exit codes that mean the test ran and failed")
    x.add_argument("--whole", action="store_true", help="give the whole code base, not just the changed files")
    x.add_argument("--first", type=int)
    x.add_argument("--jobs", type=int, default=4)
    x.add_argument("--limit", type=int, default=300)
    x.add_argument("--codes", type=int, nargs="*", default=[0, 1], help="exit codes that mean it worked")
    x.set_defaults(func=check)
    x = s.add_parser("report")
    x.add_argument("--at-least", type=float, help="exit 1 when all checks together catch a smaller share")
    x.add_argument("--page")
    x.set_defaults(func=report)
    a = p.parse_args(argv)
    if a.step == "check" and not re.fullmatch(r"[\w.+-]+", a.name):
        p.error("--name: letters, digits, . + - _")
    return a.func(a, Box(a.dir)) or 0


if __name__ == "__main__":
    sys.exit(main())
