"""A merge gate made only of code. It asks one thing: is there proof that this change does what was asked?

    gate.py --repo . --base main --head my-branch --spec spec.md \
            --all "python manage.py test --parallel 4" --some "python manage.py test {tests}"

Everything it trusts comes from the base version, so a change cannot loosen its own checks.

1. The tests that were there before still pass on the new code, as they were written before.
2. The whole suite passes.
3. Every requirement in the spec (lines "R1: ...") is named by a test, and that test fails on the old code.
4. Each line the change adds is taken out in turn; the tests must notice.

Exit 0: proven. Exit 1: not proven, with the reasons. Exit 2: cannot judge (no numbered
requirements, a git error, or a suite that was already failing).
Python code and tests only. Templates, scripts and settings are listed as not checked.
"""
import argparse
import ast
import concurrent.futures as cf
import json
import pathlib
import re
import shutil
import subprocess
import sys
import tempfile

MAX_CUTS = 80        # lines tried at most; more are sampled evenly and the report says so
UNSEEN = 0.25        # refused when more than this share of cuts goes unnoticed
TEST = re.compile(r"(^|/)(tests?/|test_[^/]*\.py$|[^/]*_test\.py$|conftest\.py$)")
RULES = re.compile(r"(^|/)(\.github/|\.gitlab-ci|conftest\.py$|pytest\.ini$|tox\.ini$|setup\.cfg$|mypy\.ini$|Makefile$)")
SKIP = re.compile(r"\b(skip|skipIf|skipUnless|skipif|xfail|expectedFailure|SkipTest)\b")


def git(repo, *args):
    done = subprocess.run(["git", "-C", str(repo), *args], capture_output=True, text=True)
    if done.returncode:
        raise SystemExit(f"git {' '.join(args)}: {done.stderr.strip()}")
    return done.stdout


def show(repo, rev, path):
    done = subprocess.run(["git", "-C", str(repo), "show", f"{rev}:{path}"], capture_output=True, text=True)
    return done.stdout if done.returncode == 0 else None


def tree(repo, rev, into):
    """A plain copy of one version, with no way back to the repository."""
    into.mkdir(parents=True)
    pack = subprocess.run(["git", "-C", str(repo), "archive", rev], capture_output=True, check=True)
    subprocess.run(["tar", "-x", "-C", str(into)], input=pack.stdout, check=True)
    return into


def run(command, cwd, limit=300):
    """(passed, output). A run that hangs has failed."""
    try:
        done = subprocess.run(command, shell=True, cwd=cwd, capture_output=True, text=True, timeout=limit, errors="replace")
    except subprocess.TimeoutExpired:
        return False, f"no answer within {limit} seconds"
    return done.returncode == 0, done.stdout + done.stderr


def tests_in(text):
    """{(class, function): (source, everything a requirement may be named in)}"""
    out = {}
    if not text:
        return out
    parsed = ast.parse(text)
    for node in parsed.body:
        inside = node.body if isinstance(node, ast.ClassDef) else [node]
        for f in inside:
            if isinstance(f, (ast.FunctionDef, ast.AsyncFunctionDef)) and f.name.startswith("test"):
                first = min([f.lineno] + [d.lineno for d in f.decorator_list])   # a decorator can switch a test off
                src = "\n".join(text.split("\n")[first - 1:f.end_lineno])
                out[(node.name if isinstance(node, ast.ClassDef) else "", f.name)] = src
    return out


def label(path, key):
    return ".".join(x for x in (path.removesuffix(".py").replace("/", "."), *key) if x)


def cuts(text, lines):
    """Ways to break the added lines: [(line, what, new text)]. A statement goes, or a condition turns round."""
    rows, out = text.split("\n"), []

    def swap(node, new, what):
        a, b = node.lineno - 1, node.end_lineno - 1
        body = rows[:a] + [rows[a].encode()[:node.col_offset].decode() + new + rows[b].encode()[node.end_col_offset:].decode()] + [""] * (b - a) + rows[b + 1:]
        out.append((node.lineno, what, "\n".join(body)))

    for node in ast.walk(ast.parse(text)):
        if not hasattr(node, "lineno") or not any(n in lines for n in range(node.lineno, (node.end_lineno or node.lineno) + 1)):
            continue
        if isinstance(node, (ast.If, ast.While, ast.IfExp)):
            t = node.test
            if any(n in lines for n in range(t.lineno, t.end_lineno + 1)):
                swap(t, f"(not ({' '.join(ast.get_source_segment(text, t).split())}))", "condition turned round")
        elif isinstance(node, ast.BoolOp):
            for k, part in enumerate(node.values):
                if any(n in lines for n in range(part.lineno, part.end_lineno + 1)):
                    swap(part, "True" if isinstance(node.op, ast.And) else "False", f"part {k + 1} of a condition left out")
        elif isinstance(node, ast.Return) and node.value is not None:
            swap(node, "return None", "answer left out")
        elif isinstance(node, (ast.Assign, ast.AugAssign, ast.Raise, ast.Delete)) or (
                isinstance(node, ast.Expr) and not isinstance(node.value, ast.Constant)) or (
                isinstance(node, ast.AnnAssign) and node.value is not None):
            swap(node, "pass", "line left out")
    return [c for c in out if parses(c[2])]


