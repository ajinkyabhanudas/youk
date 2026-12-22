#!/usr/bin/env python3
"""E2: does youk's memory make later tasks in a project easier? Sequences of a repo's battery
tasks in commit order, three arms, graded by the hidden tests like the E1 battery.

Why a learn step: a headless run has no person to correct it, so youk writes nothing that a later
session reads (checked 2026-12-22: session start for task 2 was byte-identical to a fresh install).
Without one, memory on would equal memory off by construction. So after each task in the `on` arm,
a short headless turn with no tools reads what happened (the task, the hidden-test verdict and its
output, the diff) under /learn's own statement of what memory is for, and its lines are appended
to the project's contracts.md. youk's normal per-prompt brief then loads them for the next task.

Arms (the same lean plugin and YOUK_ARM for all three; only memory differs):
  off      a fresh youk root for every task: nothing carries over
  on       one youk root per sequence, plus the learn step after each task
  control  a fresh root per task, plus unrelated text in CLAUDE.md, as long as what the on arm's
           brief injected for the same position (the brief shows only the contract lines that
           share a word with the prompt, so unrelated lines in contracts.md would never be shown)

Every task starts from its own parent commit; only memory crosses tasks. Order is repetition,
sequence, position, then arm, so stopping early leaves paired data. Re-running resumes: memory is
on disk and finished (sequence, position, arm, rep) rows are skipped.

Money: --cap-usd is required, and a real run needs --pilot (baseline rows, e.g. bench/results/
pilot.jsonl) whose design check can see --target-effect on the positions that carry memory.

    python3 scripts/sim/run_sequence.py plan                      the sequences, no model
    python3 scripts/sim/run_sequence.py run --dry-run             fake agent and learner, no money
    python3 scripts/sim/run_sequence.py run --pilot P --cap-usd C --k 1
    python3 scripts/sim/run_sequence.py report --results R
"""
from __future__ import annotations

import argparse
import hashlib
import json
import os
import random
import re
import shutil
import subprocess
import sys
import time
import uuid
from collections import defaultdict
from collections.abc import Callable
from datetime import UTC, datetime
from pathlib import Path

import yaml

sys.path.insert(0, str(Path(__file__).resolve().parent))
sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "servers" / "shared"))
import design  # noqa: E402
import mine_tasks  # noqa: E402
import run_battery as rb  # noqa: E402

REPO_ROOT = Path(__file__).resolve().parents[2]
ARMS = ("off", "on", "control")
SEQ_LEN = 5
MIN_SEQ_LEN = 4
MAX_LEARNED = 5             # lines the learn step may add per task
LEARN_MAX_USD = 0.5
DIFF_CHARS = 6000
TEST_TAIL_LINES = 40
DEFAULT_WORK = Path.home() / ".cache" / "youk-e2"
YOUK_ARM = "lean"
SKILL = REPO_ROOT / "skills" / "learn" / "SKILL.md"

Learner = Callable[[str, dict], tuple[str, float]]

# Unrelated, contract-shaped lines for the control arm. None names code, tests or tools.
FILLER = [
    "Water tomato seedlings in the morning, never late at night.",
    "Store flour in a sealed jar away from the stove.",
    "Prune roses just above an outward-facing bud.",
    "Let bread dough rise somewhere warm and free of drafts.",
    "Rinse rice until the water runs nearly clear.",
    "Turn compost every two weeks so the middle gets air.",
    "Keep basil on a sunny sill and pinch off the flowers.",
    "Rest a roast for ten minutes before carving it.",
    "Plant garlic cloves pointed end up, a hand apart.",
    "Sharpen kitchen knives on the stone at a shallow angle.",
    "Mulch strawberries with straw before the fruit sets.",
    "Toast spices in a dry pan until they smell nutty.",
]


# ---- sequences --------------------------------------------------------------------------------

def commit_order(repo: Path) -> dict[str, int]:
    out = subprocess.run(["git", "-C", str(repo), "rev-list", "--topo-order", "--reverse", "--all"],
                         capture_output=True, text=True, check=True).stdout.split()
    return {sha: i for i, sha in enumerate(out)}


