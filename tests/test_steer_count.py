import json
import subprocess
import sys
from pathlib import Path

SCRIPT = Path(__file__).resolve().parents[1] / "next" / "eval" / "steer" / "count.py"


def line(kind, text, day=25, **extra):
    return json.dumps({"type": kind, "timestamp": f"2026-12-{day}T10:00:00Z", "message": {"content": [{"type": "text", "text": text}]}, **extra})


def run(tmp_path, *args):
    out = tmp_path / "sheet.md"
    p = subprocess.run([sys.executable, str(SCRIPT), "--out", str(out), *args], capture_output=True, text=True)
    return p, out.read_text() if out.exists() else ""


def test_only_typed_replies_to_real_reports_count(tmp_path):
    folder = tmp_path / "projects" / "shop"
    folder.mkdir(parents=True)
    report = "r" * 300
    (folder / "a.jsonl").write_text("\n".join([
        line("user", "first"), line("assistant", report), line("user", "second"), line("assistant", report),
        line("user", "<task-notification>done"), line("user", "helper", isSidechain=True), line("user", "wrong goal"),
        line("assistant", "short"), line("user", "after a short note"), line("assistant", report), line("user", "go on", day=26), "not json"]))
    p, sheet = run(tmp_path, "--root", str(tmp_path / "projects"), "--since", "2026-12-24")
    assert p.returncode == 0 and sheet.count("REPLY:") == 2
    assert "REPLY: wrong goal" in sheet and "REPLY: go on" in sheet and "too early" in p.stdout
    assert run(tmp_path, "--root", str(tmp_path / "projects"), "--since", "2026-12-26")[1].count("REPLY:") == 1
    assert "0 replies" in run(tmp_path, "--root", str(tmp_path / "projects"), "--since", "2026-12-24", "--skip", "shop")[0].stdout


def test_missing_transcripts_are_an_error(tmp_path):
    p, _ = run(tmp_path, "--root", str(tmp_path / "none"), "--since", "2026-12-24")
    assert p.returncode != 0 and "no transcripts" in p.stderr
