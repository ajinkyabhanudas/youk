"""Usage tap and the hook wiring around it.

These run the real scripts as subprocesses with fixture stdin, the way the host calls them,
and read back what landed in the ledger. The properties: the right events appear, no prompt
or command text ever does, and nothing can fail or print.
"""
from __future__ import annotations

import json
import os
import shutil
import subprocess
import sys
from pathlib import Path

import pytest

import events

REPO = Path(__file__).parent.parent
TAP = REPO / "plugin" / "scripts" / "usage_tap.py"
PROMPT_HOOK = REPO / "plugin" / "scripts" / "user_prompt_submit.py"
START_HOOK = REPO / "plugin" / "scripts" / "session_start.py"
HOOKS_JSON = REPO / "plugin" / "hooks" / "hooks.json"


def _run(script: Path, payload, root: Path, arm: str = "") -> subprocess.CompletedProcess:
    env = {**os.environ, "YOUK_ROOT": str(root), "YOUK_ARM": arm,
           "YOUK_CORE_URL": "http://127.0.0.1:1"}
    stdin = payload if isinstance(payload, str) else json.dumps(payload)
    # The tap runs under -S (no site-packages) in hooks.json to save ~6 ms; prove it works so.
    flags = ["-S"] if script == TAP else []
    return subprocess.run([sys.executable, *flags, str(script)], input=stdin, capture_output=True,
                          text=True, env=env, timeout=30)


def _ledger(root: Path, slug: str = "proj") -> list[dict]:
    return list(events.read_events(root, slug))


def _post(tool, tool_input=None, response=None, event="PostToolUse", **extra):
    payload = {"hook_event_name": event, "tool_name": tool, "tool_input": tool_input or {},
               "cwd": "/work/proj", "session_id": "sess-1", "tool_use_id": "toolu_1", **extra}
    if response is not None:
        payload["tool_response"] = response
    return payload


class TestToolEvents:
    def test_a_tool_call_becomes_a_tool_event_with_its_duration(self, tmp_path):
        r = _run(TAP, _post("Edit", duration=42), tmp_path)
        assert r.returncode == 0 and r.stdout == ""
        tool = [e for e in _ledger(tmp_path) if e["kind"] == "tool"]
        assert len(tool) == 1
        assert tool[0]["name"] == "Edit" and tool[0]["ms"] == 42 and tool[0]["status"] == "ok"
        assert tool[0]["src"] == "hook"

    def test_a_failure_event_is_recorded_as_fail(self, tmp_path):
        _run(TAP, _post("Bash", {"command": "ls"}, event="PostToolUseFailure",
                        error={"type": "x", "message": "Exit code 2\nboom"}), tmp_path)
        (tool,) = [e for e in _ledger(tmp_path) if e["kind"] == "tool"]
        assert tool["status"] == "fail"

    def test_mcp_tool_names_survive(self, tmp_path):
        _run(TAP, _post("mcp__youk-core__route_task"), tmp_path)
        assert [e["name"] for e in _ledger(tmp_path) if e["kind"] == "tool"] == [
            "mcp__youk-core__route_task"
        ]

    def test_arm_comes_from_the_environment(self, tmp_path):
        _run(TAP, _post("Edit"), tmp_path, arm="lean")
        assert {e.get("arm") for e in _ledger(tmp_path)} == {"lean"}


class TestSkillEvents:
    def test_skill_name_is_recorded_under_either_field_name(self, tmp_path):
        _run(TAP, _post("Skill", {"skill": "code-review"}), tmp_path)
        _run(TAP, _post("Skill", {"skill_name": "/adr"}, tool_use_id="toolu_2"), tmp_path)
        names = sorted(e["name"] for e in _ledger(tmp_path) if e["kind"] == "skill")
        assert names == ["adr", "code-review"]