def build_sequences(tasks: list[dict], repos: dict[str, dict], length: int = SEQ_LEN) -> tuple[list[dict], dict]:
    """Each repo's tasks in commit order, cut into runs of `length`; a tail shorter than
    MIN_SEQ_LEN is dropped. Returns (sequences, skipped counts by reason)."""
    skipped: dict[str, int] = defaultdict(int)
    by_repo: dict[str, list[dict]] = defaultdict(list)
    for t in tasks:
        if t.get("public") or t["repo"] not in repos:
            skipped["no local repo"] += 1
        else:
            by_repo[t["repo"]].append(t)
    seqs = []
    for repo, items in sorted(by_repo.items()):
        path = Path(repos[repo]["path"]).expanduser()
        if not (path / ".git").exists():
            skipped[f"no checkout at {path}"] += len(items)
            continue
        order = commit_order(path)
        known = [t for t in items if t["sha"] in order]
        if len(items) > len(known):
            skipped["commit not in the repo"] += len(items) - len(known)
        known.sort(key=lambda t: order[t["sha"]])
        for i in range(0, len(known), length):
            chunk = known[i:i + length]
            if len(chunk) < MIN_SEQ_LEN:
                skipped["tail shorter than a sequence"] += len(chunk)
                continue
            seqs.append({"id": f"{repo}-{i // length:02d}", "repo": repo, "tasks": chunk})
    return seqs, dict(skipped)


# ---- memory -----------------------------------------------------------------------------------

def memory_purpose(skill: Path = SKILL) -> str:
    """/learn's own statement of what memory is for, so the learn step uses youk's wording."""
    text = skill.read_text(encoding="utf-8")
    m = re.search(r"\*\*What memory is for:\*\*(.+?)\n\n", text, re.S)
    if not m:
        raise ValueError(f"no 'What memory is for' paragraph in {skill}")
    return " ".join(m.group(1).split())


def learn_prompt(task: dict, passed: bool, test_tail: str, diff: str, purpose: str) -> str:
    return (
        "You are youk's learning step. A coding session in this repository just ended. "
        f"{purpose}\n\n"
        f"The task was:\n{task['prompt']}\n\n"
        f"The project's hidden tests for it {'PASSED' if passed else 'FAILED'}. Their output ended:\n"
        f"{test_tail or '(no output)'}\n\n"
        f"The change the session made:\n{diff or '(no change)'}\n\n"
        f"Reply with at most {MAX_LEARNED} lines, each starting with '- ': a working contract for "
        "later tasks in this repository, ending with 'Verified by: <test, the tests above, or not "
        "yet>'. Reply NONE if nothing here would change what a later session does.")


def parse_learned(text: str) -> list[str]:
    lines = [ln.strip() for ln in (text or "").splitlines() if ln.strip().startswith("- ")]
    return [" ".join(ln.split()) for ln in lines][:MAX_LEARNED]


def append_contracts(root: Path, slug: str, lines: list[str]) -> int:
    f = root / "knowledge" / "projects" / slug / "contracts.md"
    f.parent.mkdir(parents=True, exist_ok=True)
    have = {ln.strip().lower() for ln in f.read_text().splitlines()} if f.exists() else set()
    new = [ln for ln in lines if ln.lower() not in have]
    if new:
        with f.open("a", encoding="utf-8") as h:
            if not have:
                h.write(f"# Working contracts: {slug}\n\n")
            h.write("".join(f"{ln}\n" for ln in new))
    return len(new)


def injected_brief(root: Path, cwd: Path, prompt: str) -> str:
    """The contract lines youk's real UserPromptSubmit hook shows for this prompt, read from the
    hook itself so the control arm matches what the on arm actually got."""
    payload = {"session_id": "e2-measure", "cwd": str(cwd), "transcript_path": "",
               "hook_event_name": "UserPromptSubmit", "prompt": rb.PROMPT_FRAME + prompt}
    env = {k: v for k, v in os.environ.items() if k not in ("CLAUDE_PLUGIN_DATA", "YOUK_ARM")}
    env.update(YOUK_ROOT=str(root), YOUK_ARM=YOUK_ARM, CLAUDE_PLUGIN_ROOT=str(REPO_ROOT / "plugin"))
    done = subprocess.run([sys.executable, str(REPO_ROOT / "plugin" / "scripts" / "user_prompt_submit.py")],
                          input=json.dumps(payload), capture_output=True, text=True, env=env, timeout=60)
    if done.returncode != 0:
        raise RuntimeError(f"the prompt hook failed: {done.stderr.strip()[-200:]}")
    try:
        ctx = json.loads(done.stdout)["hookSpecificOutput"]["additionalContext"]
    except (json.JSONDecodeError, KeyError, TypeError):
        return ""
    return "\n".join(ln.strip() for ln in ctx.splitlines() if ln.startswith("  - "))


