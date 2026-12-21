# S19 Host-drift fixes

Size S. Depends: none. Metric: V3 (always-on and per-turn tokens), install correctness.

**Goal.** Close four gaps between youk and the Claude Code it now runs on, found in the 2026-12-21 review of the
changelog (2.1.333 to 2.1.353).

**Why.**
- `.claude-plugin/plugin.json` still says "No API key needed, auto-mounts from Claude Code signin". #176 showed that was
  never true and removed it everywhere else.
- Since 2.1.347, setting `CLAUDE_CONFIG_DIR` stops `~/.claude` instructions loading. The installer, `install_hooks.py`
  and the doctor only know `~/.claude`, so they patch a file Claude Code no longer reads.
- `claude plugin validate --strict` now flags plugin files that never load. youk had a manifest that silently loaded
  nothing (#194); nothing in CI would catch a repeat.
- The UserPromptSubmit hook adds a frame to every prompt (log, vp/20). The footprint table counts once-per-session
  context only, so this per-turn cost is unmeasured.

**Load.** `.claude-plugin/plugin.json`, `scripts/lib/hosts.sh`, `scripts/install_hooks.py`, `scripts/doctor.sh`,
`plugin/scripts/user_prompt_submit.py` (or whichever script the hook runs), `scripts/footprint.py`, `.github/workflows/`.

**Verify first.** That `claude plugin validate` exists in the CLI version CI can install, and what it exits with on youk today.

**Build.**
- Correct the manifest's install note and `min_version`.
- Resolve the Claude Code config dir as `CLAUDE_CONFIG_DIR` else `~/.claude`, in one place each for shell and Python.
  Taken as given: Claude Code does not expand a leading `~` (2.1.352 warns about it), so the installer refuses one.
- CI step running `claude plugin validate --strict` on the repo (skip with a message if the CLI cannot be installed).
- `footprint.py` reports per-turn hook context (chars/4 of the frame for a typical prompt), with a ratchet.

**Tests.** Config-dir resolution with and without the variable (and with `~`); footprint per-turn figure on a fixed prompt.

**Out of scope.** Cutting the per-turn frame. That is S20's call, from data.

**DoD.** Standard DoD.

**Kill criterion.** None (correctness fixes).

**Handoff.** Per-turn token figure; the validate result.
