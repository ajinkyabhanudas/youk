"""The quote page may only claim what test 15 measured."""
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent / "next" / "eval" / "quote"
CASES = json.loads((ROOT / "results.json").read_text())
CHANGES = [h for c in CASES for h in c["changes"]]
PAGE = (ROOT / "page" / "index.html").read_text()


def share(arm):
    return round(100 * sum(all(h["marks"][arm]) for h in CHANGES) / len(CHANGES))


def test_page_shows_the_measured_shares():
    assert f"width:{share('plain')}%" in PAGE
    assert f"width:{share('checklist')}%" in PAGE
    assert f"{len(CHANGES)} real changes" in PAGE
    assert f"{len(CASES)} public contracts" in PAGE


def test_page_cases_match_the_results():
    shown = json.loads((ROOT / "page" / "cases.json").read_text())
    assert [c["id"] for c in shown] == [c["id"] for c in CASES]
    hits = [bool(h["hit"]) for c in shown for h in c["changes"]]
    assert hits == [all(h["marks"]["plain"]) for h in CHANGES]


def test_page_asks_the_question_that_was_tested():
    asked = "is this client most likely to come back with after agreeing?"
    assert asked in PAGE