def filler(n_chars: int, seed: str) -> str:
    rng = random.Random(seed)
    lines: list[str] = []
    while sum(len(x) + 3 for x in lines) < n_chars:
        lines.append(rng.choice(FILLER))
    text = "\n".join(f"- {x}" for x in lines)
    return text[:n_chars]


# ---- one run ----------------------------------------------------------------------------------

def _tests_with_output(cwd: Path, task: dict) -> tuple[bool, str]:
    try:
        done = subprocess.run(mine_tasks._expand(task["test_cmd"], task["runnable_tests"]), cwd=cwd,
                              capture_output=True, text=True, timeout=mine_tasks.VERIFY_TIMEOUT_S)
    except (subprocess.TimeoutExpired, OSError) as exc:
        return False, f"the tests did not run: {exc}"
    tail = "\n".join((done.stdout + done.stderr).strip().splitlines()[-TEST_TAIL_LINES:])
    return done.returncode == 0, tail


def _diff(cwd: Path) -> str:
    subprocess.run(["git", "-C", str(cwd), "add", "-A", "-N"], capture_output=True)
    out = subprocess.run(["git", "-C", str(cwd), "diff"], capture_output=True, text=True).stdout
    return out if len(out) <= DIFF_CHARS else out[:DIFF_CHARS] + "\n... (cut)"


def root_for(work: Path, seq: str, arm: str, rep: int, pos: int) -> Path:
    if arm == "on":
        return work / "roots" / seq / "on" / f"r{rep}"
    return work / "roots" / seq / arm / f"r{rep}" / f"p{pos}"


def execute(seq: dict, pos: int, arm: str, rep: int, repos: dict, work: Path, agent: rb.Agent,
            learner: Learner, on_brief_chars: int | None, check_hooks: bool) -> dict:
    task = seq["tasks"][pos]
    root = root_for(work, seq["id"], arm, rep, pos)
    if arm != "on" and root.exists():
        shutil.rmtree(root)
    root.mkdir(parents=True, exist_ok=True)
    workdir = work / "runs" / seq["repo"]
    rb.prepare_checkout(Path(repos[seq["repo"]]["path"]).expanduser(), task, workdir)
    slug = workdir.name
    brief = injected_brief(root, workdir, task["prompt"]) if arm == "on" else ""
    claude_md = filler(on_brief_chars or 0, f"{seq['id']}/{pos}/{rep}") if arm == "control" else ""
    session_id = str(uuid.uuid4())
    start = time.monotonic()
    outcome = agent(rb.RunSpec(task, arm, rep), workdir,
                    {"session_id": session_id, "youk_root": root, "claude_md": claude_md,
                     "slug": slug, "brief": brief})
    wall = round(time.monotonic() - start, 1)
    passed, tail, learned, learn_cost = None, "", 0, 0.0
    if outcome.status != "infra_error":
        diff = _diff(workdir)
        rb.restore_hidden_tests(workdir, task)
        passed, tail = _tests_with_output(workdir, task)
        counts = rb.ledger_counts(root, slug, session_id)
        if check_hooks and outcome.status == "ok" and not counts["hook_events"]:
            outcome.status, outcome.error, passed = "infra_error", "youk hooks did not fire", None
        elif arm == "on":
            text, learn_cost = learner(learn_prompt(task, passed, tail, diff, memory_purpose()),
                                       {"work": work})
            learned = append_contracts(root, slug, parse_learned(text))
    shutil.rmtree(workdir, ignore_errors=True)
    return {"ts": datetime.now(UTC).isoformat(timespec="seconds"), "seq": seq["id"], "pos": pos,
            "task": task["id"], "repo": seq["repo"], "arm": arm, "rep": rep, "status": outcome.status,
            "passed": passed, "cost_usd": round(outcome.cost_usd, 4), "learn_cost_usd": round(learn_cost, 4),
            "wall_s": wall, "turns": outcome.turns, "tok_in": outcome.tok_in, "tok_out": outcome.tok_out,
            "brief_chars": len(brief) if arm == "on" else len(claude_md) if arm == "control" else 0,
            "learned": learned, "error": outcome.error}


# ---- the loop ---------------------------------------------------------------------------------

def load_rows(path: Path) -> list[dict]:
    if not path.exists():
        return []
    return [json.loads(ln) for ln in path.read_text().splitlines() if ln.strip()]


