# youk

Working agreements for any agent on this repo:
- Small, logical commits on a branch, one concept each. Run lint and the tests before committing.
- State what you are about to do before a non-trivial change.
- If a tool or API call fails, surface the error. No silent fallbacks.
- The product is `next/hunt`. Run it with the commands in `next/hunt/README.md`.
- Lint: `uv run ruff check next/hunt next/proof tests`. Tests: `uv run pytest tests/`.
- Keep the specifics of a live fault found in someone else's code out of this repo. Publish counts and classes, never the place, the method, or a repro.
