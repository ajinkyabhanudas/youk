#!/usr/bin/env python3
"""Run the S20 ablation with `claude plugin eval` and report what each youk component is worth.

Steps, in order (each paid step needs --cap-usd, passed on as --max-cost-usd):

  pilot   run the lean arm with its no-plugin baseline on every case    -> OUT/lean.json
  check   design check on the baseline (bare) runs: can the ablation detect --target-effect
          on the informative cases, at what cost? exits 1 if not (scripts/sim/design.py)
  run     only if check passes: each ablated arm on the informative cases -> OUT/<arm>.json
  report  the table: component, change in pass rate when removed (vs lean), 95% interval
          over cases, cost, verdict

    python3 scripts/eval_ablation.py pilot  --arms ARMS --cases CASES --out OUT --cap-usd 15
    python3 scripts/eval_ablation.py check  --out OUT --target-effect 0.15 --cap-usd 60
    python3 scripts/eval_ablation.py run    --arms ARMS --cases CASES --out OUT --cap-usd 60
    python3 scripts/eval_ablation.py report --out OUT

ARMS comes from scripts/eval_arms.py, CASES from scripts/eval_cases.py. A run that errored, or
whose judge was skipped by the cost cap, is ungraded and left out; it is never counted as a fail.
Pass --allow-bash to pilot and run alike to let cases use the shell (see `pilot --help`).
Informative cases are those the baseline passed sometimes and failed sometimes (design.py's
"mixed"): a case it always or never passes cannot show what a component adds.
"""
from __future__ import annotations

import argparse
import json
import random
import shutil
import statistics
import subprocess
import sys
from pathlib import Path

REPO = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(REPO / "scripts" / "sim"))
from design import design_report, triage  # noqa: E402

ABLATED = ("no-guard", "no-context", "no-gate", "no-prompt", "no-skills")
COMPONENT = {"no-guard": "contract guard (PreToolUse)", "no-context": "session context",
             "no-gate": "direction gate", "no-prompt": "per-turn prompt hook", "no-skills": "skills"}
BOOT = 4000
SEED = 20261222


# ── reading results ────────────────────────────────────────────────────────────

def graded(run: dict) -> bool:
    if run.get("error") or run.get("skippedPaidGraders") or run.get("aborted"):
        return False
    return not any(g.get("scored", True) and str(g.get("explanation", "")).startswith("skipped")
                   for g in run.get("graders", []))


def rates(result: dict, arm: str = "with") -> dict[str, tuple[int, int]]:
    """{case: (passes, graded runs)} for one arm of one claude plugin eval result."""
    out = {}
    for case in result.get("cases", []):
        runs = [r for r in case.get("arms", {}).get(arm, []) if graded(r)]
        out[case["name"]] = (sum(1 for r in runs if r.get("passed")), len(runs))
    return out


def cost(result: dict) -> float:
    return round(float(result.get("costUsd") or 0.0), 4)


def _load(path: Path) -> dict:
    if not path.exists():
        raise FileNotFoundError(f"{path} is missing; run the step that writes it first")
    data = json.loads(path.read_text())
    if data.get("schemaVersion") != 1 or "cases" not in data:
        raise ValueError(f"{path} is not a claude plugin eval result (schemaVersion 1)")
    return data


def baseline(out: Path) -> dict[str, tuple[int, int]]:
    lean = _load(out / "lean.json")
    if lean.get("suite", {}).get("ablation") != "with-without":
        raise ValueError("lean.json has no baseline arm; run `pilot`, which uses --ablation with-without")
    return rates(lean, "without")


def informative(out: Path) -> list[str]:
    return sorted(c for c, label in triage(baseline(out)).items() if label == "mixed")


# ── running claude plugin eval ─────────────────────────────────────────────────

def _stage(arm_dir: Path, cases: Path, only: list[str] | None) -> None:
    """claude plugin eval reads cases from a dir below the plugin, so copy them into the arm."""
    dest = arm_dir / "evals"
    dest.mkdir(parents=True, exist_ok=True)
    for old in dest.iterdir():  # replace the cases; keep results/ (the HTML reports) from earlier steps
        if old.name != "results":
            shutil.rmtree(old) if old.is_dir() else old.unlink()
    names = sorted(p.name for p in cases.iterdir() if (p / "case.yaml").exists())
    for name in names if only is None else [n for n in names if n in only]:
        shutil.copytree(cases / name, dest / name)


def run_eval(arm_dir: Path, out_json: Path, cap_usd: float, ablation: str, extra: list[str],
             allow_bash: bool = False) -> int:
    cmd = ["claude", "plugin", "eval", str(arm_dir), "--trust-plugin", "--scaffold", "--no-publish",
           "--ablation", ablation, "--max-cost-usd", f"{cap_usd:g}", "--json", str(out_json), *extra]
    if allow_bash:  # the operator's grant; cases list Bash, but without this they cannot use it
        cmd += ["--allow-tools", "Bash"]
    print("$ " + " ".join(cmd), flush=True)
    return subprocess.run(cmd).returncode


def _need_cap(args) -> float:
    if args.cap_usd is None or args.cap_usd <= 0:
        raise SystemExit("this step spends money: pass --cap-usd with the most you will pay")
    return args.cap_usd


def cmd_pilot(args) -> int:
    cap = _need_cap(args)
    args.out.mkdir(parents=True, exist_ok=True)
    _stage(args.arms / "lean", args.cases, None)
    # --keep-temp: the first run's traces show whether the hooks fired and where they wrote.
    code = run_eval(args.arms / "lean", args.out / "lean.json", cap, "with-without", ["--keep-temp"],
                    args.allow_bash)
    return code if code not in (0, 1) else 0   # 1 = some case below threshold, not an error