def parses(text):
    try:
        ast.parse(text)
        return True
    except (SyntaxError, ValueError):
        return False


def added_lines(repo, base, head, path):
    out, n = set(), 0
    for row in git(repo, "diff", "-U0", "--no-renames", base, head, "--", path).split("\n"):
        m = re.match(r"@@ -\S+ \+(\d+)", row)
        if m:
            n = int(m[1])
        elif row.startswith("+") and not row.startswith("+++"):
            if row[1:].strip():
                out.add(n)
            n += 1
    return out


def check(repo, base, head, spec, every, some, work, jobs=4):
    base = git(repo, "merge-base", base, head).strip()   # what others did since is not this change's doing
    report = {"refused": [], "requirements": {}, "unseen": [], "not_checked": [], "cuts": 0}
    no = report["refused"].append
    changed = [r.split("\t") for r in git(repo, "diff", "--name-status", "--no-renames", base, head).split("\n") if r]
    old, new = tree(repo, base, work / "old"), tree(repo, head, work / "new")

    for kind, path in changed:
        if RULES.search(path):
            no(f"changes the rules it is checked by: {path}")
    tests = [(k, p) for k, p in changed if TEST.search(p) and p.endswith(".py")]
    code = [p for k, p in changed if k != "D" and p.endswith(".py") and not TEST.search(p) and "/migrations/" not in p]
    report["not_checked"] = [p for k, p in changed if not p.endswith(".py")]

    # what is new or altered among the tests
    fresh, touched = {}, []
    for kind, path in tests:
        was, now = tests_in(show(repo, base, path)), tests_in(show(repo, head, path) if kind != "D" else "")
        for key, src in now.items():
            if was.get(key) != src:
                fresh[label(path, key)] = src
                if SKIP.search(src):
                    no(f"a test is told to skip: {label(path, key)}")
        touched += [label(path, k) for k in was if now.get(k) != was[k]]

    ok, said = run(every, new)
    if not ok:
        if not run(every, old)[0]:
            raise SystemExit("cannot judge: the suite already fails before this change:\n" + said[-1500:])
        no("the suite does not pass:\n" + said[-1500:])
        return report

    # 1. old tests, as they were (the spec may name the ones meant to change: "Changes: test_a, test_b"), against the new code
    may_change = set(re.findall(r"\btest\w+", " ".join(re.findall(r"^Changes:(.+)$", spec or "", re.M))))
    if tests:
        kept = work / "kept"
        shutil.copytree(new, kept, symlinks=True)
        for kind, path in tests:
            text = show(repo, base, path)
            if text is not None:
                (kept / path).parent.mkdir(parents=True, exist_ok=True)
                (kept / path).write_text(text)
        modules = sorted({label(p, ()) for k, p in tests if show(repo, base, p) is not None and "test_" in p})
        if modules:
            ok, said = run(some.format(tests=" ".join(modules)), kept)
            if not ok:
                names = re.findall(r"^(?:FAIL|ERROR): (.+)$", said, re.M) or [said[-800:]]
                names = [n for n in names if n.split()[0] not in may_change]
            if not ok and names:
                no("a promise from before no longer holds (old test, new code): " + "; ".join(names[:5]))

    # 3. new tests must fail on the old code
    asked = dict(re.findall(r"^\W*(R\d+)\b\W+(.+)$", spec or "", re.M))
    past = work / "past"
    shutil.copytree(old, past, symlinks=True)
    for kind, path in tests:
        if kind != "D":
            (past / path).parent.mkdir(parents=True, exist_ok=True)
            (past / path).write_text(show(repo, head, path))

    def on_old(name):
        return name, run(some.format(tests=name), past)[0]

    with cf.ThreadPoolExecutor(jobs) as pool:
        passes_on_old = dict(pool.map(on_old, fresh))
    proving = {n for n, p in passes_on_old.items() if not p}
    for r, what in asked.items():
        named = [n for n, src in fresh.items() if re.search(rf"\b{r}\b", src)]
        proof = [n for n in named if n in proving]
        report["requirements"][r] = {"asked": what, "tests": named, "proof": proof}
        if not named:
            no(f"{r} has no test: {what}")
        elif not proof:
            no(f"{r} is not shown: its tests pass on the old code too ({', '.join(n.split('.')[-1] for n in named)})")
    if not asked and not proving:
        no("no new test fails on the old code, so nothing shows the change does anything")

    # 4. take each added line out
    tries = []
    for path in code:
        text = show(repo, head, path)
        tries += [(path, *c) for c in cuts(text, added_lines(repo, base, head, path))]
    report["cuts_possible"] = len(tries)
    if len(tries) > MAX_CUTS:
        tries = [tries[i * len(tries) // MAX_CUTS] for i in range(MAX_CUTS)]
    report["cuts"] = len(tries)
    near = " ".join(sorted({label(p, ()) for k, p in tests if k != "D" and "test_" in p}))
    desks = [shutil.copytree(new, work / f"desk{n}", symlinks=True) for n in range(jobs)]

    def desk(n, orders):
        seen = []
        for path, line, what, text in tries[n::jobs]:
            f = desks[n] / path
            whole = f.read_text()
            f.write_text(text)
            for order in orders:
                if not run(order, desks[n], 120)[0]:
                    break
            else:
                seen.append({"path": path, "line": line, "what": what, "text": whole.split("\n")[line - 1].strip()})
            f.write_text(whole)
        return seen

    orders = [some.format(tests=near)] if near else []
    with cf.ThreadPoolExecutor(jobs) as pool:
        for got in pool.map(lambda n: desk(n, orders + [every]), range(jobs)):
            report["unseen"] += got
    report["unseen"].sort(key=lambda u: (u["path"], u["line"]))
    if tries and len(report["unseen"]) > UNSEEN * len(tries):
        no(f"{len(report['unseen'])} of {len(tries)} breaks in the new code go unnoticed by every test")
    report["old_tests_touched"] = touched
    return report


def text_of(r):
    out = ["NOT PROVEN" if r["refused"] else "PROVEN"]
    out += [f"- {x}" for x in r["refused"]]
    if r["requirements"]:
        out.append("\nWhat was asked, and the tests that fail without it:")
        out += [f"  {k}: {', '.join(n.split('.')[-1] for n in v['proof']) or 'NOTHING'}\n      {v['asked']}" for k, v in r["requirements"].items()]
    if r["cuts"]:
        out.append(f"\nBroke the new code in {r['cuts']} places" + (f" (of {r['cuts_possible']} possible)" if r["cuts_possible"] > r["cuts"] else "") + f"; {len(r['unseen'])} went unnoticed by every test:")
        out += [f"  {u['path']}:{u['line']} {u['what']}: {u['text'][:110]}" for u in r["unseen"]]
    if r["not_checked"]:
        out.append("\nNot checked by this gate: " + ", ".join(r["not_checked"]))
    return "\n".join(out)


def main(argv=None):
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("--repo", default=".")
    p.add_argument("--base", required=True)
    p.add_argument("--head", default="HEAD")
    p.add_argument("--spec", help='file with lines "R1: ..."')
    p.add_argument("--all", required=True, help="runs every test")
    p.add_argument("--some", required=True, help="runs the tests named in {tests}, as dotted names")
    p.add_argument("--jobs", type=int, default=4)
    p.add_argument("--json", help="also write the report here")
    a = p.parse_args(argv)
    spec = pathlib.Path(a.spec).read_text() if a.spec else ""
    if a.spec and not re.search(r"^\W*R\d+\b\W+.+$", spec, re.M):
        print('the spec has no lines like "R1: ..."', file=sys.stderr)
        return 2
    try:
        with tempfile.TemporaryDirectory(prefix="gate-") as tmp:
            report = check(a.repo, a.base, a.head, spec, a.all, a.some, pathlib.Path(tmp), a.jobs)
    except SystemExit as stop:   # never let "could not judge" look like "not proven", or like a pass
        print(stop, file=sys.stderr)
        return 2
    if a.json:
        pathlib.Path(a.json).write_text(json.dumps(report, indent=1))
    print(text_of(report))
    return 1 if report["refused"] else 0


if __name__ == "__main__":
    sys.exit(main())
