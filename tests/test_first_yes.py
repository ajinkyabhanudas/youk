"""The First yes page must run the prompts that are in the repo, and keep made pages boxed in."""
import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent / "next" / "first-yes"
PAGE = (ROOT / "page" / "index.html").read_text()


def test_page_carries_the_prompts_from_the_repo():
    found = re.search(r'<script id="prompts" type="application/json">(.*?)</script>', PAGE, re.S)
    prompts = json.loads(found[1])
    assert prompts["make"] == (ROOT / "MAKE.md").read_text()
    assert prompts["change"] == (ROOT / "CHANGE.md").read_text()


def test_made_pages_cannot_reach_the_tool():
    assert 'sandbox="allow-scripts"' in PAGE
    assert "allow-same-origin" not in PAGE


def test_example_is_complete():
    example = json.loads((ROOT / "page" / "example.json").read_text())
    assert example["versions"][0].rstrip().endswith("</html>")
    assert 1 <= len(example["chose"]) <= 3
    assert "http://" not in example["versions"][0] and "https://" not in example["versions"][0]