class TestTestAndCommitEvents:
    def test_pytest_exit_code_is_captured(self, tmp_path):
        _run(TAP, _post("Bash", {"command": "uv run pytest tests/ -q"},
                        {"stdout": "...", "exit_code": 1}), tmp_path)
        (test,) = [e for e in _ledger(tmp_path) if e["kind"] == "test"]
        assert test["name"] == "pytest" and test["status"] == "fail" and test["n"] == 1

    def test_chained_runners_each_get_an_event(self, tmp_path):
        _run(TAP, _post("Bash", {"command": "ruff check . && python -m pytest"},
                        {"exit_code": 0}), tmp_path)
        names = sorted(e["name"] for e in _ledger(tmp_path) if e["kind"] == "test")
        assert names == ["pytest", "ruff"]

    def test_a_failed_bash_delivered_as_failure_event_still_reads_the_exit_code(self, tmp_path):
        _run(TAP, _post("Bash", {"command": "cargo test"}, event="PostToolUseFailure",
                        error={"message": "Exit code 101"}), tmp_path)
        (test,) = [e for e in _ledger(tmp_path) if e["kind"] == "test"]
        assert test["name"] == "cargo-test" and test["n"] == 101 and test["status"] == "fail"

    def test_git_commit_is_a_commit_event_but_dry_run_is_not(self, tmp_path):
        _run(TAP, _post("Bash", {"command": "git add -A && git commit -m 'x'"},
                        {"exit_code": 0}), tmp_path)
        _run(TAP, _post("Bash", {"command": "git commit --dry-run"}, {"exit_code": 0},
                        tool_use_id="toolu_2"), tmp_path)
        assert len([e for e in _ledger(tmp_path) if e["kind"] == "commit"]) == 1

    def test_unrelated_commands_produce_only_the_tool_event(self, tmp_path):
        _run(TAP, _post("Bash", {"command": "ls -la"}, {"exit_code": 0}), tmp_path)
        assert {e["kind"] for e in _ledger(tmp_path)} <= {"tool", "hook"}


class TestPrivacy:
    def test_command_text_and_paths_never_reach_the_ledger(self, tmp_path):
        secret = "pytest tests/test_acme_billing_migration.py --token=sk-secret-123"
        _run(TAP, _post("Bash", {"command": secret}, {"exit_code": 0}), tmp_path)
        _run(TAP, _post("Edit", {"file_path": "/Users/me/clients/acme/plan.md"}), tmp_path,)
        raw = "".join(p.read_text() for p in (tmp_path / "state" / "events").rglob("*.jsonl"))
        for leaked in ("sk-secret", "acme", "billing", "/Users/me", "plan.md", "sess-1"):
            assert leaked not in raw


class TestNeverFailsNeverPrints:
    def test_garbage_stdin(self, tmp_path):
        for junk in ("", "not json", "[]", "null", "{"):
            r = _run(TAP, junk, tmp_path)
            assert r.returncode == 0 and r.stdout == "" and r.stderr == ""

    def test_unknown_event_is_ignored(self, tmp_path):
        r = _run(TAP, {"hook_event_name": "Stop", "cwd": "/w/proj"}, tmp_path)
        assert r.returncode == 0 and _ledger(tmp_path) == []

    def test_missing_root_is_a_silent_noop(self, tmp_path):
        env = {**os.environ, "YOUK_ROOT": str(tmp_path / "nope"), "HOME": str(tmp_path / "h")}
        r = subprocess.run([sys.executable, str(TAP)], input=json.dumps(_post("Edit")),
                           capture_output=True, text=True, env=env)
        assert r.returncode == 0 and r.stdout == ""

    def test_an_install_outside_the_claude_dir_records_into_itself(self, tmp_path):
        # Hooks are registered by the absolute path of their install. Before 2026-12-21 they only
        # looked in YOUK_ROOT and ~/.claude/youk, so an install anywhere else recorded nothing.
        install = tmp_path / "elsewhere" / "youk"
        shutil.copytree(REPO / "plugin" / "scripts", install / "plugin" / "scripts")
        shutil.copytree(REPO / "servers" / "shared", install / "servers" / "shared")
        env = {k: v for k, v in os.environ.items() if k != "YOUK_ROOT"}
        env.update(HOME=str(tmp_path / "h"), YOUK_ARM="", YOUK_CORE_URL="http://127.0.0.1:1")
        for _ in range(3):
            subprocess.run([sys.executable, "-S", str(install / "plugin" / "scripts" / "usage_tap.py")],
                           input=json.dumps(_post("Edit")), capture_output=True, text=True, env=env, timeout=30)
        assert [e["name"] for e in _ledger(install)] == ["Edit"] * 3
        assert not (tmp_path / "h" / ".claude").exists()

    def test_a_set_but_missing_youk_root_never_falls_back_to_another_install(self, tmp_path):
        install = tmp_path / "youk"
        shutil.copytree(REPO / "plugin" / "scripts", install / "plugin" / "scripts")
        shutil.copytree(REPO / "servers" / "shared", install / "servers" / "shared")
        env = {**os.environ, "YOUK_ROOT": str(tmp_path / "nope"), "HOME": str(tmp_path / "h")}
        subprocess.run([sys.executable, "-S", str(install / "plugin" / "scripts" / "usage_tap.py")],
                       input=json.dumps(_post("Edit")), capture_output=True, text=True, env=env, timeout=30)
        assert _ledger(install) == []

    def test_the_shared_hook_root_resolver_finds_its_own_install(self, tmp_path):
        install = tmp_path / "elsewhere" / "youk"
        shutil.copytree(REPO / "plugin" / "scripts", install / "plugin" / "scripts")
        shutil.copytree(REPO / "servers" / "shared", install / "servers" / "shared")
        code = "import youk_hook_utils as u; print(u.youk_root())"
        env = {k: v for k, v in os.environ.items() if k != "YOUK_ROOT"}
        env["HOME"] = str(tmp_path / "h")
        out = subprocess.run([sys.executable, "-c", code], cwd=install / "plugin" / "scripts",
                             capture_output=True, text=True, env=env, timeout=30)
        assert out.stdout.strip() == str(install.resolve()), out.stderr
        env["YOUK_ROOT"] = str(tmp_path / "nope")
        out = subprocess.run([sys.executable, "-c", code], cwd=install / "plugin" / "scripts",
                             capture_output=True, text=True, env=env, timeout=30)
        assert out.stdout.strip() == "None", out.stderr


