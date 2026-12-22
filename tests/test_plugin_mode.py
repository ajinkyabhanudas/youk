"""The no-Docker plugin has no youk-core or youk-code server. Its hooks must give the model the
lean rules and never send it to a server tool that is not there."""
from __future__ import annotations

import json
import os
import re
import subprocess
import sys
from pathlib import Path

REPO = Path(__file__).resolve().parent.parent
SCRIPTS = REPO / "plugin" / "scripts"
LEAN = REPO / "bench" / "arms" / "lean"
NO_SERVER = (LEAN / "no-server.md").read_text()
SERVER_TOOL = re.compile(r"route_task|route_to_skill|session_end|youk-core\.|youk-code\.|/done\b|/build\b")


def _hook(script: str, payload: dict, tmp_path: Path, plugin: bool = True, **env) -> str:
    full = {k: v for k, v in os.environ.items()
            if k not in ("YOUK_ROOT", "CLAUDE_PLUGIN_DATA", "YOUK_ARM")}
    full.update(HOME=str(tmp_path / "h"), YOUK_CORE_URL="http://127.0.0.1:1", **env)
    if plugin:
        full["CLAUDE_PLUGIN_DATA"] = str(tmp_path / "data")
    else:
        (tmp_path / "root").mkdir(exist_ok=True)
        full["YOUK_ROOT"] = str(tmp_path / "root")
    r = subprocess.run([sys.executable, str(SCRIPTS / script)], input=json.dumps(payload),
                       capture_output=True, text=True, env=full, timeout=60)
    assert r.returncode == 0, r.stderr
    return r.stdout


def _prompt(text: str) -> dict:
    return {"hook_event_name": "UserPromptSubmit", "prompt": text, "cwd": "/w/proj", "session_id": "s"}


class TestTheNoServerContextStaysInSync:
    def test_it_keeps_every_lean_rule_that_needs_no_server_word_for_word(self):
        rules = [ln for ln in (LEAN / "context.md").read_text().splitlines()
                 if ln.strip() and not SERVER_TOOL.search(ln)]
        assert len(rules) >= 5
        missing = [ln for ln in rules if ln not in NO_SERVER.splitlines()]
        assert not missing, f"lean rules missing from no-server.md: {missing}"

    def test_its_direction_gate_is_the_youk_lite_gate_word_for_word(self):
        lite = (REPO / "docs" / "youk-lite.md").read_text()
        gate = [ln for ln in NO_SERVER.splitlines() if re.match(r"[123]\. |If step 2 or 3", ln)]
        assert len(gate) == 4
        for ln in gate:
            assert ln in lite.splitlines(), ln

    def test_it_names_no_server_tool_to_call(self):
        assert not SERVER_TOOL.search(NO_SERVER)


class TestSessionStart:
    START = {"hook_event_name": "SessionStart", "source": "startup", "cwd": "/w/proj", "session_id": "s"}

    def test_the_plugin_injects_the_no_server_context(self, tmp_path):
        assert _hook("session_start.py", self.START, tmp_path).strip() == NO_SERVER.strip()

    def test_the_bare_arm_still_injects_nothing(self, tmp_path):
        assert _hook("session_start.py", self.START, tmp_path, YOUK_ARM="bare") == ""

    def test_without_the_plugin_an_unreachable_server_still_injects_nothing(self, tmp_path):
        assert _hook("session_start.py", self.START, tmp_path, plugin=False) == ""


class TestPromptNudges:
    BIG = "can you implement a new endpoint for exporting the reports as csv"

    def _context(self, out: str) -> str:
        return json.loads(out).get("hookSpecificOutput", {}).get("additionalContext", "")

    def test_a_larger_task_gets_the_direction_gate_not_route_task(self, tmp_path):
        ctx = self._context(_hook("user_prompt_submit.py", _prompt(self.BIG), tmp_path))
        assert "direction gate" in ctx
        assert not SERVER_TOOL.search(ctx), ctx

    def test_session_end_sends_no_directive_to_missing_tools(self, tmp_path):
        out = _hook("user_prompt_submit.py", _prompt("ok thanks, that's all for now"), tmp_path)
        assert not SERVER_TOOL.search(self._context(out))

    def test_the_full_install_still_asks_for_route_task(self, tmp_path):
        ctx = self._context(_hook("user_prompt_submit.py", _prompt(self.BIG), tmp_path, plugin=False))
        assert "route_task" in ctx
