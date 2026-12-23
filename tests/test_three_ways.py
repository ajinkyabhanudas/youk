import re
from pathlib import Path

FOLDER = Path(__file__).resolve().parents[1] / "next" / "three-ways"


def test_the_skill_and_its_page_agree():
    page, skill = (FOLDER / "page.html").read_text(), (FOLDER / "SKILL.md").read_text()
    blanks = set(re.findall(r"\{\{[A-Z]+\}\}", page))
    assert blanks == {"{{TITLE}}", "{{QUESTION}}", "{{SUBLINE}}", "{{WAYS}}"} and all(b in skill for b in blanks)
    assert "data-way" in page and "data-bet" in page and "data-part" in skill


def test_the_page_loads_nothing_from_outside():
    assert not re.search(r"https?://|@import", (FOLDER / "page.html").read_text())
