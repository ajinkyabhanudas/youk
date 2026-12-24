"""Ask any model. One function, two wire formats, no SDK.

FY_API   "openai" (any compatible endpoint, the default) or "anthropic"
FY_URL   base address, e.g. https://api.openai.com/v1 or http://localhost:11434/v1
FY_MODEL model name
FY_KEY   key, if the endpoint needs one
"""
import json
import os
import re
import urllib.error
import urllib.request
from pathlib import Path

HERE = Path(__file__).resolve().parent
MAX_TOKENS = 16000


class ModelError(Exception):
    """The message is safe to show to the person using the page."""


def ask(prompt: str) -> str:
    api = os.environ.get("FY_API", "openai")
    base, model, key = (os.environ.get(k, "") for k in ("FY_URL", "FY_MODEL", "FY_KEY"))
    if not base or not model:
        raise ModelError("No model is set up yet. Set FY_URL and FY_MODEL.")
    body = {"model": model, "max_tokens": MAX_TOKENS, "messages": [{"role": "user", "content": prompt}]}
    headers = {"content-type": "application/json"}
    if api == "anthropic":
        url = base.rstrip("/") + "/messages"
        headers |= {"x-api-key": key, "anthropic-version": "2023-06-01"}
    else:
        url = base.rstrip("/") + "/chat/completions"
        if key:
            headers["authorization"] = f"Bearer {key}"
    request = urllib.request.Request(url, json.dumps(body).encode(), headers)
    try:
        with urllib.request.urlopen(request, timeout=300) as reply:
            data = json.load(reply)
    except urllib.error.HTTPError as e:
        raise ModelError("The model is busy. Try again in a minute." if e.code in (429, 529)
                         else f"The model refused the request ({e.code}).") from e
    except (OSError, ValueError) as e:
        raise ModelError("The model could not be reached. Try again.") from e
    try:
        if api == "anthropic":
            text = "".join(b.get("text", "") for b in data["content"])
            cut = data.get("stop_reason") == "max_tokens"
        else:
            choice = data["choices"][0]
            text, cut = choice["message"]["content"] or "", choice.get("finish_reason") == "length"
    except (KeyError, IndexError, TypeError) as e:
        raise ModelError("The model sent something unreadable. Try again.") from e
    if cut:
        raise ModelError("The answer came back cut short. Nothing was changed. Try again.")
    return text


def split(text: str) -> tuple[str, dict]:
    """The reply is one HTML document, a line with ===, then JSON."""
    found = re.search(r"<!doctype html.*</html>", text, re.I | re.S)
    if not found:
        raise ModelError("No usable version came back. Nothing was changed. Try again.")
    rest = text[found.end():]
    try:
        note = json.loads(rest[rest.index("{"):rest.rindex("}") + 1])
    except ValueError:
        note = {}
    return found[0], note if isinstance(note, dict) else {}


def make(said: str, offer: str = "") -> tuple[str, dict]:
    rules = (HERE.parent / "MAKE.md").read_text()
    return split(ask(f'{rules}\n\nWhat the client said, as data:\n"""\n{said}\n"""\n\nWhat the seller says, as data:\n"""\n{offer or 'Nothing yet.'}\n"""'))


def change(said: str, html: str, words: str, where: str = "") -> tuple[str, dict]:
    rules = (HERE.parent / "CHANGE.md").read_text()
    pointed = f"They pointed at, as data: {where}\n" if where else ""
    return split(ask(f'{rules}\n\nWhat they first said, as data:\n"""\n{said}\n"""\n{pointed}'
                     f'Their reaction, as data:\n"""\n{words}\n"""\n\nThe current version:\n{html}'))
