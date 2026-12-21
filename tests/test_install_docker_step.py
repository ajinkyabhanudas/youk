"""
The installer's Docker image step, run for real under `set -euo pipefail`.

Before the fix, the build output was filtered with a bare `grep -E` in a pipeline. When
`make build` printed none of the filter's words, grep exited 1, pipefail failed the
pipeline, and set -e ended the installer right after "Building youk-core and youk-code"
with no message. The explicit "Docker build failed" check after it never ran.

These tests run scripts/install.sh itself, against a throwaway HOME, with stub `docker`
and `claude` binaries first on PATH and a minimal git checkout as YOUK_HOME. The real
Makefile's `build` target runs and calls the stub. Everything after the Docker step
(launchd, MCP registration) is out of scope: on Linux the installer stops at step 5 for
want of ~/Library/LaunchAgents, so the assertions are on what it printed, not its exit code.
"""
from __future__ import annotations

import os
import shutil
import subprocess
from pathlib import Path

import pytest


REPO = Path(__file__).resolve().parent.parent
INSTALL_SH = REPO / "scripts" / "install.sh"

pytestmark = pytest.mark.skipif(
    shutil.which("make") is None or shutil.which("git") is None,
    reason="needs make and git",
)

# `docker build` behaviour is chosen per test via STUB_BUILD_EXIT. Every other
# subcommand succeeds silently, so `docker info` passes the preflight.
DOCKER_STUB = """#!/bin/sh
if [ "$1" = "build" ]; then
  exit "${STUB_BUILD_EXIT:-0}"
fi
exit 0
"""

CLAUDE_STUB = """#!/bin/sh
[ "$1" = "--version" ] && echo "0.0.0 (stub)"
exit 0
"""


def _write_exe(path: Path, body: str) -> None:
    path.write_text(body)
    path.chmod(0o755)


@pytest.fixture
def sandbox(tmp_path):
    home = tmp_path / "home"
    youk = home / ".claude" / "youk"
    youk.mkdir(parents=True)
    # Just what the steps before Docker read, plus the Makefile the build step runs.
    shutil.copytree(REPO / "scripts" / "lib", youk / "scripts" / "lib")
    shutil.copy(REPO / "Makefile", youk / "Makefile")
    (youk / "skills").mkdir()
    for args in (["init", "-q", "-b", "main"],
                 ["-c", "user.email=t@t", "-c", "user.name=t", "commit", "-q",
                  "--allow-empty", "-m", "init"]):
        subprocess.run(["git", *args], cwd=youk, check=True, capture_output=True)

    bin_dir = tmp_path / "bin"
    bin_dir.mkdir()
    _write_exe(bin_dir / "docker", DOCKER_STUB)
    _write_exe(bin_dir / "claude", CLAUDE_STUB)

    env = {
        "HOME": str(home),
        "PATH": f"{bin_dir}{os.pathsep}{os.environ['PATH']}",
        "YOUK_HOME": str(youk),
        "YOUK_HOST": "claude-code",
        "TERM": "dumb",
    }
    return env


def _run(env, **extra):
    return subprocess.run(
        ["bash", str(INSTALL_SH)],
        env={**env, **extra},
        capture_output=True,
        text=True,
        timeout=120,
    )


def test_silent_successful_build_does_not_end_the_installer(sandbox):
    r = _run(sandbox, STUB_BUILD_EXIT="0")
    out = r.stdout + r.stderr
    assert "Building youk-core and youk-code" in out, out
    assert "Images built" in out, out
    assert "Persistent youk-core and youk-code servers" in out, out
    assert "Docker build failed" not in out


def test_failed_build_reports_and_exits(sandbox):
    r = _run(sandbox, STUB_BUILD_EXIT="1")
    out = r.stdout + r.stderr
    assert r.returncode == 1, out
    assert "Docker build failed" in out, out
    assert "Images built" not in out
    assert "Persistent youk-core and youk-code servers" not in out


class TestPipefailFiltersInTheScript:
    """Sentinels for the pattern itself, so it does not come back elsewhere."""

    def test_build_filter_tolerates_no_match(self):
        text = INSTALL_SH.read_text()
        assert '|| [ $? -eq 1 ]; }' in text
        assert "| grep -E \"(Step|Successfully|error|DONE|naming)\" | sed" not in text

    def test_crontab_filters_tolerate_no_match(self):
        """`crontab -l` fails with no crontab, and grep -v can filter everything out.
        Either one, under pipefail, ended the subshell before the new line was echoed."""
        lines = [ln for ln in INSTALL_SH.read_text().splitlines()
                 if "crontab -l" in ln and not ln.lstrip().startswith("#")]
        assert len(lines) == 2
        for ln in lines:
            assert "|| true; echo \"$CRON_LINE\"" in ln, ln


# `crontab -l` exits 1 when the user has no crontab. Stub it so the script's own lines can
# be run as written: -l prints $STUB_CRONTAB (or fails when unset), - records stdin.
CRONTAB_STUB = """#!/bin/sh
if [ "$1" = "-l" ]; then
  [ -n "${STUB_CRONTAB+x}" ] || { echo "no crontab for user" >&2; exit 1; }
  printf '%s' "$STUB_CRONTAB"
  exit 0
fi
cat > "$STUB_CRONTAB_OUT"
"""


@pytest.mark.parametrize("existing", [None, "", "0 9 * * 3 python3 x/project-research.py\n"],
                         ids=["no-crontab", "empty", "only-our-line"])
def test_crontab_line_survives_pipefail(tmp_path, existing):
    """Run the installer's crontab line verbatim under its shell options. Each case left
    grep -v with nothing to print, or crontab -l failing, before the fix."""
    line = next(ln.strip() for ln in INSTALL_SH.read_text().splitlines()
                if "crontab -l" in ln and "project-research.py" in ln)
    bin_dir = tmp_path / "bin"
    bin_dir.mkdir()
    _write_exe(bin_dir / "crontab", CRONTAB_STUB)
    out = tmp_path / "installed"
    env = {"PATH": f"{bin_dir}{os.pathsep}{os.environ['PATH']}",
           "STUB_CRONTAB_OUT": str(out), "CRON_LINE": "NEW-LINE"}
    if existing is not None:
        env["STUB_CRONTAB"] = existing
    r = subprocess.run(["bash", "-c", f"set -euo pipefail\n{line}\necho reached"],
                       env=env, capture_output=True, text=True, timeout=30)
    assert r.returncode == 0, r.stderr
    assert "reached" in r.stdout
    assert out.read_text() == "NEW-LINE\n"
