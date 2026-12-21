#!/usr/bin/env bash
# Install youk as a Claude Code plugin from a clean clone of the committed tree, into a throwaway
# config dir, and prove it works: the install time, the component counts, and one real hook
# firing that must write its event into the plugin data dir (not the plugin cache, which Claude
# Code replaces on every update). Needs the claude CLI; no sign-in.
#
#   bash scripts/plugin_install_check.sh            # checks the current HEAD
#   PLUGIN_INSTALL_MAX_SECONDS=300 bash scripts/plugin_install_check.sh
set -euo pipefail

REPO="$(cd "$(dirname "$0")/.." && pwd)"
MAX_SECONDS="${PLUGIN_INSTALL_MAX_SECONDS:-300}"
WORK="$(mktemp -d)"
trap 'rm -rf "$WORK"' EXIT
# Git Bash on Windows: hand native programs (node, python) C:/... paths, not /tmp/...
if command -v cygpath >/dev/null; then WORK="$(cygpath -m "$WORK")"; REPO="$(cygpath -m "$REPO")"; fi

command -v claude >/dev/null || { echo "FAIL: claude CLI not on PATH" >&2; exit 1; }
# For this script's own JSON parsing only. The hooks run as hooks.json says (python3), so a host
# without python3 fails at the hook step below, which is the failure that matters.
PY="$(command -v python3 || command -v python)" || { echo "FAIL: no python on PATH" >&2; exit 1; }

git clone -q "$REPO" "$WORK/clone"
export CLAUDE_CONFIG_DIR="$WORK/cfg"

start=$(date +%s)
claude plugin marketplace add "$WORK/clone"
claude plugin install youk@youk
elapsed=$(( $(date +%s) - start ))
echo "install time: ${elapsed}s (limit ${MAX_SECONDS}s)"
[ "$elapsed" -le "$MAX_SECONDS" ] || { echo "FAIL: install took ${elapsed}s" >&2; exit 1; }

details="$(claude plugin details youk@youk)"
expect_skills=$("$PY" -c 'import json,sys; print(len(json.load(open(sys.argv[1]))["plugins"][0]["skills"]))' "$REPO/.claude-plugin/marketplace.json")
grep -q "Skills ($expect_skills)" <<<"$details" || { echo "FAIL: expected $expect_skills skills" >&2; echo "$details" >&2; exit 1; }
grep -q "Hooks (7)" <<<"$details" || { echo "FAIL: expected 7 hook events" >&2; echo "$details" >&2; exit 1; }

cache="$(find "$CLAUDE_CONFIG_DIR/plugins/cache/youk/youk" -mindepth 1 -maxdepth 1 -type d | head -1)"
data="$CLAUDE_CONFIG_DIR/plugins/data/youk-youk"
[ -n "$cache" ] || { echo "FAIL: no plugin cache folder" >&2; exit 1; }

# Fire the PostToolUse usage tap exactly as hooks/hooks.json registers it.
cmd="$("$PY" -c 'import json,sys; h=json.load(open(sys.argv[1]))["hooks"]["PostToolUse"]
print(next(x["command"] for g in h for x in g["hooks"] if "usage_tap" in x["command"]))' "$cache/hooks/hooks.json")"
cmd="${cmd//\$\{CLAUDE_PLUGIN_ROOT\}/$cache}"
payload='{"hook_event_name":"PostToolUse","tool_name":"Edit","tool_input":{},"tool_response":{},"cwd":"/w/proj","session_id":"s","tool_use_id":"t1","duration_ms":3}'
env -u YOUK_ROOT CLAUDE_PLUGIN_ROOT="$cache" CLAUDE_PLUGIN_DATA="$data" HOME="$WORK/home" \
  bash -c "$cmd" <<<"$payload"

ls "$data"/state/events/proj/*.jsonl >/dev/null 2>&1 \
  || { echo "FAIL: the hook wrote no event into the plugin data dir" >&2; exit 1; }
if find "$cache/state/events" -name '*.jsonl' 2>/dev/null | grep -q .; then
  echo "FAIL: the hook wrote state into the plugin cache, which updates replace" >&2; exit 1
fi
# SessionStart must inject the no-server context: there is no youk server in this install.
start_cmd="$("$PY" -c 'import json,sys; h=json.load(open(sys.argv[1]))["hooks"]["SessionStart"]
print(h[0]["hooks"][0]["command"])' "$cache/hooks/hooks.json")"
start_cmd="${start_cmd//\$\{CLAUDE_PLUGIN_ROOT\}/$cache}"
injected="$(env -u YOUK_ROOT -u YOUK_ARM CLAUDE_PLUGIN_ROOT="$cache" CLAUDE_PLUGIN_DATA="$data" HOME="$WORK/home" \
  bash -c "$start_cmd" <<<'{"hook_event_name":"SessionStart","source":"startup","cwd":"/w/proj","session_id":"s"}')"
[ "$(tr -d '\r' <<<"$injected")" = "$(tr -d '\r' <"$cache/bench/arms/lean/no-server.md")" ] \
  || { echo "FAIL: SessionStart did not inject the no-server context; got: ${injected:0:200}" >&2; exit 1; }

echo "OK: youk installs as a plugin (${expect_skills} skills, 7 hook events) and keeps state in the data dir"
