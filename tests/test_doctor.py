"""doctor is the onboarding preflight: before a hunt spends anything, it checks a clean copy builds
and the test command means exit 0 = pass, exit 1 = failed test, with an actionable message when not."""
import importlib.util
import pathlib
import subprocess

import pytest

_ROOT = pathlib.Path(__file__).parents[1]
spec = importlib.util.spec_from_file_location("hunt", _ROOT / "next/hunt/hunt.py")
hunt = importlib.util.module_from_spec(spec)
spec.loader.exec_module(hunt)


def git(repo, *args):
    env = {"GIT_AUTHOR_NAME": "t", "GIT_AUTHOR_EMAIL": "t@t", "GIT_COMMITTER_NAME": "t",
           "GIT_COMMITTER_EMAIL": "t@t", "GIT_CONFIG_GLOBAL": "/dev/null", "GIT_CONFIG_SYSTEM": "/dev/null"}
    return subprocess.run(["git", "-C", str(repo), *args], check=True, capture_output=True, text=True, env={"PATH": "/usr/bin:/bin", **env}).stdout


@pytest.fixture
def repo(tmp_path):
    r = tmp_path / "app"
    r.mkdir()
    git(r, "init", "-q")
    (r / "app.py").write_text("def total():\n    return 1\n")
    git(r, "add", "-A")
    git(r, "commit", "-q", "-m", "init")
    return r


def doctor(repo, box, **kw):
    argv = ["--dir", str(box), "doctor", "--repo", str(repo), "--tests", kw.get("tests", "python -m pytest -q {files}")]
    for flag in ("setup", "named"):
        if flag in kw:
            argv += [f"--{flag}", kw[flag]]
    return hunt.main(argv)


def test_a_healthy_repo_passes(repo, tmp_path):
    assert doctor(repo, tmp_path / "box") == 0


def test_a_failing_setup_is_reported_not_crashed(repo, tmp_path, capsys):
    rc = doctor(repo, tmp_path / "box", setup="exit 3")
    assert rc == 1
    assert "setup: FAILED" in capsys.readouterr().out


def test_a_missing_test_runner_is_caught(repo, tmp_path, capsys):
    rc = doctor(repo, tmp_path / "box", tests="nosuchrunner_xyz {files}")
    assert rc == 1
    assert "NOT FOUND" in capsys.readouterr().out


def test_a_broken_exit_code_contract_is_caught(repo, tmp_path, capsys):
    # always exits 0, so a failing test looks like a pass: hunt cannot trust it
    rc = doctor(repo, tmp_path / "box", tests="python -m pytest -q {files} || true")
    assert rc == 1
    assert "exit 0 to mean a pass" in capsys.readouterr().out


def test_a_non_python_runner_is_checked_for_startup_only(repo, tmp_path, capsys):
    rc = doctor(repo, tmp_path / "box", named="NAME.test.js", tests="true {files}")
    assert rc == 0
    assert "not Python" in capsys.readouterr().out


def test_tests_must_carry_the_files_placeholder(repo, tmp_path):
    with pytest.raises(SystemExit):
        doctor(repo, tmp_path / "box", tests="python -m pytest -q")
