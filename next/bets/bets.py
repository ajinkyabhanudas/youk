"""What did we bet on, what became of it, and did it matter? Reads a company's own git history; works with any model.

  python3 bets.py read   --pages REPO --glob 'teams/*/goals.md' --quarter 2026Q3 --on 2026-08-15
  python3 bets.py trace  --code REPO --pages REPO --quarter 2026Q3 --from 2026-07-01 --to 2026-10-15 --later 2026-11-15 --glob ...
  python3 bets.py advise --quarter 2027Q1
  python3 bets.py own ID --who 'head of growth' --sure 60     who answers for it, and how sure they are that it will work; before the build
  python3 bets.py brief ID     [--base 0.04 --lift 0.005]     what to hand to a coding agent, with the number of customers the check needs
  python3 bets.py measure ID counts.csv --base 0.04 --lift 0.005     keep, take out, or keep running; saves the answer when it is settled
  python3 bets.py answer ID "conversion went from 3.1% to 3.4%" --worked yes
  python3 bets.py account      how much is on record: who answers, how sure, what would show it, what came of it
  python3 bets.py page   --company NAME --out record.html [--code REPO --since 2026-01-01 --code-url https://github.com/...]
  python3 bets.py due    [--on 2027-04-15]     fails if a check is due and nobody has answered it; run it in CI

Everything is kept in bets.json. YOUK_API, YOUK_URL, YOUK_MODEL and YOUK_KEY set the model (see model.py). Standard library only.
Code checks what the model says: a quote must be on the page, a commit must be in the history, a past goal must exist.
"""
import argparse
import csv
import datetime
import fnmatch
import json
import math
import re
import subprocess
import sys
from pathlib import Path

import model

HERE = Path(__file__).resolve().parent
BECAME = ("shipped", "partly", "not", "unknown")
CALLS = ("ready", "check missing", "old question open")


def git(repo, *args):
    done = subprocess.run(["git", "-C", repo, *args], capture_output=True, text=True, errors="replace")
    if done.returncode:
        sys.exit(f"git failed in {repo}: {done.stderr.strip()}")
    return done.stdout


def plain(text):
    """Letters and digits only, so that markdown and spacing do not hide a true quote. Never use it to invent a match."""
    return " ".join(re.findall(r"[^\W_]+", re.sub(r"\]\([^)]*\)|<[^>]+>", " ", text).lower()))


def on_page(quote, page):
    return bool(plain(quote)) and f" {plain(quote)} " in f" {plain(page)} "


def ask(name, data, **fill):
    rules = (HERE / "prompts" / f"{name}.md").read_text()
    for key, value in fill.items():
        rules = rules.replace("{" + key + "}", value)
    return model.ask_json(f"{rules}\n\n{data}")


def pages(repo, pattern, on):
    """Each page as it stood at the end of that day. Names inside person tags are taken out before any model sees them."""
    commit = git(repo, "rev-list", "-1", f"--before={on}T23:59:59", "HEAD").strip()
    if not commit:
        sys.exit(f"No history in {repo} before {on}.")
    out = {}
    for path in git(repo, "ls-tree", "-r", "--name-only", commit).splitlines():
        if fnmatch.fnmatch(path, pattern):
            text = git(repo, "show", f"{commit}:{path}")
            out[path] = text
    if not out:
        sys.exit(f"No page matches {pattern} on {on}.")
    # People tagged on any page are also named in running text, often by first name only.
    full = {n for text in out.values() for n in re.findall(r"<TeamMember[^>]*?name=[\"']([^\"']+)", text)}
    names = sorted(full | {n.split()[0] for n in full if len(n.split()[0]) > 2}, key=len, reverse=True)
    known = "|".join(map(re.escape, names))
    pattern = r"<TeamMember[^>]*>|(?<![\w.])@[\w-]+" + (rf"|\b(?:{known})\b" if known else "")
    return {path: re.sub(pattern, "[person]", text) for path, text in out.items()}


def load(path):
    return json.loads(path.read_text()) if path.exists() else []


def save(path, bets):
    path.write_text(json.dumps(bets, indent=1, ensure_ascii=False) + "\n")


def parts(items, size):
    return [items[i:i + size] for i in range(0, len(items), size)]


