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