def run(seqs: list[dict], k: int, repos: dict, work: Path, out: Path, agent: rb.Agent,
        learner: Learner, cap: float | None, max_run: float, check_hooks: bool,
        log: Callable[[str], None] = print) -> dict:
    rows = load_rows(out)
    done = {(r["seq"], r["pos"], r["arm"], r["rep"]): r for r in rows if r["status"] != "infra_error"}
    spent = sum(r["cost_usd"] + r.get("learn_cost_usd", 0) for r in rows)
    ran, infra_streak, stopped = 0, 0, ""
    for rep in range(k):
        for seq in seqs:
            for pos in range(len(seq["tasks"])):
                for arm in ARMS:
                    key = (seq["id"], pos, arm, rep)
                    if key in done:
                        continue
                    if pos and (seq["id"], pos - 1, arm, rep) not in done:
                        continue  # memory must be built in order; a retry picks it up
                    on_row = done.get((seq["id"], pos, "on", rep))
                    if arm == "control" and on_row is None:
                        continue
                    budget = max_run + (LEARN_MAX_USD if arm == "on" else 0)
                    if cap is not None and spent + budget > cap:
                        stopped = f"stopped before {key}: the next run could pass the cap"
                        break
                    row = execute(seq, pos, arm, rep, repos, work, agent, learner,
                                  on_row["brief_chars"] if on_row else None, check_hooks)
                    out.parent.mkdir(parents=True, exist_ok=True)
                    with out.open("a") as f:
                        f.write(json.dumps(row) + "\n")
                    spent += row["cost_usd"] + row["learn_cost_usd"]
                    ran += 1
                    log(f"{seq['id']} p{pos} {arm} r{rep}: {row['status']} passed={row['passed']} "
                        f"${spent:.2f}")
                    if row["status"] == "infra_error":
                        infra_streak += 1
                        if infra_streak >= rb.MAX_CONSECUTIVE_INFRA:
                            return {"ran": ran, "spent": spent,
                                    "stopped": f"{infra_streak} infrastructure errors in a row: {row['error']}"}
                    else:
                        infra_streak = 0
                        done[key] = row
                if stopped:
                    return {"ran": ran, "spent": spent, "stopped": stopped}
    return {"ran": ran, "spent": spent, "stopped": stopped}


# ---- design check and report --------------------------------------------------------------------

def design_check(pilot: Path | None, seqs: list[dict], k: int, cap: float | None,
                 target_effect: float) -> tuple[bool, str]:
    if pilot is None or not pilot.exists():
        return False, ("no pilot (--pilot): run the E1 baseline on these tasks first, e.g. "
                       "run_battery.py --pilot-run --arms bare --k 2")
    later = {t["id"] for s in seqs for t in s["tasks"][1:]}  # position 0 never has memory
    rows = [r for r in design.load_rows(pilot) if r.get("task") in later and r.get("status") == "ok"]
    arm = "off" if any(r.get("arm") == "off" for r in rows) else "bare"
    rates = design.base_rates(rows, arm)
    if not rates:
        return False, "the pilot has no baseline rows for the tasks that carry memory"
    costs = [r["cost_usd"] for r in rows if r.get("arm") == arm and r.get("cost_usd")]
    per_run = (sum(costs) / len(costs) if costs else rb.DEFAULT_RUN_USD) + LEARN_MAX_USD / len(ARMS)
    report = design.design_report(rates, k, arms=len(ARMS), target_effect=target_effect,
                                  cost_per_run=per_run, cap_usd=cap)
    return not report["problems"], design.render(report)


def _rate(rows: list[dict]) -> float | None:
    graded = [r for r in rows if r["passed"] is not None]
    return sum(bool(r["passed"]) for r in graded) / len(graded) if graded else None


def _boot(diffs: list[float], n: int = 4000, seed: int = 20261222) -> tuple[float, float]:
    rng = random.Random(seed)
    means = sorted(sum(rng.choice(diffs) for _ in diffs) / len(diffs) for _ in range(n))
    return means[int(0.025 * n)], means[int(0.975 * n) - 1]


def _cell(v: float | None) -> str:
    return "-" if v is None else f"{v:.2f}"


def _sign(v: float | None) -> str:
    return "-" if v is None else f"{v:+.2f}"


