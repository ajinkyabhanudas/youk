# S20 Ablation with claude plugin eval

Size M. Depends: S17, S19. Metric: B, V3. Replaces the paid one-shot battery as the way to judge G2.

**Goal.** Find which youk components carry weight, one at a time, and cut the rest.

**Why.** G1 found no measured benefit from full over bare (+0.07, interval +0.00 to +0.21, 14 tasks, 1.20x cost), and E1
stopped because a comparison that could detect 15 points needs about 60 informative tasks. Anthropic's harness post
(2026-03-24) says each harness component "encodes an assumption about what the model can't do on its own", that these go
stale, and that the way to find out is to remove them one at a time. Its evals post (2026-01-09) says start with 20 to 50
tasks drawn from real failures, and that a task every trial fails is usually a broken task. E1 found 2 of 4 pilot tasks at
ceiling. `claude plugin eval` already runs a no-plugin baseline arm, 3 runs per case and a dollar cap (mods-assessment.md).

**Load.** `docs/value-plan/mods-assessment.md`, `servers/shared/arms.py`, `scripts/sim/design.py`, `bench/tasks/`,
`scripts/value_report.py`, the S17 plugin.

**Verify first.** The current `claude plugin eval` flags, case format and how it reports cost; whether it can disable one
component of a plugin per arm (if not, arms are separate plugin builds).

**Build.**
- Cases from the owner's own failures: sessions with a correction, an `Interrupt` (hook event since 2.1.335) or a red test
  run in the ledger, replayed as tasks. Drop any task where bare passes every trial.
- Arms: bare; lean; lean minus one of contract guard, brief and contracts, routing ceremony, skill descriptions,
  per-turn prompt frame.
- Design check (`scripts/sim/design.py`) before any paid run; the owner sets the cap.

**Tests.** Case builder on a synthetic ledger; arm builds differ only in the removed component.

**Out of scope.** Cross-session compounding (E2).

**DoD.** Standard DoD. A table: component, delta when removed, interval, cost.

**Kill criterion.** A component whose removal moves nothing inside the detectable effect, and costs tokens or time, is cut.

**Handoff.** The cut list, and G2 judged from it.

**Status 2026-12-22: tooling done and tested; waits on the owner's pilot.**
- Verified (docs, and one real one-run load): `--ablation` is only with-without, so each arm is its own plugin folder
  (`scripts/eval_arms.py`). Runs start in an empty folder; a `fixture.sh` named in `context.scaffold_script` (needs
  `--scaffold`) recreates the project. There are no code graders, so cases use an llm judge. Result fields used:
  `cases[].arms.with|without[].passed/costUsd/error/skippedPaidGraders`, `graders[].scored/explanation`, top `costUsd`.
- Arms: lean, no-guard, no-context, no-gate, no-prompt, no-skills. Tests: each differs from lean only in its component,
  and every hook runs from a moved arm (this found two `servers/core/src` modules the hooks import).
- Cases (`scripts/eval_cases.py`): each correction in `knowledge/corrections.jsonl` replays the prompt before the
  corrected reply, in the project at the last commit before it; the judge passes a run only if it avoids that mistake.
  Written outside the repo, never committed. Not used yet: ledger test failures (hashed ids, no prompt) and `Interrupt`
  (youk does not register that hook).
- Runner (`scripts/eval_ablation.py`): pilot, check (design.py; refuses to spend if it cannot see the target), run,
  report. A run the cap left unjudged reads `passed: false`; it is excluded, never counted as a fail.
- Bash: cases list it, but it is usable only with the runner's `--allow-bash` (`--allow-tools Bash`, needs an OS
  sandbox). Without it, corrections about commits, pushes or tests pass in every arm and drop out as ceiling cases.
- Open, to check on the first pilot (`--keep-temp`): whether the hooks get `CLAUDE_PLUGIN_DATA` inside an eval run, and
  whether state carries over between runs.

Owner's run (each paid step takes `--cap-usd`):
```
python3 scripts/eval_arms.py  --out ~/youk-eval/arms
python3 scripts/eval_cases.py --root ~/.claude/youk --out ~/youk-eval/cases --max 50
python3 scripts/eval_ablation.py pilot  --arms ~/youk-eval/arms --cases ~/youk-eval/cases --out ~/youk-eval/out --cap-usd <pilot cap>
python3 scripts/eval_ablation.py check  --out ~/youk-eval/out --cap-usd <run cap>
python3 scripts/eval_ablation.py run    --arms ~/youk-eval/arms --cases ~/youk-eval/cases --out ~/youk-eval/out --cap-usd <run cap>
python3 scripts/eval_ablation.py report --out ~/youk-eval/out
```
- 2026-12-22, after U1: recorded corrections could not be matched to transcripts (wrong session id, fixed), so existing ones build no cases. Use `eval_cases.py --from-transcripts`.