def read(a, bets):
    kept, refused = [], 0
    for path, text in pages(a.pages, a.glob, a.on).items():
        for g in ask("read", f'The page:\n"""\n{text}\n"""', quarter=a.quarter):
            if not on_page(g.get("quote", ""), text):
                refused += 1
                continue
            result = g.get("result") or ""
            result = result if on_page(result, text) else ""
            kept.append({"id": f"{a.quarter}-{len(kept):03}", "quarter": a.quarter, "page": path, "goal": str(g.get("goal", ""))[:200], "quote": g["quote"],
                         "text": text[:6000], "kind": g.get("kind", ""), "result": result, "target": bool(result and g.get("target") is True)})
    print(f"{len(kept)} goals, {refused} refused because the quote was not on the page.")
    said = {(b["page"], b["quote"]): b["own"] for b in bets if b["quarter"] == a.quarter and b.get("own")}
    for b in kept:   # reading the page again must not lose what a person put on record
        if (b["page"], b["quote"]) in said:
            b["own"] = said.pop((b["page"], b["quote"]))
    if said:
        sys.exit("The page no longer holds a goal that somebody answers for: " + "; ".join(q for _, q in said) + ". Nothing was saved.")
    return [b for b in bets if b["quarter"] != a.quarter] + kept


def trace(a, bets):
    mine = [b for b in bets if b["quarter"] == a.quarter]
    if not mine:
        sys.exit(f"No goals for {a.quarter} yet. Run read first.")
    log = git(a.code, "log", f"--since={a.since}T00:00:00", f"--until={a.to}T23:59:59", "--format=%h %cs %s").splitlines()
    known, later = {line.split(" ", 1)[0] for line in log}, pages(a.pages, a.glob, a.later)
    for some in parts(mine, 12):
        terms = ask("terms", json.dumps([{k: b[k] for k in ("id", "goal", "quote")} for b in some], ensure_ascii=False))
        data = []
        for b in some:
            words = [str(w).lower() for w in terms.get(b["id"], []) if len(str(w)) > 2]
            hits = [line for line in log if any(w in line.lower() for w in words)]
            data.append({"id": b["id"], "goal": b["goal"], "result": b["result"], "changes": hits[:80], "changes in all": len(hits), "next page": later.get(b["page"], "")[:6000]})
        marks = {m.get("id"): m for m in ask("mark", json.dumps(data, ensure_ascii=False))}
        for b in some:
            m = marks.get(b["id"], {})
            b["evidence"] = [h for h in m.get("evidence", []) if h in known][:3]
            b["became"] = m.get("became") if m.get("became") in BECAME else "unknown"
            if b["became"] in ("shipped", "partly") and not b["evidence"]:
                b["became"] = "unknown"   # nothing to point at, nothing to claim
            b["why"] = str(m.get("why", ""))[:200]
            if b["became"] != "not" and on_page(m.get("answer", ""), later.get(b["page"], "")):   # not built, so nothing to answer
                b["answer"] = m["answer"]
    return bets


def advise(a, bets):
    new, past = [b for b in bets if b["quarter"] == a.quarter], [b for b in bets if b["quarter"] < a.quarter]
    if not new:
        sys.exit(f"No goals for {a.quarter} yet. Run read first.")
    ids = {b["id"] for b in past}
    short = [{k: b.get(k, "") for k in ("id", "page", "goal", "result", "became", "why", "answer")} for b in past]
    for some in parts(new, 25):
        data = {"new goals": [{k: b[k] for k in ("id", "page", "goal", "quote", "result")} for b in some], "past goals": short}
        said = {x.get("id"): x for x in ask("advise", json.dumps(data, ensure_ascii=False))}
        for b in some:
            x = said.get(b["id"], {})
            before = [i for i in x.get("before", []) if i in ids][:3]
            call = x.get("call") if x.get("call") in CALLS else "check missing"
            if call == "old question open" and not before:
                call = "check missing"   # it must rest on something that happened
            b["advice"] = {"before": before, "says": x.get("says", "") if before else "", "check": x.get("check", ""), "by": day(x.get("by")), "stop": x.get("stop", ""), "call": call, "why": x.get("why", "")}
        claims = [{"id": b["id"], "claim": b["advice"]["says"], "past goals": [p for p in short if p["id"] in b["advice"]["before"]], "new page": b.get("text", "")} for b in some if b["advice"]["says"]]
        found = {x.get("id"): x for x in ask("check", json.dumps(claims, ensure_ascii=False))} if claims else {}
        for b in some:
            verdict = found.get(b["id"], {})
            if b["advice"]["says"] and verdict.get("verdict") != "holds":   # a second reader must agree, or the claim goes
                b["advice"]["says"] = str(verdict.get("fixed") or "") if verdict.get("verdict") == "overstated" else ""
                if not b["advice"]["says"] and b["advice"]["call"] == "old question open":
                    b["advice"]["call"] = "check missing"
    return bets


def day(value):
    try:
        return datetime.date.fromisoformat(str(value)).isoformat()
    except ValueError:
        return ""


def due(a, bets):
    late = [b for b in bets if b.get("advice", {}).get("by") and b["advice"]["by"] <= a.on and not b.get("answer")]
    for b in late:
        print(f"{b['id']}  due {b['advice']['by']}  {b['goal']}\n    Did it work? {b['advice']['check']}")
    print(f"{len(late)} bets are due an answer." if late else "Every bet that is due has an answer.")
    return bool(late)