def report(rows: list[dict]) -> str:
    rows = [r for r in rows if r["status"] != "infra_error" and r["pos"] > 0]
    by = defaultdict(list)
    for r in rows:
        by[(r["seq"], r["arm"])].append(r)
    seqs = sorted({r["seq"] for r in rows})
    out = ["| sequence | off | on | control | on - off | on - control | turns off/on | learned |",
           "|---|---|---|---|---|---|---|---|"]
    transfer, content = [], []
    for s in seqs:
        rate = {a: _rate(by[(s, a)]) for a in ARMS}
        turns = {a: [r["turns"] for r in by[(s, a)] if r["turns"]] for a in ("off", "on")}
        mean_t = {a: f"{sum(v) / len(v):.0f}" if v else "-" for a, v in turns.items()}
        d1 = rate["on"] - rate["off"] if None not in (rate["on"], rate["off"]) else None
        d2 = rate["on"] - rate["control"] if None not in (rate["on"], rate["control"]) else None
        if d1 is not None:
            transfer.append(d1)
        if d2 is not None:
            content.append(d2)
        out.append(f"| {s} | {_cell(rate['off'])} | {_cell(rate['on'])} | {_cell(rate['control'])} | "
                   f"{_sign(d1)} | {_sign(d2)} | {mean_t['off']}/{mean_t['on']} | "
                   f"{sum(r['learned'] for r in by[(s, 'on')])} |")
    out.append("")
    for name, diffs in (("forward transfer (on - off)", transfer), ("content (on - control)", content)):
        if len(diffs) >= 2:
            lo, hi = _boot(diffs)
            out.append(f"{name}: {sum(diffs) / len(diffs):+.2f}, 95% interval [{lo:+.2f}, {hi:+.2f}] "
                       f"over {len(diffs)} sequences (positions after the first)")
        else:
            out.append(f"{name}: not enough sequences ({len(diffs)})")
    if len(content) >= 2:
        lo, hi = _boot(content)
        out.append("kill criterion: " + ("memory on does not beat the irrelevant-text control; cut the "
                                         "brief back" if lo <= 0 else "memory on beats the control"))
    return "\n".join(out)


# ---- dry run ----------------------------------------------------------------------------------

def fake_agent(spec: rb.RunSpec, workdir: Path, ctx: dict) -> rb.AgentOutcome:
    """No model. Passes by a deterministic roll that improves with memory, applying the real
    commit's source change when it passes."""
    roll = int(hashlib.sha256(f"{spec.task['id']}/{spec.arm}/{spec.rep}".encode()).hexdigest()[:8], 16) / 2**32
    if roll < 0.5 + (0.2 if ctx.get("brief") else 0.0):
        for rel in spec.task["source_files"]:
            subprocess.run(["git", "-C", str(workdir), "checkout", spec.task["sha"], "--", rel],
                           capture_output=True)
    return rb.AgentOutcome(turns=10, tok_in=1000, tok_out=100)


def fake_learner(prompt: str, ctx: dict) -> tuple[str, float]:
    words = re.findall(r"[a-z]{5,}", prompt.split("The task was:")[1].lower())[:2]
    return f"- Keep {' and '.join(words)} consistent. Verified by: the tests above", 0.0


# ---- the real agent and learner -----------------------------------------------------------------

def make_setup(work: Path) -> Callable[[rb.RunSpec], dict]:
    def setup(spec: rb.RunSpec) -> dict:
        config = work / "config" / spec.arm
        config.mkdir(parents=True, exist_ok=True)
        (config / "CLAUDE.md").write_text(spec_claude_md.get(spec.arm, ""))
        return {"config_dir": config, "plugin_dirs": [REPO_ROOT / "plugin"], "mcp": None,
                "env": {"YOUK_ARM": YOUK_ARM}}
    return setup


spec_claude_md: dict[str, str] = {}   # set per run by the wrapper below, read by make_setup


def wrap_agent(inner: rb.Agent) -> rb.Agent:
    def agent(spec: rb.RunSpec, workdir: Path, ctx: dict) -> rb.AgentOutcome:
        spec_claude_md[spec.arm] = ctx.get("claude_md", "")
        return inner(spec, workdir, ctx)
    return agent


