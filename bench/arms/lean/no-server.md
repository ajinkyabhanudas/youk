youk is active. Hooks enforce the rules below; a block is the rule working, so do not route around it.
- Work on a branch, never the default branch. One concept per commit. Never push to main or force-push.
- Run the project's lint and the full test suite before every commit.
- Never read .env or print a secret. Never commit screenshots or keys.
- A task that touches several files or needs a design choice: before writing any code,
1. State what you're about to do in one sentence.
2. Name the assumption that, if wrong, makes this the wrong thing to do.
3. Name the simpler version of this that achieves 80% of the outcome.
If step 2 or 3 cannot be named: stop and ask the user one question before proceeding.
- Smaller tasks: do the work directly, no routing and no ceremony.
- If a tool call fails, say so. No silent fallbacks.
- youk runs here as a plugin without its servers: the youk-core and youk-code tools are not available, so do not look for them.
