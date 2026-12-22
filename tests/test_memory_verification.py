"""S21: the consolidation pass on a synthetic ledger. A contradicted entry is flagged, an unused
one listed but still loaded, a confirmed one kept. Only the owner demotes."""
from __future__ import annotations

import json
import sys
from datetime import UTC, datetime, timedelta
from pathlib import Path

import pytest

REPO = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(REPO / "servers" / "shared"))
sys.path.insert(0, str(REPO / "scripts"))
import consolidate_memory  # noqa: E402
import contracts  # noqa: E402
import memory_verification as mv  # noqa: E402
from events import emit  # noqa: E402

SLUG = "proj"
GUARDED = "Never force push to shared branches; it rewrites shared history."
CONTRADICTED = "Run the full test suite before every commit on this repo."
UNUSED = "Prefer tabs over spaces in the legacy makefiles."
T0 = datetime(2026, 12, 1, tzinfo=UTC)


def _iso(dt: datetime) -> str:
    return dt.isoformat(timespec="microseconds")


@pytest.fixture()
def root(tmp_path: Path) -> Path:
    d = tmp_path / "knowledge" / "projects" / SLUG
    d.mkdir(parents=True)
    (d / "contracts.md").write_text(f"# Working contracts: {SLUG}\n\n- {GUARDED}\n- {CONTRADICTED}\n- {UNUSED}\n")
    return tmp_path


def _sessions(root: Path, n: int, start: datetime) -> None:
    for i in range(n):
        emit(root, SLUG, kind="session", name="start.startup", session=f"s{start.day}-{i}",
             ts=_iso(start + timedelta(minutes=i)))


def _correction(root: Path, text: str, when: datetime, session: str) -> None:
    path = root / "knowledge" / "corrections.jsonl"
    with path.open("a") as f:
        f.write(json.dumps({"ts": when.timestamp(), "session_id": session, "correction_text": text,
                            "prior_assistant_excerpt": "x"}) + "\n")


def _by_text(root: Path) -> dict[str, dict]:
    return {r["text"].removeprefix("- "): r for r in mv.load(root).values()}


def test_contradicted_flagged_unused_listed_confirmed_kept(root: Path) -> None:
    first = mv.consolidate(root, sessions=5, now=_iso(T0), apply=True)
    assert first["entries"] == 3 and first["new"] == 3 and first["changed"] == 3
    assert not (first["flagged"] or first["unconfirmed"])

    later = T0 + timedelta(days=1)
    _sessions(root, 6, later)
    emit(root, SLUG, kind="gate", name="contract.force-push", status="block", session="s2-0",
         ts=_iso(later + timedelta(minutes=10)))
    # The ledger hashes session ids; the corrections log keeps them raw. Its project comes from
    # the session start that carried the same id.
    _correction(root, "no, you committed without running the full test suite again",
                later + timedelta(minutes=20), session=f"s{later.day}-1")
    _correction(root, "the full test suite on another repo is not this one", later, session="elsewhere")

    report = mv.consolidate(root, sessions=5, now=_iso(later + timedelta(hours=2)), apply=True)
    rows = _by_text(root)
    assert rows[GUARDED]["status"] == "active" and rows[GUARDED]["verified_by"] == "gate"
    assert rows[CONTRADICTED]["status"] == "flagged"
    assert len(rows[CONTRADICTED]["flags"]) == 1  # the other project's correction does not count
    # Silence is not evidence: listed for the owner, still loaded.
    assert report["unconfirmed"] == [rows[UNUSED]["id"]] and rows[UNUSED]["status"] == "active"
    assert len(contracts.project_contracts(root, SLUG)) == 3
    assert report["texts"][rows[UNUSED]["id"]] == f"- {UNUSED}"

    # Only the owner demotes. It leaves the always-on set but stays in the file.
    mv.set_status(root, rows[UNUSED]["id"], "demote")
    loaded = contracts.project_contracts(root, SLUG)
    assert f"- {UNUSED}" not in loaded and f"- {GUARDED}" in loaded and f"- {CONTRADICTED}" in loaded
    assert f"- {UNUSED}" in contracts.project_contracts(root, SLUG, include_demoted=True)
    mv.set_status(root, rows[UNUSED]["id"], "restore")
    assert f"- {UNUSED}" in contracts.project_contracts(root, SLUG)
    # Restored counts afresh: the same sessions do not list it again.
    again = mv.consolidate(root, sessions=5, now=_iso(later + timedelta(hours=3)), apply=True)
    assert again["unconfirmed"] == [] and again["flagged"] == []  # the old flag is not re-raised


def test_the_correction_that_wrote_a_pattern_never_flags_it(root: Path) -> None:
    created = T0 + timedelta(days=2)
    store = root / "state" / "global-patterns.jsonl"
    store.parent.mkdir(parents=True)
    store.write_text(json.dumps({"id": "gp-1", "status": "promoted", "sub_domain": "git",
                                 "statement": "Rebase feature branches before opening a pull request.",
                                 "created_at": _iso(created), "confirmed_count": 0}) + "\n")
    _correction(root, "rebase the feature branches before you open the pull request", created - timedelta(hours=1), "a")
    _correction(root, "you forgot to rebase feature branches before the pull request", created + timedelta(hours=1), "b")
    report = mv.consolidate(root, sessions=50, now=_iso(created + timedelta(days=1)))
    assert report["flagged"] == ["gp-1"] and report["applied"] is False
    assert mv.load(root) == {}  # report only writes nothing


def test_demoted_pattern_leaves_the_ranked_lessons(root: Path) -> None:
    store = root / "state" / "global-patterns.jsonl"
    store.parent.mkdir(parents=True)
    store.write_text("".join(json.dumps({"id": f"gp-{i}", "status": "promoted", "sub_domain": "git",
                                         "statement": f"Lesson number {i} about branches.",
                                         "created_at": _iso(T0), "confirmed_count": 0}) + "\n" for i in (1, 2)))
    _sessions(root, 3, T0 + timedelta(days=1))
    mv.consolidate(root, sessions=3, now=_iso(T0 + timedelta(days=2)), apply=True)
    assert len(contracts.ranked_global_lessons(root, 10)) == 2  # the pass alone demotes nothing
    for i in (1, 2):
        mv.set_status(root, f"gp-{i}", "demote")
    assert contracts.ranked_global_lessons(root, 10) is None  # both demoted: nothing always-on
    mv.set_status(root, "gp-2", "confirm")
    assert contracts.ranked_global_lessons(root, 10) == ["- [git] Lesson number 2 about branches."]


def test_no_store_means_nothing_demoted_and_unknown_id_is_an_error(root: Path) -> None:
    assert mv.demoted_ids(root) == set()
    assert len(contracts.project_contracts(root, SLUG)) == 3
    with pytest.raises(KeyError):
        mv.set_status(root, "c-missing", "confirm")


def test_overlap_needs_two_shared_content_words() -> None:
    assert mv.overlap("run the tests", "the tests are slow") == 0.0
    assert mv.overlap("run the full test suite", "full test suite please") == 0.75  # 3 shared / 4


def test_command_reports_without_writing_then_applies(root: Path, capsys) -> None:
    assert consolidate_memory.main(["--root", str(root)]) == 0
    assert "3 entries (3 new)" in capsys.readouterr().out and mv.load(root) == {}
    assert consolidate_memory.main(["--root", str(root), "--apply"]) == 0
    assert len(mv.load(root)) == 3
    assert consolidate_memory.main(["--root", str(root), "--confirm", "c-nope"]) == 1
    assert consolidate_memory.main(["--root", str(root / "missing")]) == 2
