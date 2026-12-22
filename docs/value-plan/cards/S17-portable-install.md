# S17 Portable install and lean pack

Size M. Depends: S19 (packaging); the no-Docker half follows the S15 ADR. Metric: time to first value.

**Goal.** A new user gets the lean arm in about 60 seconds with no Docker, unless S15 concluded otherwise.

**Why.** Superpowers installs from a marketplace in one command on 15+ agents. youk needs Docker plus `make install`.
Install friction is a market constraint, not a nice-to-have.

Brought forward on 2026-12-21: it no longer waits on G2, which S20 now judges, because S20 runs through
`claude plugin eval` and needs youk as a real plugin. Claude Code changes that make it possible: plugin hooks load in cloud
sessions, but a hook that reaches out of its plugin folder with `../` fails (2.1.335), so `servers/shared` must ship inside
the plugin; skills from MCP servers are generally available (2.1.353), so youk-code can serve skills with no symlinks into
`~/.claude/skills`, which also works on other MCP hosts.

**Load.** `plugin/` tree, `scripts/install.sh`, `docs/youk-lite.md`, `docs/getting-started.md`, `bench/arms/lean/`, the S15 ADR.

**Build.**
- Package the lean arm (hooks, minimal context, essential skills) as a plugin, with the hook libraries vendored inside it.
- Serve skills from the youk-code MCP server; keep the symlink path only for hosts without MCP skills.
- `claude plugin validate --strict` passes (S19 puts it in CI).
- Generate `youk-lite` from the lean arm so both stay in sync.
- Clean-machine install test (fresh container) with a stopwatch in CI.

**Tests.** Fresh-container install reaches a working session; uninstall is clean.

**Out of scope.** Team features.

**DoD.** Standard DoD. Install time recorded.

**Kill criterion.** If install exceeds 5 minutes on a clean machine, fix before any public claim.

**Handoff.** Install time and supported hosts.

**Status 2026-12-21: packaging done, lite generation open.**
- Done: the repository root is a plugin and its own marketplace; `/plugin install youk@youk` gives the hooks and the 52
  skills with no Docker. Hooks run as a plugin keep state in `CLAUDE_PLUGIN_DATA` (the cache is replaced on update) and
  read shipped files from the install. CI validates strict and runs `scripts/plugin_install_check.sh` (clean clone,
  install, one real hook firing). Install time from a clean clone: under 1 s locally; 300 s limit in CI.
- Changed from the build list: no hook vendoring was needed, because the plugin is the whole repo, so `servers/shared` is
  inside it. Skills ship as plugin skills, not MCP skills: those need protocol 2026-07-28 and an SDK youk does not pin,
  and are off in -p, the Agent SDK, Actions and cloud sessions. The `route_to_skill` tools stay for other hosts.
- Lean pack (later the same day): the plugin ships only the 20 skills that need no server (`scripts/lean_skills.py`;
  30 of the others call youk-core or youk-code tools and failed without them). Always-on cost about 919 tokens, was
  about 2,403. Its hooks inject `bench/arms/lean/no-server.md` at session start and nudge larger tasks to the direction
  gate, never to `route_task`, `/done` or `session_end`, which do not exist without the servers.
- youk-lite is not generated from the lean arm: one is a memory template, the other a rules list, and generating one
  from the other fits neither. Instead tests hold `no-server.md` to the lean rules and to the youk-lite direction gate,
  word for word.
- Windows: a `windows-latest` CI job runs the same install check through Git Bash. Its first run found every hook
  failing to import on Windows (`jsonl_lock` imported `fcntl`); fixed, and the job is green (install 2 s).
- Found, queued separately: the PreToolUse matcher does not include Read, so reading `.env` is blocked only from the
  shell, in both install modes.
