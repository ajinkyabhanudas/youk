"""Ask any model. One function, two wire formats, no SDK.

YOUK_API   "openai" (any compatible endpoint, the default) or "anthropic"
YOUK_URL   base address, e.g. https://api.openai.com/v1 or http://localhost:11434/v1
YOUK_MODEL model name
YOUK_KEY   key, if the endpoint needs one
"""
import json
import os
import urllib.error
import urllib.request

MAX_TOKENS = 16000


class ModelError(Exception):
    """The message is safe to show and never holds the key."""


def ask(prompt: str) -> str:
    api = os.environ.get("YOUK_API", "openai")
    base, model, key = (os.environ.get(k, "") for k in ("YOUK_URL", "YOUK_MODEL", "YOUK_KEY"))
    if not base or not model:
        raise ModelError("No model is set up yet. Set YOUK_URL and YOUK_MODEL.")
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


def ask_json(prompt: str):
    text = ask(prompt)
    starts = [i for i in (text.find("["), text.find("{")) if i >= 0]
    try:
        return json.JSONDecoder().raw_decode(text[min(starts):])[0]
    except ValueError as e:
        raise ModelError("The model did not answer in JSON. Nothing was saved. Try again.") from e
