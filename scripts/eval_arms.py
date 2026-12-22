#!/usr/bin/env python3
"""Build the S20 ablation arms: the no-Docker plugin, and copies of it each missing one component.

`claude plugin eval` compares a plugin only with no plugin (its with-without ablation), and its
target must have a plugin.json. So each arm is its own plugin folder, run as its own target; every
run also gets the no-plugin baseline. Components are removed structurally, by leaving out a hook
registration or a file, so an arm differs from `lean` only in what it drops and the hook code is
the same in all of them.

    python3 scripts/eval_arms.py --out ~/youk-eval/arms            # every arm
    python3 scripts/eval_arms.py --out DIR --arms lean no-guard    # some

Arms:
  lean         the plugin as /plugin install youk@youk gives it
  no-guard     no PreToolUse hook (force-push, push to main, .env and the write gates)
  no-context   SessionStart injects nothing (no lean rules, no direction gate)
  no-gate      SessionStart injects the lean rules without the direction gate
  no-prompt    no UserPromptSubmit hook (per-turn brief, nudges, generation frame)
  no-skills    no skills
"""
from __future__ import annotations

import argparse
import json
import shutil
import sys
from pathlib import Path

REPO = Path(__file__).resolve().parent.parent
CONTEXT = Path("bench/arms/lean/no-server.md")
# What a plugin hook reads at run time. Everything else in the repo stays out of the arm.
# The two servers/core/src files are imported by pre_tool_use and user_prompt_submit (found with
# modulefinder over plugin/scripts); tests/test_eval_arms.py runs every hook from a moved arm.
SHIPPED = ["plugin/scripts", "servers/shared", "bench/arms/lean", "config/routes.yaml",
           "knowledge/default-contracts.md", "servers/core/src/verification_contract.py",
           "servers/core/src/voice_fingerprint.py"]
ARMS = ("lean", "no-guard", "no-context", "no-gate", "no-prompt", "no-skills")
_GATE_START = "- A task that touches several files or needs a design choice"


def _entry(repo: Path) -> dict:
    return json.loads((repo / ".claude-plugin" / "marketplace.json").read_text())["plugins"][0]


def without_gate(context: str) -> str:
    """The no-server context minus the direction gate: its lead-in line and the four lines of it."""
    lines = context.splitlines()
    start = next(i for i, ln in enumerate(lines) if ln.startswith(_GATE_START))
    end = next(i for i, ln in enumerate(lines) if ln.startswith("If step 2 or 3"))
    return "\n".join(lines[:start] + lines[end + 1:]) + "\n"


def build(arm: str, out: Path, repo: Path = REPO) -> Path:
    if arm not in ARMS:
        raise ValueError(f"unknown arm {arm!r}; one of {', '.join(ARMS)}")
    dest = out / arm
    if dest.exists():
        shutil.rmtree(dest)
    entry = _entry(repo)
    for rel in SHIPPED:
        src = repo / rel
        if src.is_dir():
            shutil.copytree(src, dest / rel, ignore=shutil.ignore_patterns("__pycache__"))
        else:
            (dest / rel).parent.mkdir(parents=True, exist_ok=True)
            shutil.copy2(src, dest / rel)
    if arm != "no-skills":
        for skill in entry["skills"]:
            shutil.copytree(repo / skill, dest / skill)

    hooks = json.loads((repo / "hooks" / "hooks.json").read_text())
    drop = {"no-guard": "PreToolUse", "no-prompt": "UserPromptSubmit"}.get(arm)
    if drop:
        del hooks["hooks"][drop]
    (dest / "hooks").mkdir(parents=True, exist_ok=True)
    (dest / "hooks" / "hooks.json").write_text(json.dumps(hooks, indent=2) + "\n")

    if arm == "no-context":
        (dest / CONTEXT).write_text("")
    elif arm == "no-gate":
        (dest / CONTEXT).write_text(without_gate((repo / CONTEXT).read_text()))

    manifest = {k: entry[k] for k in ("name", "version", "author", "homepage", "repository",
                                       "license", "keywords")}
    manifest["description"] = f"youk ablation arm {arm}: {entry['description']}"
    (dest / ".claude-plugin").mkdir(parents=True, exist_ok=True)
    (dest / ".claude-plugin" / "plugin.json").write_text(json.dumps(manifest, indent=2) + "\n")
    return dest


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--out", type=Path, required=True, help="folder to build the arms into")
    ap.add_argument("--arms", nargs="+", default=list(ARMS), choices=ARMS)
    args = ap.parse_args(argv)
    out = args.out.expanduser().resolve()
    if out == REPO or REPO in out.parents:
        print(f"refusing to build arms inside the repository ({out})", file=sys.stderr)
        return 2
    for arm in args.arms:
        print(build(arm, out))
    return 0


if __name__ == "__main__":
    sys.exit(main())
