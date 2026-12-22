#!/usr/bin/env python3
"""Which skills work without youk's MCP servers, and so belong in the no-Docker plugin.

A skill needs the servers when its SKILL.md names a youk server or one of the routing tools, or
calls any youk-core/youk-code tool (`tool_name(`). A bare mention ("does not run nfr_check") does
not count. The plugin's marketplace entry lists exactly these skills; tests/test_plugin_manifest.py
fails when the list and this rule disagree.

    python3 scripts/lean_skills.py           # print the server-free skills
    python3 scripts/lean_skills.py --write   # rewrite the list in .claude-plugin/marketplace.json
"""
from __future__ import annotations

import json
import re
import sys
from pathlib import Path

REPO = Path(__file__).resolve().parent.parent
MARKETPLACE = REPO / ".claude-plugin" / "marketplace.json"
_NAMED = re.compile(r"youk-core|youk-code|mcp__youk|route_task|route_to_skill|session_end")
_TOOL_DEF = re.compile(r"@mcp\.tool[^\n]*\n(?:\s*@[^\n]*\n)*\s*(?:async\s+)?def\s+([a-z_]+)")


def server_tools(repo: Path = REPO) -> set[str]:
    names: set[str] = set()
    for src in (repo / "servers").glob("*/src/*.py"):
        names.update(_TOOL_DEF.findall(src.read_text()))
    return names


def needs_servers(text: str, tools: set[str]) -> bool:
    if _NAMED.search(text):
        return True
    return any(re.search(rf"\b{re.escape(t)}\(", text) for t in tools)


def server_free_skills(repo: Path = REPO) -> list[str]:
    tools = server_tools(repo)
    if not tools:
        raise RuntimeError("found no MCP tool definitions under servers/*/src; the rule would pass every skill")
    return sorted(p.parent.name for p in (repo / "skills").glob("*/SKILL.md")
                  if not needs_servers(p.read_text(), tools))


def main() -> int:
    skills = server_free_skills()
    if "--write" in sys.argv[1:]:
        data = json.loads(MARKETPLACE.read_text())
        data["plugins"][0]["skills"] = [f"./skills/{s}" for s in skills]
        MARKETPLACE.write_text(json.dumps(data, indent=2) + "\n")
    print("\n".join(skills))
    return 0


if __name__ == "__main__":
    sys.exit(main())