class TestPluginInstallKeepsStateInPluginData:
    """A marketplace install runs from a cache folder replaced on every update; Claude Code sets
    CLAUDE_PLUGIN_DATA for plugin hooks so their state can outlive it."""

    @staticmethod
    def _install(tmp_path) -> Path:
        install = tmp_path / "cache" / "youk" / "youk" / "0.1.1"
        shutil.copytree(REPO / "plugin" / "scripts", install / "plugin" / "scripts")
        shutil.copytree(REPO / "servers" / "shared", install / "servers" / "shared")
        (install / "config").mkdir()
        shutil.copy(REPO / "config" / "routes.yaml", install / "config" / "routes.yaml")
        (install / "knowledge").mkdir()
        (install / "knowledge" / "default-contracts.md").write_text("- shipped default rule\n")
        return install

    def test_the_usage_tap_records_into_the_plugin_data_dir(self, tmp_path):
        install, data = self._install(tmp_path), tmp_path / "data" / "youk-youk"
        env = {k: v for k, v in os.environ.items() if k != "YOUK_ROOT"}
        env.update(HOME=str(tmp_path / "h"), YOUK_ARM="", CLAUDE_PLUGIN_DATA=str(data))
        tap = [sys.executable, "-S", str(install / "plugin" / "scripts" / "usage_tap.py")]
        subprocess.run(tap, input=json.dumps(_post("Edit")), capture_output=True, text=True,
                       env=env, timeout=30)
        assert [e["name"] for e in _ledger(data)] == ["Edit"]
        assert _ledger(install) == []
        explicit = tmp_path / "explicit"
        explicit.mkdir()
        env["YOUK_ROOT"] = str(explicit)  # an explicit root still wins
        subprocess.run(tap, input=json.dumps(_post("Read")), capture_output=True, text=True,
                       env=env, timeout=30)
        assert [e["name"] for e in _ledger(explicit)] == ["Read"]
        assert [e["name"] for e in _ledger(data)] == ["Edit"]

    def test_hooks_keep_state_in_plugin_data_and_read_shipped_files_from_the_install(self, tmp_path):
        install, data = self._install(tmp_path), tmp_path / "data" / "youk-youk"
        code = ("import json, youk_hook_utils as u; r = u.youk_root(); "
                "print(json.dumps([str(r), u.load_global_contracts(r), "
                "'implement' in u.load_routes_yaml_signals(r)]))")
        env = {k: v for k, v in os.environ.items() if k != "YOUK_ROOT"}
        env.update(HOME=str(tmp_path / "h"), CLAUDE_PLUGIN_DATA=str(data))
        out = subprocess.run([sys.executable, "-c", code], cwd=install / "plugin" / "scripts",
                             capture_output=True, text=True, env=env, timeout=30)
        root, contracts, routes = json.loads(out.stdout)
        assert root == str(data) and data.is_dir(), out.stderr
        assert contracts == ["- shipped default rule"]
        assert routes is True
    def test_session_end_records_the_reason_and_its_own_latency(self, tmp_path):
        _run(TAP, {"hook_event_name": "SessionEnd", "exit_reason": "clear",
                   "cwd": "/w/proj", "session_id": "s"}, tmp_path)
        got = _ledger(tmp_path)
        assert [e["name"] for e in got if e["kind"] == "session"] == ["end.clear"]
        assert [e for e in got if e["kind"] == "hook" and e["name"] == "session_end"]

    def test_hook_latency_is_sampled_not_recorded_on_every_call(self, tmp_path):
        for i in range(40):
            _run(TAP, _post("Edit", tool_use_id=f"toolu_{i}", duration=1), tmp_path)
        got = _ledger(tmp_path)
        tools = [e for e in got if e["kind"] == "tool"]
        hooks = [e for e in got if e["kind"] == "hook"]
        assert len(tools) == 40
        assert 0 < len(hooks) < 20
        assert all(h["n"] == 10 for h in hooks)  # the sampling weight, for the report