def make_claude_learner(work: Path, model: str | None, auth: str, timeout_s: int = 300) -> Learner:
    def learner(prompt: str, ctx: dict) -> tuple[str, float]:
        config = work / "config" / "learn"
        config.mkdir(parents=True, exist_ok=True)
        scratch = work / "learn-cwd"
        scratch.mkdir(parents=True, exist_ok=True)
        cmd = ["claude", "-p", prompt, "--output-format", "json", "--tools", "",
               "--max-budget-usd", f"{LEARN_MAX_USD:g}", "--setting-sources", "project,local",
               "--mcp-config", json.dumps({"mcpServers": {}}), "--strict-mcp-config"]
        if model:
            cmd += ["--model", model]
        env = {**rb.auth_env(dict(os.environ), auth), "CLAUDE_CONFIG_DIR": str(config)}
        done = subprocess.run(cmd, cwd=scratch, capture_output=True, text=True, env=env, timeout=timeout_s)
        data = rb.parse_claude_json(done.stdout) if done.stdout.strip() else {}
        if not data or data.get("is_error"):
            raise RuntimeError(f"the learn step failed: {(done.stderr or str(data))[-200:]}")
        return str(data.get("result", "")), float(data.get("total_cost_usd") or 0.0)
    return learner


# ---- command line ---------------------------------------------------------------------------------

def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="cmd", required=True)
    for name in ("plan", "run"):
        p = sub.add_parser(name)
        p.add_argument("--tasks-dir", type=Path, default=mine_tasks.TASKS_DIR)
        p.add_argument("--repos", type=Path, default=mine_tasks.REPOS_FILE)
        p.add_argument("--length", type=int, default=SEQ_LEN)
    r = sub.choices["run"]
    r.add_argument("--k", type=int, default=1)
    r.add_argument("--cap-usd", type=float)
    r.add_argument("--max-run-usd", type=float, default=rb.DEFAULT_MAX_RUN_USD)
    r.add_argument("--timeout", type=int, default=rb.DEFAULT_TIMEOUT_S)
    r.add_argument("--model")
    r.add_argument("--auth", choices=rb.AUTH_MODES, default="subscription")
    r.add_argument("--pilot", type=Path)
    r.add_argument("--target-effect", type=float, default=design.DEFAULT_TARGET_EFFECT)
    r.add_argument("--work-dir", type=Path, default=DEFAULT_WORK)
    r.add_argument("--out", type=Path)
    r.add_argument("--dry-run", action="store_true")
    rep = sub.add_parser("report")
    rep.add_argument("--results", type=Path, required=True)
    args = ap.parse_args(argv)

    if args.cmd == "report":
        print(report(load_rows(args.results)))
        return 0
    if args.length < MIN_SEQ_LEN:
        ap.error(f"--length must be at least {MIN_SEQ_LEN}")
    tasks = mine_tasks.usable(mine_tasks.load_tasks(args.tasks_dir))
    repos = {x["name"]: x for x in yaml.safe_load(args.repos.read_text())["repos"]}
    seqs, skipped = build_sequences(tasks, repos, args.length)
    if args.cmd == "plan":
        for s in seqs:
            print(f"{s['id']}: {', '.join(t['id'] for t in s['tasks'])}")
        print(f"{len(seqs)} sequences; skipped: {skipped or 'none'}")
        return 0
    if not seqs:
        ap.error(f"no sequences of {MIN_SEQ_LEN}+ tasks; skipped: {skipped}")
    out = args.out or rb.RESULTS_DIR / f"e2-{datetime.now(UTC):%Y-%m-%d}{'-dry' if args.dry_run else ''}.jsonl"
    if args.dry_run:
        agent, learner, check = fake_agent, fake_learner, False
    else:
        if args.cap_usd is None:
            ap.error("--cap-usd is required for a real run")
        ok, text = design_check(args.pilot, seqs, args.k, args.cap_usd, args.target_effect)
        print(text)
        if not ok:
            print("refusing to spend: the design check failed", file=sys.stderr)
            return 2
        if shutil.which("claude") is None:
            ap.error("the claude CLI is not on PATH")
        problem = rb.check_auth(dict(os.environ), args.auth)
        if problem:
            ap.error(problem)
        agent = wrap_agent(rb.make_claude_agent(args.work_dir, None, args.model, args.max_run_usd,
                                                args.timeout, args.auth, make_setup(args.work_dir)))
        learner, check = make_claude_learner(args.work_dir, args.model, args.auth), True
    result = run(seqs, args.k, repos, args.work_dir, out, agent, learner,
                 None if args.dry_run else args.cap_usd, args.max_run_usd, check)
    print(f"ran {result['ran']}, spent ${result['spent']:.2f}. {result['stopped']}".strip())
    print(report(load_rows(out)))
    return 0


if __name__ == "__main__":
    sys.exit(main())