def check_report(out: Path, target_effect: float, cap_usd: float | None) -> dict:
    base = baseline(out)
    lean = _load(out / "lean.json")
    runs = sum(len(c.get("arms", {}).get(a, [])) for c in lean["cases"] for a in ("with", "without"))
    per_run = cost(lean) / runs if runs else 1.5
    k = max((n for _, n in base.values()), default=0)
    # `run` runs the ablated arms only (lean already ran in the pilot), so cost those.
    return design_report(base, k=k or 3, arms=len(ABLATED), target_effect=target_effect,
                         cost_per_run=round(per_run, 4), cap_usd=cap_usd)


def cmd_check(args) -> int:
    report = check_report(args.out, args.target_effect, args.cap_usd)
    print(json.dumps(report, indent=2))
    return 0 if report["ok"] else 1


def cmd_run(args) -> int:
    cap = _need_cap(args)
    report = check_report(args.out, args.target_effect, cap)
    if not report["ok"]:
        print("design check failed; not spending:\n- " + "\n- ".join(report["problems"]), file=sys.stderr)
        return 1
    cases = informative(args.out)
    per_arm = cap / len(ABLATED)
    for arm in ABLATED:
        _stage(args.arms / arm, args.cases, cases)
        code = run_eval(args.arms / arm, args.out / f"{arm}.json", per_arm, "none", [], args.allow_bash)
        if code not in (0, 1):
            print(f"{arm}: claude plugin eval exited {code}; stopping", file=sys.stderr)
            return code
    return 0


# ── the table ──────────────────────────────────────────────────────────────────

def paired(a: dict, b: dict, cases: list[str]) -> tuple[float, float, float, int] | None:
    """Mean over cases of (pass rate in a − in b), with a 95% bootstrap interval over cases."""
    diffs = [a[c][0] / a[c][1] - b[c][0] / b[c][1] for c in cases
             if a.get(c, (0, 0))[1] and b.get(c, (0, 0))[1]]
    if len(diffs) < 2:
        return None
    rng = random.Random(SEED)
    boots = sorted(statistics.fmean(rng.choices(diffs, k=len(diffs))) for _ in range(BOOT))
    return statistics.fmean(diffs), boots[int(0.025 * BOOT)], boots[int(0.975 * BOOT) - 1], len(diffs)


def verdict(delta: tuple | None, target: float) -> str:
    if delta is None:
        return "not enough graded cases"
    _, lo, hi, _ = delta
    if hi < 0:
        return "keep: removing it hurts"
    if lo > 0:
        return "removing it helps: cut"
    if -target < lo and hi < target:
        return "no effect as large as the target: cut candidate"
    return "inconclusive: interval wider than the target"


def table(out: Path, target: float) -> str:
    lean = _load(out / "lean.json")
    cases = informative(out)
    with_lean, bare = rates(lean, "with"), rates(lean, "without")
    lines = [f"Informative cases: {len(cases)} of {len(bare)}. Target effect: {target:.0%} points.", "",
             "| Removed | Change in pass rate | 95% interval | Cases | Cost | Verdict |",
             "|---|---|---|---|---|---|"]
    rows = [("the whole plugin (bare vs lean)", paired(bare, with_lean, cases), cost(lean))]
    for arm in ABLATED:
        path = out / f"{arm}.json"
        if path.exists():
            data = _load(path)
            rows.append((COMPONENT[arm], paired(rates(data, "with"), with_lean, cases), cost(data)))
    for name, d, usd in rows:
        if d is None:
            lines.append(f"| {name} | n/a | n/a | 0 | ${usd:.2f} | {verdict(d, target)} |")
        else:
            lines.append(f"| {name} | {d[0]:+.2f} | {d[1]:+.2f} to {d[2]:+.2f} | {d[3]} | "
                         f"${usd:.2f} | {verdict(d, target)} |")
    return "\n".join(lines)


def cmd_report(args) -> int:
    print(table(args.out, args.target_effect))
    return 0


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    sub = ap.add_subparsers(dest="step", required=True)
    for name, fn in (("pilot", cmd_pilot), ("check", cmd_check), ("run", cmd_run), ("report", cmd_report)):
        p = sub.add_parser(name)
        p.set_defaults(fn=fn)
        p.add_argument("--out", type=Path, required=True, help="results folder")
        p.add_argument("--target-effect", type=float, default=0.15)
        if name in ("pilot", "run"):
            p.add_argument("--arms", type=Path, required=True, help="folder from eval_arms.py")
            p.add_argument("--cases", type=Path, required=True, help="folder from eval_cases.py")
            p.add_argument("--allow-bash", action="store_true",
                           help="grant Bash (--allow-tools Bash; needs an OS sandbox, bubblewrap on "
                                "Linux). Without it a case cannot commit, push or run tests, so a "
                                "correction about those passes in every arm. Use the same setting "
                                "for pilot and run.")
        if name in ("pilot", "check", "run"):
            p.add_argument("--cap-usd", type=float)
    args = ap.parse_args(argv)
    for attr in ("out", "arms", "cases"):
        if getattr(args, attr, None) is not None:
            setattr(args, attr, getattr(args, attr).expanduser().resolve())
    return args.fn(args)


if __name__ == "__main__":
    sys.exit(main())