class TestCorrectionAndStartEvents:
    def test_pushback_and_rule_phrases_are_counted_without_the_text(self, tmp_path):
        prompt = "you missed the edge case, and from now on always run the linter first"
        r = _run(PROMPT_HOOK, {"prompt": prompt, "cwd": "/w/proj", "session_id": "s"}, tmp_path)
        assert r.returncode == 0
        names = sorted(e["name"] for e in _ledger(tmp_path) if e["kind"] == "correction")
        assert names == ["pushback", "rule_phrase"]
        raw = "".join(p.read_text() for p in (tmp_path / "state" / "events").rglob("*.jsonl"))
        assert "linter" not in raw and "edge case" not in raw

    def test_a_neutral_prompt_records_nothing(self, tmp_path):
        _run(PROMPT_HOOK, {"prompt": "please add a docstring to the parser module",
                           "cwd": "/w/proj", "session_id": "s"}, tmp_path)
        assert [e for e in _ledger(tmp_path) if e["kind"] == "correction"] == []

    def test_session_start_hook_records_the_source(self, tmp_path):
        _run(START_HOOK, {"cwd": "/w/proj", "session_id": "s", "source": "resume"}, tmp_path)
        assert [e["name"] for e in _ledger(tmp_path) if e["kind"] == "session"] == ["start.resume"]


class TestHooksJson:
    def test_tap_is_registered_for_every_event_it_handles(self):
        hooks = json.loads(HOOKS_JSON.read_text())["hooks"]
        for event in ("PostToolUse", "PostToolUseFailure", "SessionEnd"):
            commands = [h["command"] for group in hooks[event] for h in group["hooks"]]
            assert any("usage_tap.py" in c for c in commands), event

    def test_the_tap_runs_without_site_packages(self):
        hooks = json.loads(HOOKS_JSON.read_text())["hooks"]
        command = hooks["PostToolUse"][-1]["hooks"][0]["command"]
        assert " -S " in command, "usage_tap is stdlib-only and should skip site import"

    def test_every_registered_script_exists(self):
        hooks = json.loads(HOOKS_JSON.read_text())["hooks"]
        for groups in hooks.values():
            for group in groups:
                for hook in group["hooks"]:
                    script = hook["command"].split("scripts/")[1].rstrip('"')
                    assert (REPO / "plugin" / "scripts" / script).exists(), script


