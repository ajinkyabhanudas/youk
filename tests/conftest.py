"""Shared fixtures for the youk test suite."""
from __future__ import annotations

import pytest

_GIT_ENV_KEYS = ("GIT_DIR", "GIT_WORK_TREE", "GIT_INDEX_FILE", "GIT_OBJECT_DIRECTORY")


@pytest.fixture(autouse=True)
def _clear_git_env(monkeypatch):
    """Drop inherited git env vars so git calls in tests act on the repo under test, not this one."""
    for key in _GIT_ENV_KEYS:
        monkeypatch.delenv(key, raising=False)
