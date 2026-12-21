# Getting Started with youk

Two paths: **youk-lite** (zero dependencies, any Claude agent, 60 seconds) or **full youk** (Claude Code + Docker, compounding skills). Start with lite if you're evaluating. Upgrade to full when you want the compounding loop.

---

## Path A — youk-lite (no install required)

Add this block to your project's `CLAUDE.md` (or `~/.claude/CLAUDE.md` for global use):

```markdown
# Working memory — youk-lite

## Contracts
<!-- Load verbatim every session — never paraphrase.
     When the user states a working agreement (always, never, from now on,
     remember to, make sure you): write it here immediately. Do not wait for
     end of session. -->

## Resume point
<!-- One sentence: where we stopped last session.
     If this was written more than 14 days ago: tell the user before loading it. -->

## Active decisions
<!-- Architecture/design decisions with date and rationale -->

## Direction gate (M+ tasks only)

REQUIRED before writing any code or making architecture decisions:
1. State what you're about to do in one sentence.
2. Name the assumption that, if wrong, makes this the wrong thing to do.
3. Name the simpler version of this that achieves 80% of the outcome.

If step 2 or 3 cannot be named: stop and ask the user one question before proceeding.
You MUST NOT proceed to implementation without completing this gate.
```

Just say a working agreement aloud — Claude writes it immediately (no "remember:" prefix needed). Tell Claude "update the resume point" at session end. Works in Claude Code, Claude.ai Projects, Cursor, Windsurf — anything that reads `CLAUDE.md`.

→ [Full youk-lite guide](youk-lite.md)

---

## Between A and B — the Claude Code plugin (no Docker)