class TestClaudeCodePayloads:
    """Claude Code sends no exit code: PostToolUse means success, and the time is duration_ms."""

    @staticmethod
    def _bash(tmp_path, command, **response):
        body = {"stdout": "ok", "stderr": "", "interrupted": False, "isImage": False, **response}
        payload = {**_post("Bash", {"command": command}, body), "duration_ms": 412}
        payload.pop("duration", None)
        _run(TAP, payload, tmp_path)
        return _ledger(tmp_path)

    def test_success_is_a_pass_a_commit_counts_and_latency_is_read(self, tmp_path):
        got = self._bash(tmp_path, "ruff check . 2>&1 && pytest -q && git commit -m 'a; b | c'")
        assert {e["kind"]: e["status"] for e in got if e["kind"] in ("test", "commit")} == {
            "test": "ok", "commit": "ok"}
        assert next(e for e in got if e["kind"] == "tool")["ms"] == 412

    @pytest.mark.parametrize("command", ["pytest | tail -3", "pytest; echo done", "pytest || true",
                                         "pytest &", "pytest\necho done"])
    def test_a_masked_exit_code_is_unknown(self, tmp_path, command):
        assert [e["status"] for e in self._bash(tmp_path, command) if e["kind"] == "test"] == ["unknown"]

    def test_an_interrupted_or_background_run_is_unknown(self, tmp_path):
        self._bash(tmp_path, "pytest", interrupted=True)
        got = self._bash(tmp_path, "pytest -q", backgroundTaskId="b1")
        assert {e["status"] for e in got if e["kind"] == "test"} == {"unknown"}


class TestCodexPayloads:
    """Codex sends PostToolUse with tool_response but documents no duration or exit code. It names
    shell commands Bash, edits apply_patch, and has no Skill tool."""

    def test_a_test_run_with_no_exit_code_is_unknown_not_a_pass(self, tmp_path):
        _run(TAP, {"hook_event_name": "PostToolUse", "tool_name": "Bash", "cwd": "/w/proj",
                   "session_id": "s", "tool_use_id": "t1",
                   "tool_input": {"command": "pytest -q"}, "tool_response": "3 failed, 10 passed"},
             tmp_path)
        (test,) = [e for e in _ledger(tmp_path) if e["kind"] == "test"]
        assert test["status"] == "unknown" and "n" not in test

    def test_a_commit_with_no_exit_code_is_not_counted_as_one(self, tmp_path):
        _run(TAP, {"hook_event_name": "PostToolUse", "tool_name": "Bash", "cwd": "/w/proj",
                   "session_id": "s", "tool_use_id": "t1",
                   "tool_input": {"command": "git commit -m x"}, "tool_response": {"stdout": "[main abc] x"}},
             tmp_path)
        (commit,) = [e for e in _ledger(tmp_path) if e["kind"] == "commit"]
        assert commit["status"] == "unknown"

    def test_apply_patch_is_recorded_without_latency(self, tmp_path):
        _run(TAP, {"hook_event_name": "PostToolUse", "tool_name": "apply_patch", "cwd": "/w/proj",
                   "session_id": "s", "tool_use_id": "t1", "tool_input": {"patch": "*** Begin Patch"}},
             tmp_path)
        (tool,) = [e for e in _ledger(tmp_path) if e["kind"] == "tool"]
        assert tool["name"] == "apply_patch" and "ms" not in tool

    def test_mcp_tool_names_use_the_same_pattern(self, tmp_path):
        _run(TAP, _post("mcp__youk-core__session_start"), tmp_path)
        assert [e["name"] for e in _ledger(tmp_path) if e["kind"] == "tool"] == [
            "mcp__youk-core__session_start"]

    def test_session_end_works_without_a_reason(self, tmp_path):
        _run(TAP, {"hook_event_name": "SessionEnd", "cwd": "/w/proj", "session_id": "s"}, tmp_path)
        assert [e["name"] for e in _ledger(tmp_path) if e["kind"] == "session"] == ["end.other"]

    def test_a_real_exit_code_still_gives_ok_and_fail(self, tmp_path):
        _run(TAP, _post("Bash", {"command": "pytest"}, {"exit_code": 0}), tmp_path)
        _run(TAP, _post("Bash", {"command": "ruff check"}, {"exit_code": 1}, tool_use_id="t2"), tmp_path)
        got = {e["name"]: e["status"] for e in _ledger(tmp_path) if e["kind"] == "test"}
        assert got == {"pytest": "ok", "ruff": "fail"}