def answer(a, bets):
    b = find(bets, a.id)
    b["answer"] = a.words
    if a.worked:
        b["worked"] = a.worked == "yes"
    return bets


def own(a, bets):
    """Kept in the file only. It is never sent to a model."""
    b = find(bets, a.id)
    if b.get("answer"):
        sys.exit(f"{a.id} already has its answer. How sure somebody was has to be said before.")
    if not a.who.strip() or not 1 <= a.sure <= 99:
        sys.exit("Say who answers for it, and how sure they are from 1 to 99. Nobody is 0 or 100.")
    b["own"] = {"who": a.who.strip(), "sure": a.sure, "on": datetime.date.today().isoformat()}
    return bets


def account(bets):
    """How sure people were against what came of it. By how sure, never by person: a score for each person teaches them to stop saying it."""
    if not bets:
        sys.exit("No bets yet. Run read first.")
    whole = [b for b in bets if b.get("own") and (b["result"] or b.get("advice", {}).get("check")) and b.get("answer")]
    for label, n in (("say who answers and how sure", sum(bool(b.get("own")) for b in bets)),
                     ("say what would show it worked", sum(bool(b["result"] or b.get("advice", {}).get("check")) for b in bets)),
                     ("have an answer", sum(bool(b.get("answer")) for b in bets)), ("have all three", len(whole))):
        print(f"{n:>5} of {len(bets)} {label}")
    settled = [b for b in bets if b.get("own") and "worked" in b]
    for low, high in ((1, 39), (40, 59), (60, 79), (80, 99)):
        some = [b for b in settled if low <= b["own"]["sure"] <= high]
        if some:
            print(f"{low}-{high}% sure: {sum(b['worked'] for b in some)} of {len(some)} worked, {sum(b['own']['sure'] for b in some) / len(some):.0f}% expected")
    if len(settled) < 20:
        print(f"{len(settled)} settled with a sureness on record. Under 20, do not read anything into how the two compare.")


def needed(base, lift):
    """Customers in each group to see that lift nine times in ten, at the usual 5% level."""
    new = base + lift
    if not (0 < base < 1 and 0 < new < 1 and lift):
        sys.exit("Give --base and --lift as shares, such as 0.04 and 0.005.")
    return math.ceil((1.959964 + 1.281552) ** 2 * (base * (1 - base) + new * (1 - new)) / lift ** 2)


def find(bets, id_):
    for b in bets:
        if b["id"] == id_:
            return b
    sys.exit(f"No bet called {id_}.")


def around(b):
    """The whole paragraph the goal came from: the reason is usually in the next sentence."""
    lines = [line.strip().lstrip("-* ") for line in b.get("text", "").splitlines()]
    return next((line for line in lines if on_page(b["quote"], line)), b["quote"])


def brief(a, bets):
    b = find(bets, a.id)
    x = b.get("advice", {})
    if not x.get("check"):
        sys.exit(f"{a.id} has no check yet. Run advise first: nothing gets built without a way to tell if it worked.")
    if not b.get("own"):
        sys.exit(f"Nobody answers for {a.id} yet. Run own first: who, and how sure they are that it will work.")
    size = f"- The check needs {needed(a.base, a.lift):,} customers in each group. Do not call it before that.\n" if a.base and a.lift else ""
    print(f"""# {b['goal']}

The team's own words: {around(b)}

Build the smallest version that can answer this question: {x['check']}

- Put it behind a switch, off for everybody.
- Split customers at random into "control" and "new", and keep each one in the same group. Start with a small share.
- Record two things per customer: that they reached the place where the versions differ, and whether they did what the check asks.
{size}- Write a job that saves counts.csv with the columns group, customers, did.
- Taking it out again must be one change. Say which.
- Show that both groups are recorded before anybody outside the team sees it.

Stop and ask if the check cannot be recorded this way.
It comes out again if: {x['stop'] or 'the check shows no gain'}
The answer is due {x['by'] or 'on a date the team still has to set'}.""")