In Claude Code, run `/plugin marketplace add ajinkyabhanudas/youk`, then `/plugin install youk@youk`.
You get youk's hooks and skills, with no MCP servers. Do not also run `install.sh`, because both
register the same hooks. See [hosts.md](hosts.md#plugin-install-claude-code-no-docker).

---

## Path B — full youk (agent host + Docker)

> The installer registers youk with **Claude Code or Codex**: it detects which CLI is on `PATH`, or you choose with `YOUK_HOST=claude-code|codex|none`. It also adds youk's block to that host's instructions file (`CLAUDE.md` or `AGENTS.md`). With `none` it starts the servers and prints the two MCP URLs for you to add. The steps below show the Claude Code commands; [hosts.md](hosts.md) has the Codex equivalents, what is tested, and the install paths. On Windows, run `install.sh` under Git Bash or WSL2 for any host; `install.ps1` is Claude Code only.

### No `make`? Use these equivalents

Every `make` target has a direct shell equivalent. Pick whichever works on your machine.

| Task | `make` | bash / Git Bash / WSL2 | PowerShell |
|------|--------|------------------------|------------|
| First install | `make install` | `bash scripts/install.sh` | `.\scripts\install.ps1` |
| Update + rebuild | `make update` | `git pull --rebase && bash scripts/install.sh` | `git pull --rebase; .\scripts\install.ps1` |
| Uninstall / revert | `make uninstall` | `bash scripts/uninstall.sh` | `.\scripts\uninstall.ps1` |
| Fast checkup | `make checkup-fast` | `uv run pytest tests/integration/test_l0_environment.py tests/integration/test_l1_infrastructure.py -v --tb=short -m integration --no-cov` | same (in Git Bash or WSL2) |
| Build images | `make build` | `docker build -t youk-core:latest -f servers/core/Dockerfile . && docker build -t youk-code:latest -f servers/code/Dockerfile .` | same |
| Unit tests | `make test-unit` | `uv run pytest tests/ -v -m "not integration"` | same |
| MCP handshake | `make verify-mcp` | `bash scripts/doctor.sh` | `wsl bash scripts/doctor.sh` |

### Step 1: Prerequisites

You need three things before installing youk:

**Claude Code**
The Anthropic CLI. Install from [claude.ai/code](https://claude.ai/code) or:
```bash
npm install -g @anthropic-ai/claude-code
```
Sign in with `claude` and confirm it works.

> **API key:** none needed to install. For model-assisted intent optimization, see [Optional inference provider](#optional-inference-provider). The containers do not read Claude Code's sign-in.

**Docker Desktop**
Must be installed and running. Download from [docker.com](https://www.docker.com/products/docker-desktop). After installing, verify:
```bash
docker ps  # should return a header row, not an error
```

---

## Step 2: Clone

```bash
git clone https://github.com/ajinkyabhanudas/youk ~/.claude/youk
```

If `~/.claude/` doesn't exist, Claude Code will have created it when you first ran `claude`. It's safe to add the `youk/` subdirectory here.

---

## Step 3: Install

**macOS / Linux (bash):**
```bash
cd ~/.claude/youk
bash scripts/install.sh
# or, if you have make:
make install
```

**Windows — Git Bash (VS Code terminal) or WSL2:**
```bash
cd ~/.claude/youk
bash scripts/install.sh
```
Docker Desktop must be installed with **"Use WSL 2 based engine"** enabled (Settings → General). Git Bash users: Docker Desktop for Windows handles the bridge automatically.

**Windows — PowerShell:**
```powershell
cd ~\.claude\youk
Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass
.\scripts\install.ps1
```
Run as Administrator (or with Developer Mode enabled) for symlinks. The script creates directory junctions as fallback if symlinks fail.

> `make` is optional on all platforms. `bash scripts/install.sh` is the canonical install command — `make install` just calls it.

---

## Uninstalling / reverting

To return Claude Code to its pre-youk state:

**macOS / Linux / Git Bash / WSL2:**
```bash
cd ~/.claude/youk
bash scripts/uninstall.sh      # or: make uninstall
```

**Windows — PowerShell:**
```powershell
cd "$HOME\.claude\youk"
.\scripts\uninstall.ps1
```

This reverses everything the installer added — MCP servers, skill symlinks, the hooks
plugin, the `CLAUDE.md` block, and the scheduled jobs — and removes the Docker images.
It restores `CLAUDE.md` from a snapshot the installer took **before** its first change
(kept at `~/.claude/youk-restore/`), so any content you had before youk comes back
byte-for-byte.

Your accumulated knowledge is **preserved by default** (`~/.claude/youk/knowledge`,
`state/`, and `~/.claude/audit`), so re-installing later resumes with full history. To
remove that too:

```bash
bash scripts/uninstall.sh --purge
```

Other flags: `--keep-images` (leave the Docker images), `--dry-run` (print every action
without changing anything). On PowerShell these are `-Purge`, `-KeepImages`, `-DryRun`.
The youk repo itself is left in place — delete it with `rm -rf ~/.claude/youk` (or
`Remove-Item -Recurse -Force "$HOME\.claude\youk"`) when you no longer want it.

> Note: the PowerShell installer currently appends the `CLAUDE.md` block unfenced, so on
> Windows `uninstall.ps1` will ask you to remove that one section by hand (everything else
> reverts automatically). Fence/snapshot parity for `install.ps1` is a tracked follow-up.

---

This takes about 2 minutes on first run (downloading Python packages for the Docker images). Subsequent runs use Docker's build cache and are much faster.

What the installer does:
1. Creates `~/.claude/youk/state/` (session state files)
2. Creates `~/.claude/audit/` (session audit logs)
3. Builds the `youk-core:latest` Docker image
4. Builds the `youk-code:latest` Docker image
5. Registers both as MCP servers in Claude Code
6. Writes `state/path-map.env` so containers can resolve your host paths
7. Runs `make checkup-fast` (L0+L1) to confirm environment and Docker images are healthy

If install fails, run `make checkup-fast` (or the direct equivalent from the table above) to see specific failure lines for each check.

---

## Steps 4–5: Register MCP servers + patch the instructions file

`install.sh` handles both of these automatically. If you need to run them manually:

```bash
# Start the HTTP servers (if not already running via launchd)
make -C ~/.claude/youk up

# MCP server registration
claude mcp remove youk-core 2>/dev/null || true
claude mcp remove youk-code 2>/dev/null || true
claude mcp add --scope user youk-core --transport http http://127.0.0.1:8001/mcp
claude mcp add --scope user youk-code --transport http http://127.0.0.1:8002/mcp
```

Verify with `claude mcp list` (Claude Code; other hosts have their own MCP listing) — both should show `✔ Connected`. The servers run as persistent HTTP daemons (launchd on macOS, cron on Linux) at ports 8001 and 8002.

`install.sh` also patches `~/.claude/CLAUDE.md` with the youk identity block. If you already have a CLAUDE.md, it appends without overwriting existing content.

---

## Step 6: Open a new session in your host

In a new terminal:
```bash
claude
```

youk is now running. No activation needed. When you start a session in a project directory, youk-core loads context from that project automatically.

Try these to verify it's working:
```
> what did we work on last?
> I need to fix a bug in the auth module
> I want to add a new feature — user notifications
```

youk routes silently based on task size. Small tasks get no ceremony. Large tasks get full architecture review suggestions.

---

## Verifying the full setup

youk has a hierarchical checkup suite — each layer must pass before the next runs. Run the command that matches how much you want to verify:

```bash
# Fast: environment + Docker images + MCP handshake (< 20s, no state touched)
make checkup-fast

# Static: registry, YAML integrity, doc-map — no Docker required
make checkup-static

# Full body checkup L0–L6 (requires built images, ~60s)
make checkup
```

**Layer overview:**

| Layer | What it checks | Docker? |
|-------|---------------|---------|
| L0 Environment | Python ≥3.11, docker CLI, PyYAML, model imports | No |
| L1 Infrastructure | Docker daemon, image existence, MCP handshake, critical tool list | Yes |
| L2 Route Reachability | `route_task` sizing, session lifecycle, slug correlation | Yes |
| L3 Skill Completeness | SKILL-REGISTRY.md vs SKILL.md files, `route_to_skill` for all 52 capability skills | Yes |
| L4 Integrity | YAML validity, doc-map authority paths, stale state detection | No (static) / Yes (dynamic) |
| L5 Gates | NFR gate, challenge gate, task contract gate, guardrails, proposal lifecycle | No |
| L6 End-to-End | Full session round-trip: `session_start → route_task → route_to_skill → self_heal → session_end` | Yes |

If a layer fails, subsequent layers are skipped — their results would be meaningless on a broken foundation. Fix the failing layer and re-run.

`make checkup` is the full body check. `make health-check` is the org_score / improvement proposals command (separate — runs `self_heal()` autonomously via Docker, safe for cron).

---

## Keeping youk updated

```bash
cd ~/.claude/youk && make update
```

This pulls the latest code and rebuilds Docker images. Restart Claude Code afterward to pick up the new images.

### Picking up code changes without a full rebuild

youk mounts its source code as a live Docker volume (`-v ~/.claude/youk:/youk`). Most Python changes take effect without rebuilding the image — just restart Claude Code to get a fresh container.

**Two tiers:**

| Change type | What to do | Example |
|-------------|-----------|---------|
| Code only (`.py` files inside `servers/`) | Restart Claude Code | Bug fix in `session.py`, new skill signal logic |
| Dependency or shared model change | Rebuild + restart: `make build` then restart Claude Code | New package in `pyproject.toml` (then `uv lock`), new field in `servers/shared/models.py` |

**How to tell which tier:** If `pyproject.toml`, `uv.lock` or `servers/shared/` changed, rebuild. Otherwise, restart only.

```bash
# Code-only change — restart Claude Code (close and reopen the terminal)
# Then verify:
make checkup-fast

# Dependency change — rebuild first:
make build         # or: docker build -t youk-core:latest -f servers/core/Dockerfile .
# Then restart Claude Code, then verify:
make checkup-fast
```

**Windows (PowerShell equivalent):**
```powershell
# Rebuild:
docker build -t youk-core:latest -f servers/core/Dockerfile .
docker build -t youk-code:latest -f servers/code/Dockerfile .
# Then restart Claude Code.
```

---

## What to expect in a session

**Session start:** youk-core loads contracts, resume point, and session plan from the project you're in. Pending improvement proposals surface once: "youk flagged N proposals — review them?"

**During the session:** `route_task` runs silently for every non-trivial task. Small tasks get no ceremony. For M+ tasks (features, new modules, anything non-trivial), three gates run in sequence before implementation starts:
1. `optimize_intent` — runs two checks: (a) scope ambiguity — if the implementation forks, models both paths and asks the one question that collapses it; (b) intent opacity — if the goal contains quality words ("better", "right") or mindset language ("discover the pattern"), surfaces a goal-translation question before proceeding. Both checks block until resolved. You answer once; implementation proceeds on the resolved scope and intent.
2. `nfr_check` — four questions (performance, reliability, security, observability) answered in-session. Takes seconds, produces an NFR Decision Block that anchors the implementation.
3. `check_nfr_gate` — confirms the NFR block is present before code is written. Blocked = re-run nfr_check. Passed = dev-loop starts.

If a skill fails mid-session, youk patches it immediately rather than deferring to the next session.

**Session end:** Type `/done` when you finish — or any natural closing phrase: "done", "ship it", "commit", "ok thanks", "that's all", "looks good", "we're done", "wrap it up", "let's call it", "perfect", "good enough". This runs code-review + verify + learn, writes the resume point for next session, saves contracts, and sets `CloseCluster: yes` for org_score.

If you close the tab without `/done`: the next session opens with `⚠ [BLOCKED] Last session closed without /done — Run /learn NOW` as the first item in the session plan, not a nudge. `session_start` returns `force_learn: true` and writes `state/pending-action.json` durably — the block persists across tab-closes until `/learn` fires. When `route_to_skill("learn")` runs, the pending-action file is cleared and the session proceeds normally. The only thing permanently lost on tab-close is `CloseCluster: yes` for org_score — everything else is recovered.

**Skill self-improvement (automatic):** After each `/done`, `session_end` silently runs the signal detector — a deterministic scanner that reads `[EXAMINATION SURFACE]` blocks from skill output and compares what each skill examined against what was mandatory for the task type.

- `state/skill-signals.jsonl` accumulates one entry per skill per session.
- After 3 sessions with the same skill-dimension gap: a proposal is ready to generate.
- To act on it: run `generate_skill_improvement_proposal('skill-name')` from inside a Claude Code session — it produces a 5-part evaluable proposal queued in `PENDING.md`.
- Proposals require your approval before `apply_proposal` can modify anything.
- After a proposal is applied, the falsifier monitor watches it for 3 sessions and surfaces an alert if the signal didn't improve.

No activation needed. It runs automatically starting from the next session end.

**Context management:** youk manages context automatically via three hooks installed at setup:
- `PreCompact` — fires before Claude auto-compacts, injects a structured preservation brief so contracts and active task survive the summarizer verbatim.
- `UserPromptSubmit` — injects an intent-gated brief (~100-150 tokens) before each turn. When context pressure exceeds 40% of the window, it signals Claude to run `/compact` proactively — before auto-compaction fires at 70%.
- `PostToolUse` — captures active task state (file being edited, last error, current intent) after every tool call so post-compact resume is accurate.

No manual compaction needed. Context stays lean; auto-compaction rarely fires.

**Checking system health:** Type `/health` at any point. It returns `org_score` (0–10) and `loop_verdict` (IMPROVING / STALLED / etc.). The primary factor in score is capability skill invocation — did `/build`, `/review`, or `/done` fire this session? Close rate matters but doesn't dominate.

---

## Next steps

- [Guard rails guide](guardrails.md) — how hard and soft rules work
- [Building a variant](variants.md) — how to add youk-pm or youk-research
- [PHILOSOPHY.md](../PHILOSOPHY.md) — the design principles behind youk

## Recovering an interrupted session

`route_task` writes the current task into `state/active_task.json`, and a post-tool hook
keeps it current as work proceeds. If the terminal closes mid-task, the next
`session_start` reads `active_task` back and resumes from it rather than starting cold.

## Optional inference provider

Intent optimization remains usable without an LLM through its deterministic heuristic
path. Configure a provider with the host-side CLI:

```bash
python3 scripts/configure_inference.py --provider anthropic --key-from-env ANTHROPIC_API_KEY
python3 scripts/configure_inference.py --provider openai-compatible \
  --base-url http://host.docker.internal:11434/v1 --model llama3.1   # local servers need no key
python3 scripts/configure_inference.py --show     # status, never prints a key
python3 scripts/configure_inference.py --check    # exit 0 only if the provider is usable
```

The provider/model/base URL go to `state/inference-provider.json` (credential-free); keys go
to `state/inference-keys/<provider>.key` (mode 0600, gitignored, mounted into the containers).
`install.sh` seeds the Anthropic key from `ANTHROPIC_API_KEY` on first install only. Unsupported
providers report an explicit degraded result and never fall back silently. Execution traces contain hashes and policy outcomes, never prompts or
responses.

## Information governance

For projects that need lifecycle checks on non-code files, add a versioned
`docs/information-governance.yaml` registry. It explicitly marks source-of-truth and
derived files; links and imports remain discovery evidence and never imply authority.
youk compares authority content hashes to surface stale derived files and reports an
absent registry as unknown rather than healthy. Retrieval remains local BM25 with fixed
query, result, graph-expansion, and context budgets. See
[Information governance](information-governance.md) for the schema and operator view.

## Agent-host selection

`/youk/state/agent-host.json` may explicitly select a host using only `host_id` and
schema version. Without it, a host-specific entry point supplies runtime evidence.
Conflicting configuration blocks startup rather than selecting a host silently.

### Codex SessionStart hooks

Configure a Codex `mcp_tool` SessionStart hook to call `youk-core.session_start_hook`,
not `session_start`. The hook adapter runs the same session-start path but returns the
`hookSpecificOutput` envelope Codex requires to inject the generated context brief.

Add the hook once in either `~/.codex/hooks.json` or `~/.codex/config.toml`, after
configuring `youk-core` as a Codex MCP server. Review and trust it with `/hooks`;
Codex does not run an untrusted hook.

### Codex PreToolUse hook

Codex supports a real PreToolUse hook with the same deny contract Claude Code's
plugin hook uses (`hookSpecificOutput.permissionDecision: "deny"`), so the M+
write gate (`check_m_plus_write_gate`, same one that blocks Claude Code's
Edit/Write) can run unmodified for Codex -- it only needed Codex's canonical
file-edit tool name, `apply_patch`, added alongside `Edit`/`Write` in
`plugin/scripts/pre_tool_use.py`.

Register it once in `~/.codex/hooks.json`:

```json
{
  "hooks": {
    "PreToolUse": [
      {
        "matcher": "apply_patch",
        "hooks": [
          {
            "type": "command",
            "command": "python3 \"$HOME/.claude/youk/plugin/scripts/pre_tool_use.py\"",
            "timeout": 30
          }
        ]
      }
    ]
  }
}
```

Adjust the path if youk is installed somewhere other than the default
`~/.claude/youk`. Review and trust it with `/hooks`, same as the SessionStart
hook above.

### Codex UserPromptSubmit hook

Codex supports a real `UserPromptSubmit` hook (developers.openai.com/codex/hooks,
2026), firing before every submitted prompt with the identical stdin shape
(`session_id`, `transcript_path`, `cwd`, `hook_event_name`, and a `prompt` field
carrying the text) and the identical `{"hookSpecificOutput": {"hookEventName":
..., "additionalContext": ...}}` envelope Claude Code's own `UserPromptSubmit`
hook already uses. `plugin/scripts/user_prompt_submit.py` runs unmodified for
Codex -- no Codex-specific code path was needed, only fixing a pre-existing bug
where the script read a `user_prompt` stdin field that neither host actually
sends (both send `prompt`).

Register it once in `~/.codex/hooks.json`:

```json
{
  "hooks": {
    "UserPromptSubmit": [
      {
        "hooks": [
          {
            "type": "command",
            "command": "python3 \"$HOME/.claude/youk/plugin/scripts/user_prompt_submit.py\"",
            "timeout": 8
          }
        ]
      }
    ]
  }
}
```

Adjust the path if youk is installed somewhere other than the default
`~/.claude/youk`. Review and trust it with `/hooks`, same as the other Codex
hooks above.

### Codex usage capture hooks

The usage tap (`plugin/scripts/usage_tap.py`) records tool calls, test runs, commits and session end
into the event ledger that `make value-report` reads. Codex has `PostToolUse` and `SessionEnd` hooks,
so the same script runs there. Register it once in `~/.codex/hooks.json`:

```json
{
  "hooks": {
    "PostToolUse": [
      {
        "matcher": "Bash|apply_patch|mcp__youk-.*",
        "hooks": [
          {
            "type": "command",
            "command": "python3 -S \"$HOME/.claude/youk/plugin/scripts/usage_tap.py\"",
            "timeout": 5
          }
        ]
      }
    ],
    "SessionEnd": [
      {
        "hooks": [
          {
            "type": "command",
            "command": "python3 -S \"$HOME/.claude/youk/plugin/scripts/usage_tap.py\"",
            "timeout": 5
          }
        ]
      }
    ]
  }
}
```

What differs from Claude Code, and how the tap handles it:

- Codex documents no `duration` or `exit_code` in the `PostToolUse` payload. Tool events carry no latency,
  and a test run or commit with no exit code is recorded with status `unknown`, never `ok`, so it cannot
  count as a pass. The report shows how many runs had no exit code.
- Codex has no `Skill` tool and no separate failure event, so there are no skill events and failures are
  only seen when an exit code is present.
- Edits arrive as `apply_patch` and are recorded as tool events.
- Server-side events (tool latency, gates, route and checkpoint outcomes) and the resume state come from
  youk-core and are the same on every host.

Not exercised against a live Codex session; treat it as designed, not proven.

### Claude Code SessionStart hook

Session context for Claude Code is delivered by a real `SessionStart` hook
(`plugin/hooks/hooks.json`, `type: "command"`, running
`plugin/scripts/session_start.py`) -- not by relying on a CLAUDE.md
instruction alone. Claude Code's SessionStart event fires before MCP servers
are available, so the hook calls `start_session()` directly (the same
function `youk-core.session_start` wraps) and prints the resulting brief as
plain stdout, which Claude Code adds to context automatically. A manual
`youk-core.session_start` call (if a project's CLAUDE.md still has one) is
safe alongside it: `start_session()` recognizes a same-session duplicate call
within 90 seconds and skips re-running its mutating bookkeeping on the second
call.

This is why routing matters even for work you could do without it: the routing call is
what leaves the breadcrumb.
