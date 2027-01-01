# Contributing to youk

The product is `next/hunt`. It is standard-library Python, so there is nothing to install to run it.

## Setup

```
uv sync
```

installs the two dev tools, pytest and ruff.

## Before you commit

- `uv run ruff check next/hunt next/proof tests`
- `uv run pytest tests/`

Both run in CI on every pull request and must pass.

## Working agreements

- Small, logical commits, one concept each.
- If something fails, surface the error. No silent fallbacks.
- Do not put the specifics of a live fault found in someone else's product into this repository. Counts and classes only.

See `AGENTS.md` for the full set.