def measure(a, bets):
    b = find(bets, a.id)
    with open(a.counts, newline="") as f:
        rows = {r["group"].strip().lower(): (int(r["customers"]), int(r["did"])) for r in csv.DictReader(f)}
    if set(rows) != {"control", "new"} or any(not 0 <= did <= n or not n for n, did in rows.values()):
        sys.exit("counts.csv needs the columns group, customers, did, and one row each for control and new.")
    (n0, d0), (n1, d1) = rows["control"], rows["new"]
    p0, p1, want = d0 / n0, d1 / n1, needed(a.base, a.lift)
    if abs(n0 - n1) > 4 * math.sqrt(n0 + n1) and not a.uneven:
        sys.exit(f"The groups are {n0:,} and {n1:,}. An even split would not drift that far apart, so the split or the recording is broken. Use --uneven if it was meant.")
    pooled = (d0 + d1) / (n0 + n1)
    error = math.sqrt(pooled * (1 - pooled) * (1 / n0 + 1 / n1))
    z = (p1 - p0) / error if error else 0.0
    z = z if a.lift > 0 else -z
    chance = math.erfc(abs(z) / math.sqrt(2))
    said = f"{p1:.2%} with the new version, {p0:.2%} without ({n1:,} and {n0:,} customers)"
    if min(n0, n1) < want and z > -3.29:   # only clear harm may end it early; looking often finds winners that are not there
        print(f"Keep running. {said}. It needs {want:,} in each group.")
        return bets
    verdict = "Keep it" if z > 1.96 else "Take it out, it does harm" if z < -1.96 else "Take it out, it made no difference that shows"
    b["worked"] = z > 1.96
    b["answer"] = f"{verdict}: {said}, p = {chance:.2g}"
    print(b["answer"])
    return bets


def output(repo, since):
    """Merged changes per person per month. The month still running is left out."""
    months = {}
    for line in git(repo, "log", f"--since={since}T00:00:00", "--format=%cs%x09%an").splitlines():
        when, name = line.split("\t", 1)
        if not re.search(r"\[bot\]|\bbot$|github-actions", name, re.I):
            months.setdefault(when[:7], []).append(name)
    months.pop(datetime.date.today().isoformat()[:7], None)
    return [{"month": m, "people": len(set(n)), "each": round(len(n) / len(set(n)), 1)} for m, n in sorted(months.items())]


LIMITS = ["Only what the pages and the code repository show. Work in other repositories, customer calls and private dashboards are not here, so an unanswered bet may have an answer inside the company.",
          "A model marked each bet from the titles of merged changes and the team's next page, not from the code itself. Open the changes before acting on one.",
          "The notes on new bets say whether a check is there, not whether the bet will work. On 40 real experiments at GitLab, guessing that beforehand was no better than a coin toss.",
          "Shipping in part counts as shipping. More merged changes is more output, not more value."]


def page(a, bets):
    data = {"company": a.company, "code_url": a.code_url, "bets": [{k: v for k, v in b.items() if k != "text"} for b in bets], "output": output(a.code, a.since) if a.code else [], "limits": LIMITS}
    html = (HERE / "page.html").read_text().replace("/*DATA*/", json.dumps(data, ensure_ascii=False).replace("<", "\\u003c"))
    a.out.write_text(html)
    print(f"Wrote {a.out}.")


def main(argv=None):
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("--file", type=Path, default=Path("bets.json"))
    sub = p.add_subparsers(dest="do", required=True)
    today = datetime.date.today().isoformat()
    for name, needs in {"read": ("pages", "glob", "quarter", "on"), "trace": ("code", "pages", "glob", "quarter", "to", "later"), "advise": ("quarter",)}.items():
        s = sub.add_parser(name)
        for n in needs:
            s.add_argument("--" + n, required=True)
        if name == "trace":
            s.add_argument("--from", dest="since", required=True)
    sub.add_parser("due").add_argument("--on", default=today)
    s = sub.add_parser("answer")
    s.add_argument("id")
    s.add_argument("words")
    s.add_argument("--worked", choices=("yes", "no"))
    s = sub.add_parser("own")
    s.add_argument("id")
    s.add_argument("--who", required=True, help="a role or a name")
    s.add_argument("--sure", type=int, required=True, help="chance in percent that it moves the result")
    sub.add_parser("account")
    for name in ("brief", "measure"):
        s = sub.add_parser(name)
        s.add_argument("id")
        if name == "measure":
            s.add_argument("counts")
            s.add_argument("--uneven", action="store_true")
        s.add_argument("--base", type=float, required=name == "measure", help="share of customers who do it today")
        s.add_argument("--lift", type=float, required=name == "measure", help="smallest change worth having; below zero if less is better")
    s = sub.add_parser("page")
    s.add_argument("--company", required=True)
    s.add_argument("--out", type=Path, required=True)
    s.add_argument("--code")
    s.add_argument("--since", default=today[:4] + "-01-01")
    s.add_argument("--code-url", default="")
    a = p.parse_args(argv)
    bets = load(a.file)
    if a.do == "due":
        return int(due(a, bets))
    if a.do == "account":
        account(bets)
        return 0
    if a.do == "brief":
        brief(a, bets)
        return 0
    if a.do == "page":
        page(a, bets)
        return 0
    try:
        save(a.file, {"read": read, "trace": trace, "advise": advise, "answer": answer, "own": own, "measure": measure}[a.do](a, bets))
    except model.ModelError as e:
        sys.exit(str(e))
    return 0


if __name__ == "__main__":
    sys.exit(main())
